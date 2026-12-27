---
title: Performance AI Assistant
emoji: ⚡
colorFrom: indigo
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---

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

## Hugging Face Spaces Docker deployment

This repository also contains a Docker deployment for Hugging Face Spaces.
Create a new **Docker** Space and connect it to this GitHub repository. The
Space should use the repository root Dockerfile and expose port `7860`.

The container starts Ollama, downloads `llama3.2:1b` on first runtime startup
when it is not already cached, starts FastAPI on port 8000, and starts Streamlit
on port 7860. Ollama, FastAPI, and Streamlit are kept in the same container for
this simplified deployment.

Important limitations:

- Free Hugging Face tiers may have CPU/RAM/disk limits and may sleep or restart.
- Ollama model download and embedding model download can be slow on cold start.
- Persistent storage may require paid/added Hugging Face storage; `/data` should
  not be assumed durable across every free-tier restart.
- The Docker route should be considered experimental until it is built and load-tested.
- A public internet deployment should add authentication and access controls before
  accepting confidential documents.

Push code changes to the connected GitHub repository, then use the Space's
restart/rebuild action as needed. GitHub-to-Hugging-Face integration behavior
depends on the Space configuration and cannot be guaranteed from this local
machine.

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
