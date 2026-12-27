FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    OLLAMA_HOST=127.0.0.1:11434 \
    OLLAMA_MODELS=/data/ollama \
    HF_HOME=/data/huggingface \
    PERFORMANCE_AI_API_URL=http://127.0.0.1:8000

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl && \
    rm -rf /var/lib/apt/lists/*

RUN curl -fL https://ollama.com/download/ollama-linux-amd64.tgz -o /tmp/ollama.tgz && \
    tar -xzf /tmp/ollama.tgz -C /usr/local && \
    rm /tmp/ollama.tgz

WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --upgrade pip && \
    python -m pip install -r requirements.txt

COPY . .

RUN mkdir -p /data/ollama /data/huggingface /data/chroma_db /data/documents /data/sample_reports && \
    chmod +x /app/start.sh

EXPOSE 7860

CMD ["/app/start.sh"]
