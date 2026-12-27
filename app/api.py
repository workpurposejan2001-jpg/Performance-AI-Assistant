import logging
from io import BytesIO
from pathlib import Path
import threading
import time
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse
import pandas as pd

from app.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DOCUMENT_STORAGE_DIRECTORY,
)
from app.document_loader import DocumentLoadError, load_and_chunk
from app.embeddings import embed_texts
from app.llm import OllamaClient, OllamaError
from app.prompts import SYSTEM_PROMPT
from app.performance_knowledge import curated_answer
from app.rag_pipeline import RagPipeline
from app.report_analyzer import analyze_report
from app.report_comparator import compare_reports
from app.schemas import AskDocumentRequest, ChatRequest
from app.vector_store import VectorStore, VectorStoreError


LOGGER = logging.getLogger(__name__)
app = FastAPI(
    title="Performance AI Assistant",
    description="Local performance testing knowledge, RAG, and report analysis API.",
)

JOBS = {}
JOBS_LOCK = threading.Lock()


def _set_job(job_id: str, **values):
    with JOBS_LOCK:
        JOBS[job_id].update(values)


def _run_chat_job(job_id: str, question: str):
    try:
        known_answer = curated_answer(question)
        if known_answer:
            answer = known_answer
            source = "curated knowledge"
        else:
            answer = OllamaClient().generate(question, system=SYSTEM_PROMPT)
            source = "ollama"
        with JOBS_LOCK:
            if JOBS[job_id]["status"] == "cancelled":
                return
        _set_job(job_id, status="completed", answer=answer, source=source)
    except Exception as exc:
        with JOBS_LOCK:
            if JOBS[job_id]["status"] != "cancelled":
                _set_job(job_id, status="failed", error=str(exc))


@app.post("/chat/jobs")
def start_chat_job(request: ChatRequest):
    job_id = str(uuid.uuid4())
    with JOBS_LOCK:
        JOBS[job_id] = {"status": "running", "kind": "chat", "started_at": time.time()}
    threading.Thread(
        target=_run_chat_job, args=(job_id, request.question), daemon=True
    ).start()
    return {"job_id": job_id}


@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        return dict(job)


@app.post("/jobs/{job_id}/cancel")
def cancel_job(job_id: str):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        if job["status"] in {"completed", "failed"}:
            return {"job_id": job_id, "status": job["status"]}
        job["status"] = "cancelled"
    return {"job_id": job_id, "status": "cancelled"}


@app.post("/upload/jobs")
async def start_upload_job(files: list[UploadFile] = File(...)):
    payloads = []
    for upload in files:
        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in {".pdf", ".txt"}:
            continue
        payloads.append((upload.filename or "document", suffix, await upload.read()))
    if not payloads:
        raise HTTPException(status_code=400, detail="No supported PDF/TXT files.")

    job_id = str(uuid.uuid4())
    with JOBS_LOCK:
        JOBS[job_id] = {
            "status": "running",
            "kind": "upload",
            "started_at": time.time(),
            "progress": "Saving documents...",
        }

    def run_upload():
        storage = Path(DOCUMENT_STORAGE_DIRECTORY)
        storage.mkdir(parents=True, exist_ok=True)
        saved_paths = []
        try:
            for filename, suffix, content in payloads:
                with JOBS_LOCK:
                    if JOBS[job_id]["status"] == "cancelled":
                        return
                destination = storage / filename
                destination.write_bytes(content)
                saved_paths.append(destination)

            _set_job(job_id, progress="Loading and chunking documents...")
            records = load_and_chunk(
                saved_paths, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP
            )
            with JOBS_LOCK:
                if JOBS[job_id]["status"] == "cancelled":
                    return
            _set_job(job_id, progress="Generating embeddings...")
            embeddings = embed_texts(record["text"] for record in records)
            with JOBS_LOCK:
                if JOBS[job_id]["status"] == "cancelled":
                    return
            added = _vector_store().add_documents(records, embeddings)
            _set_job(
                job_id,
                status="completed",
                indexed_chunks=added,
                documents=[path.name for path in saved_paths],
                progress="Complete",
            )
        except Exception as exc:
            with JOBS_LOCK:
                if JOBS[job_id]["status"] != "cancelled":
                    _set_job(job_id, status="failed", error=str(exc))

    threading.Thread(target=run_upload, daemon=True).start()
    return {"job_id": job_id}


def _vector_store():
    try:
        return VectorStore()
    except VectorStoreError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/health")
def health():
    return {"status": "healthy", "ollama": "configured"}


@app.post("/chat")
def chat(request: ChatRequest):
    known_answer = curated_answer(request.question)
    if known_answer:
        return {"answer": known_answer, "source": "curated knowledge"}
    try:
        answer = OllamaClient().generate(request.question, system=SYSTEM_PROMPT)
        return {"answer": answer, "source": "ollama"}
    except (OllamaError, ValueError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/upload")
async def upload(files: list[UploadFile] = File(...)):
    storage = Path(DOCUMENT_STORAGE_DIRECTORY)
    storage.mkdir(parents=True, exist_ok=True)
    saved_paths = []
    errors = []
    for upload in files:
        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in {".pdf", ".txt"}:
            errors.append(f"{upload.filename}: unsupported file type")
            continue
        destination = storage / (upload.filename or "document")
        try:
            destination.write_bytes(await upload.read())
            saved_paths.append(destination)
        except OSError as exc:
            LOGGER.exception("Document storage failed")
            errors.append(f"{upload.filename}: could not store file")

    if not saved_paths:
        raise HTTPException(
            status_code=400,
            detail={"errors": errors or ["No supported documents were provided"]},
        )

    try:
        records = load_and_chunk(
            saved_paths, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP
        )
        embeddings = embed_texts(record["text"] for record in records)
        added = _vector_store().add_documents(records, embeddings)
        return {
            "indexed_chunks": added,
            "documents": [path.name for path in saved_paths],
            "errors": errors,
        }
    except (DocumentLoadError, ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/documents")
def documents():
    store = _vector_store()
    return {"documents": store.list_documents(), "chunk_count": store.chunk_count()}


@app.post("/ask-document")
def ask_document(request: AskDocumentRequest):
    try:
        result = RagPipeline(vector_store=_vector_store()).ask(
            request.question, top_k=request.top_k
        )
        return {
            "answer": result["answer"],
            "sources": result["sources"],
        }
    except (OllamaError, VectorStoreError, RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/analyze-report")
async def analyze_report_endpoint(file: UploadFile = File(...)):
    if Path(file.filename or "").suffix.lower() != ".csv":
        raise HTTPException(status_code=400, detail="Only CSV reports are supported.")
    try:
        frame = pd.read_csv(BytesIO(await file.read()))
        return analyze_report(frame)
    except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/compare-reports")
async def compare_reports_endpoint(
    baseline: UploadFile = File(...),
    current: UploadFile = File(...),
):
    uploads = (baseline, current)
    if any(Path(item.filename or "").suffix.lower() != ".csv" for item in uploads):
        raise HTTPException(status_code=400, detail="Both reports must be CSV files.")
    try:
        baseline_frame = pd.read_csv(BytesIO(await baseline.read()))
        current_frame = pd.read_csv(BytesIO(await current.read()))
        comparison = compare_reports(baseline_frame, current_frame)
        prompt = (
            "Explain these calculated performance-report comparison results in "
            "plain English. Do not invent numbers; use only the supplied JSON.\n"
            f"{comparison}"
        )
        try:
            comparison["ai_summary"] = OllamaClient().generate(prompt)
        except (OllamaError, ValueError):
            comparison["ai_summary"] = None
        return comparison
    except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
