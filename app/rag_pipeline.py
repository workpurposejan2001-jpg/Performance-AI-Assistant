"""Retrieval-augmented answer orchestration."""

from app.embeddings import embed_query
from app.llm import OllamaClient
from app.prompts import RAG_SYSTEM_PROMPT, build_rag_prompt
from app.vector_store import VectorStore


class RagPipeline:
    def __init__(
        self,
        vector_store: VectorStore | None = None,
        llm_client: OllamaClient | None = None,
    ):
        self.vector_store = vector_store or VectorStore()
        self.llm_client = llm_client or OllamaClient()

    def ask(self, question: str, top_k: int = 4) -> dict:
        if not question.strip():
            raise ValueError("Question cannot be empty.")
        chunks = self.vector_store.search(embed_query(question), top_k=top_k)
        answer = self.llm_client.generate(
            build_rag_prompt(question, chunks), system=RAG_SYSTEM_PROMPT
        )
        sources = sorted({
            str(chunk["metadata"].get("source", "unknown"))
            for chunk in chunks
        })
        return {"answer": answer, "sources": sources, "retrieved_chunks": chunks}

