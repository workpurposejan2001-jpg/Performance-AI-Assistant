# Architecture

The application is planned as a modular local system:

1. Streamlit provides the user interface.
2. FastAPI provides REST endpoints.
3. Document loaders extract PDF and text content.
4. A chunking component splits documents.
5. Sentence Transformers creates embeddings.
6. ChromaDB stores and retrieves vectors.
7. Ollama and Llama 3.2 1B generate responses.

Milestones 1 through 11 are implemented in modules. Streamlit communicates
with FastAPI; FastAPI coordinates loading, embeddings, ChromaDB, Ollama, and
report analysis. Ollama and model downloads are external local prerequisites.
