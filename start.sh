#!/usr/bin/env bash
set -e

export CHROMA_PERSIST_DIRECTORY=/data/chroma_db
export DOCUMENT_STORAGE_DIRECTORY=/data/documents
export OLLAMA_BASE_URL=http://127.0.0.1:11434
export OLLAMA_MODEL=llama3.2:1b

ollama serve >/tmp/ollama.log 2>&1 &
OLLAMA_PID=$!

for i in $(seq 1 60); do
  if curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

# Model download happens at runtime and can take time on first startup.
ollama pull llama3.2:1b >/tmp/ollama-pull.log 2>&1 &

python -m uvicorn app.api:app --host 127.0.0.1 --port 8000 >/tmp/api.log 2>&1 &
API_PID=$!

python -m streamlit run frontend/streamlit_app.py \
  --server.address 0.0.0.0 \
  --server.port 7860 \
  --server.headless true

kill "$API_PID" "$OLLAMA_PID" 2>/dev/null || true
