# Performance AI Assistant

Performance AI Assistant is a planned local portfolio application for performance testers who want to combine performance-testing knowledge, document retrieval, and local LLM assistance.

## Project status

**Implemented:** project configuration, Ollama chatbot, PDF/TXT loading, chunking,
Sentence Transformers embeddings, persistent ChromaDB RAG, FastAPI, Streamlit,
CSV report analysis/comparison, and focused unit tests.

Live local LLM answers require Ollama and the Llama 3.2 1B model; embedding and
vector features require their Python dependencies and model downloads.

## Objectives

- Explain performance-testing concepts for beginners.
- Retrieve answers from uploaded PDFs and text documents.
- Analyze performance CSV reports deterministically.
- Compare baseline and current executions.
- Keep initial inference and embeddings local.

## Technology stack

- Python 3.12
- Ollama and Llama 3.2 1B
- LangChain
- Sentence Transformers
- ChromaDB
- PyPDF
- FastAPI and Uvicorn
- Streamlit
- Pandas and NumPy
- Pytest

## Architecture

```mermaid
flowchart LR
    U[User] --> S[Streamlit UI - pending]
    S --> A[FastAPI - pending]
    U --> C[Python CLI chatbot - implemented]
    C --> O[Ollama Llama 3.2 1B]
    A --> R[RAG pipeline - pending]
    R --> V[ChromaDB - pending]
    R --> E[Embeddings - pending]
    R --> O
```

## Structure

```text
Performance-AI-Assistant/
├── app/
├── frontend/
├── data/documents/
├── data/sample_reports/
├── chroma_db/
├── tests/
└── docs/
```

## Windows setup

Install Python 3.12 and Ollama, then:

```powershell
cd C:\GenAI-Learning\Performance-AI-Assistant
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
ollama pull llama3.2:1b
```

Start Ollama in one terminal:

```powershell
ollama serve
```

Run the current chatbot in another terminal:

```powershell
python -m app.main
```

Run the API and frontend:

```powershell
uvicorn app.api:app --reload
streamlit run frontend\streamlit_app.py
```

API documentation is available at `http://localhost:8000/docs`.

## GitHub setup

This project is not a Git repository until it is initialized. To create the
repository and make the first commit from this folder:

```powershell
cd C:\GenAI-Learning\Performance-AI-Assistant
git init
git add .
git commit -m "Initial commit: Performance AI Assistant"
```

Create an empty repository on GitHub (do not initialize it with a README,
license, or `.gitignore`, since this project already contains those files),
then connect and push it:

```powershell
git branch -M main
git remote add origin https://github.com/<your-user>/<your-repository>.git
git push -u origin main
```

If Git prompts for authentication, use GitHub's browser/credential flow.
Do not put GitHub passwords or personal access tokens in files or commit
messages.

Before committing, verify that no `.env`, virtual environment, `chroma_db`
contents, confidential uploaded documents, or proprietary reports are staged:

```powershell
git status
git diff --cached --name-only
```

The existing `.gitignore` excludes local environment files, virtual
environments, generated ChromaDB data, and uploaded `data/documents/*` content
while retaining `.gitkeep` placeholders. Keep confidential documents out of
the repository. Sample reports under `data/sample_reports/` are repository
examples unless they contain confidential or proprietary data.

## Running and stopping background work

Chat responses and document indexing run as cancellable background jobs. In
Streamlit, use **Stop response** or **Stop indexing** while a job is active.
Local Ollama work or already-started embedding/upload operations may finish
in their worker process after cancellation, even though the UI is marked
cancelled.

## Public access

The normal local setup has Ollama, FastAPI, and Streamlit on one machine.
Because Ollama is local, a public Streamlit deployment also needs access to
the FastAPI and Ollama processes. Do not publish Ollama directly to the public
internet without authentication and network controls.

For a temporary public URL without account setup, keep Ollama, FastAPI, and
Streamlit running on the host PC, then run:

```powershell
"C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://127.0.0.1:8501
```

The generated `trycloudflare.com` URL is temporary, can change, and requires
the host PC and tunnel to remain running. This is not a production or always-on
deployment.

For Streamlit Community Cloud, push this project to GitHub and deploy
`frontend/streamlit_app.py`, but this repository's Streamlit frontend expects
the FastAPI backend at `PERFORMANCE_AI_API_URL`. FastAPI and Ollama must be
hosted behind an authenticated, reachable public service or tunnel; the Streamlit
Cloud process cannot reach `localhost` on the developer PC. Public Streamlit
Cloud deployment therefore requires an account/repository authorization and
separate backend/LLM hosting, which cannot be completed by an assistant without
those credentials.

## Example questions

- What is performance testing?
- Explain Little's Law.
- How do throughput and TPS differ?
- What monitoring evidence would support a CPU saturation hypothesis?

## Testing

With dependencies installed:

```powershell
python -m pytest tests/test_llm.py -v
```

The Ollama unit tests mock HTTP requests and do not require a running model.

## Troubleshooting

- **Cannot connect to Ollama:** ensure `ollama serve` is running and `OLLAMA_BASE_URL` is correct.
- **Model unavailable:** run `ollama pull llama3.2:1b`.
- **Python 3.12 launcher is unavailable:** install Python 3.12 and enable the `py` launcher.
- **PowerShell blocks activation:** run `Set-ExecutionPolicy -Scope Process Bypass`.

## Security

Keep `.env`, confidential documents, proprietary reports, and generated databases out of source control. The included `.gitignore` excludes local environment and generated data.

## License

MIT. See [LICENSE](LICENSE).
