"""Prompt templates used by the assistant."""

SYSTEM_PROMPT = (
    "You are a precise, beginner-friendly Performance Testing Assistant. "
    "Answer performance-testing questions clearly and accurately. Separate "
    "facts, examples, and hypotheses. Do not invent numbers or report-specific "
    "results. If a question needs uploaded data or monitoring evidence that "
    "is not provided, say what information is required. Explain terms with "
    "practical examples and avoid unsupported claims about bottlenecks."
)

RAG_SYSTEM_PROMPT = (
    "Answer using the supplied document context and general performance-testing "
    "knowledge. Prioritize retrieved context, do not invent document-specific "
    "facts, and state clearly when the context is insufficient."
)


def build_rag_prompt(question: str, retrieved_chunks: list[dict]) -> str:
    if not retrieved_chunks:
        context = "No relevant document context was retrieved."
    else:
        context = "\n\n".join(
            f"[Source: {item['metadata'].get('source', 'unknown')}]\n{item['text']}"
            for item in retrieved_chunks
        )
    return (
        "Use ONLY the retrieved document context below. Do not infer, guess, "
        "round, combine, or modify any numbers or facts. If the context does "
        "not contain the answer, say that it is not available in the uploaded "
        "documents. Answer concisely in 2-5 sentences.\n\n"
        "Retrieved document context:\n"
        f"{context}\n\n"
        f"Question:\n{question}\n\n"
        "Answer and include the source document name(s) used."
    )

