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


## Day 3 — Kubernetes (kind)



Gateway deployed to a local kind cluster with raw manifests

(`k8s/gateway.yaml`): ConfigMap + Deployment + Service, readiness/liveness

probes on `/health`, resource requests/limits.



- Config lives in a ConfigMap (`MODEL_MOCK`, `MODEL_BASE_URL`, `MODEL_NAME`),

  so switching mock → real model is a config change, no image rebuild.

- Image loaded into kind with `kind load docker-image` (no registry needed).

- Proof: real `qwen2.5:3b` reply through the gateway pod, probes passing.



**Debugging note:** `model 'qwen2.5:3b' not found` — two Ollama servers were

sharing port 11434 (native Windows app + Docker container). From PowerShell,

`localhost` hit the container; from the pod, `host.docker.internal` hit the

native app, which didn't have the model. Fixed by quitting the native app.

Lesson: verify from inside the pod, not just from the host — localhost and

host.docker.internal are different network namespaces.



## Day 4 — Helm chart



Same manifests wrapped as a Helm chart (`charts/llm-gateway`): values drive

replica count, image tag, model config and resources; templates stay

identical across environments.



```powershell

helm install llm-gateway charts/llm-gateway

helm upgrade llm-gateway charts/llm-gateway --set replicaCount=2

helm rollback llm-gateway 1

helm history llm-gateway