"""PDF and TXT loading with deterministic text chunking."""

from dataclasses import dataclass
import hashlib
from pathlib import Path
from typing import Iterable


class DocumentLoadError(ValueError):
    """Raised when a document cannot be loaded safely."""


@dataclass(frozen=True)
class LoadedDocument:
    filename: str
    text: str
    metadata: dict
    content_hash: str


def load_document(path: str | Path) -> LoadedDocument:
    file_path = Path(path)
    if not file_path.exists():
        raise DocumentLoadError(f"File does not exist: {file_path.name}")

    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        try:
            text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise DocumentLoadError("TXT files must use UTF-8 encoding.") from exc
    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise DocumentLoadError("PyPDF is not installed.") from exc
        try:
            reader = PdfReader(str(file_path))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise DocumentLoadError("The PDF could not be read.") from exc
    else:
        raise DocumentLoadError("Only PDF and TXT documents are supported.")

    text = text.strip()
    if not text:
        raise DocumentLoadError("The document contains no readable text.")

    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return LoadedDocument(
        filename=file_path.name,
        text=text,
        metadata={"source": file_path.name, "document_hash": content_hash},
        content_hash=content_hash,
    )


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    """Split text using LangChain when available, otherwise an equivalent splitter."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size.")
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size, chunk_overlap=overlap
        )
        return [chunk for chunk in splitter.split_text(text) if chunk.strip()]
    except ImportError:
        chunks: list[str] = []
        start = 0
        while start < len(text):
            chunks.append(text[start:start + chunk_size])
            start += chunk_size - overlap
        return chunks


def load_and_chunk(
    paths: Iterable[str | Path], chunk_size: int = 800, overlap: int = 150
) -> list[dict]:
    records: list[dict] = []
    seen_hashes: set[str] = set()
    for path in paths:
        document = load_document(path)
        if document.content_hash in seen_hashes:
            continue
        seen_hashes.add(document.content_hash)
        for index, chunk in enumerate(
            chunk_text(document.text, chunk_size=chunk_size, overlap=overlap)
        ):
            records.append({
                "text": chunk,
                "metadata": {
                    **document.metadata,
                    "chunk": index,
                },
            })
    return records
