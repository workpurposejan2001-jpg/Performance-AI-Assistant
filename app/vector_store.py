"""Persistent ChromaDB storage and retrieval."""

from pathlib import Path
from typing import Iterable
import hashlib

from app.config import CHROMA_PERSIST_DIRECTORY


class VectorStoreError(RuntimeError):
    """Raised for vector database errors."""


class VectorStore:
    def __init__(self, persist_directory: str = CHROMA_PERSIST_DIRECTORY):
        try:
            import chromadb
        except ImportError as exc:
            raise VectorStoreError("ChromaDB is not installed.") from exc

        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="performance_documents",
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(
        self, documents: Iterable[dict], embeddings: Iterable[list[float]]
    ) -> int:
        records = list(documents)
        vectors = [list(vector) for vector in embeddings]
        if len(records) != len(vectors):
            raise ValueError("Documents and embeddings counts differ.")

        texts: list[str] = []
        metadatas: list[dict] = []
        ids: list[str] = []
        for record, vector in zip(records, vectors):
            source = str(record["metadata"].get("source", "unknown"))
            chunk = record["metadata"].get("chunk", 0)
            digest = hashlib.sha256(
                f"{source}:{chunk}:{record['text']}".encode("utf-8")
            ).hexdigest()
            ids.append(digest)
            texts.append(record["text"])
            metadatas.append(record["metadata"])

        if not ids:
            return 0
        existing = set(
            self.collection.get(ids=ids, include=[]).get("ids", [])
        )
        new_indexes = [i for i, id_value in enumerate(ids) if id_value not in existing]
        if new_indexes:
            self.collection.add(
                ids=[ids[i] for i in new_indexes],
                documents=[texts[i] for i in new_indexes],
                embeddings=[vectors[i] for i in new_indexes],
                metadatas=[metadatas[i] for i in new_indexes],
            )
        return len(new_indexes)

    def search(self, query_embedding: list[float], top_k: int = 4) -> list[dict]:
        if self.collection.count() == 0:
            return []
        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        output = []
        for text, metadata, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        ):
            output.append({
                "text": text,
                "metadata": metadata,
                "distance": distance,
            })
        return output

    def list_documents(self) -> list[str]:
        if self.collection.count() == 0:
            return []
        metadatas = self.collection.get(include=["metadatas"])["metadatas"]
        return sorted({str(item.get("source")) for item in metadatas if item})

    def chunk_count(self) -> int:
        return self.collection.count()

