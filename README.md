# llm-serving-platform

LLM inference platform on Kubernetes — **in progress** (started 21 Dec 2026).
FastAPI gateway in front of an OpenAI-compatible model server (Ollama on CPU,
vLLM on GPU), with Helm + Argo CD GitOps, Prometheus/Grafana observability,
k6 load testing, and a CI evaluation gate. See the 7-day plan in DAY1.md.

## Run Day 1 (mock model, no download)
```bash
docker compose up --build gateway
curl localhost:8000/health
curl -X POST localhost:8000/v1/chat/completions -H 'content-type: application/json' \
  -d '{"messages":[{"role":"user","content":"hello"}]}'
```
## Run with a real local model (CPU)
```bash
docker compose up -d ollama
docker compose exec ollama ollama pull llama3.2:3b
# set MODEL_MOCK=0 in docker-compose.yml, then:
docker compose up --build gateway
```
Architecture, design decisions, load-test results: added as each day lands.
