# Day 1 — gateway running locally (~90 min)
Goal: public repo + gateway answering /health and /v1/chat/completions in mock mode.
Laptop decision already made: Windows, i5-8300H, 16 GB RAM, GTX 1050 4 GB →
Ollama with a small 3B model (qwen2.5:3b), not vLLM. The gateway speaks the
OpenAI-compatible API, so swapping the model server later is a config change.

## 0. One-time Git setup (PowerShell)
```powershell
git config --global user.name "Balaganesh Sarvasuddi"
git config --global user.email "balaganesh.sarvasuddi@gmail.com"
git config --global init.defaultBranch main
git config --global --list
```

## 1. Run it locally with uv (no Docker, no model download yet)
Unzip this starter somewhere like `C:\Users\<you>\projects\`, then:
```powershell
cd llm-serving-platform
uv sync
uv run pytest -q
uv run uvicorn app.main:app --reload
```
`uv sync` reads `pyproject.toml`, creates `.venv`, and installs FastAPI etc.
Leave that terminal running and open http://localhost:8000/health in a browser.
You should see `{"status":"ok","mock_model":true,...}`.
Stop the server with Ctrl+C when done.

Optional Docker check (separate terminal, gateway only — this no longer
pulls the Ollama image on Day 1):
```powershell
docker run hello-world
docker compose up --build gateway
```

## 2. Create the public repo and push
On github.com/new: name `llm-serving-platform`, Public, do NOT tick
"Add a README" (this starter already has one). Then, in the starter folder:
```powershell
git init
git add .
git status
git commit -m "Day 1: FastAPI gateway, mock mode, Docker, tests"
git branch -M main
git remote add origin https://github.com/sarvasuddi-balaganesh/llm-serving-platform.git
git push -u origin main
```
Check `git status` before committing: `.venv/` must NOT be listed
(the fixed `.gitignore` handles that). `uv.lock`, created by `uv sync`,
SHOULD be committed — it pins exact dependency versions.
Git may pop a browser sign-in on push — sign in there; never paste a
password or token into chat.

## 3. YOUR exercises (do not skip — these become interview answers)
a. Add a per-IP rate limit (e.g. 30 req/min, in-memory dict is fine)
   returning HTTP 429 + a test.
b. Explain in README (3-4 lines): why a gateway in front of the model
   server at all?
c. Break it on purpose: run with MODEL_MOCK=0 and no Ollama running.
   Note the 502 you get — that error path is a talking point.
   PowerShell: `$env:MODEL_MOCK="0"; uv run uvicorn app.main:app`

## 4. Send Duck
Repo link, `uv run pytest -q` output, and what /health showed.
Next (Day 2): Ollama + `qwen2.5:3b` pull (~2 GB), then kind/kubectl/Helm.
