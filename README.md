# llm-serving-platform

LLM inference + RAG platform on Kubernetes — **in progress** (started 21 Dec 2026).
FastAPI gateway in front of an OpenAI-compatible model server (Ollama with a
small 3B model on a GTX 1050 laptop; vLLM on a bigger GPU later — swapping is
a config change, not a rewrite), with Helm + Argo CD GitOps,
Prometheus/Grafana observability, k6 load testing, a CI evaluation gate,
and a RAG module (chunking → embeddings → Qdrant → cited answers, Days 8–10).
See DAY1.md for the Day 1 steps.

## Run Day 1 (mock model, no download)
With uv (Windows PowerShell or any shell):
```powershell
uv sync
uv run pytest -q
uv run uvicorn app.main:app --reload
# open http://localhost:8000/health
```
Or with Docker (gateway only):
```bash
docker compose up --build gateway
curl localhost:8000/health
curl -X POST localhost:8000/v1/chat/completions -H 'content-type: application/json' \
  -d '{"messages":[{"role":"user","content":"hello"}]}'
```

## Run with a real local model (Day 2)
```bash
docker compose up -d ollama
docker compose exec ollama ollama pull qwen2.5:3b
# set MODEL_MOCK=0 in docker-compose.yml, then:
docker compose up --build gateway
```
Architecture, design decisions, load-test results: added as each day lands.

## Day 2 results (22 Dec 2026)
- Docker Desktop working after enabling Intel VT-x in BIOS.
- Gateway container + Ollama container (qwen2.5:3b, 1.9 GB), MODEL_MOCK=0.
- First real reply via gateway: 37 prompt / 22 completion tokens.
- Latency: cold start 8,609 ms, warm 1,919 ms (gateway log, request-id attached).


## Day3
cluster name, the two-stage proof, real-model reply + latency.