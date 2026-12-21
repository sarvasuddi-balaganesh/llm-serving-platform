# Day 1 — gateway running locally (~90 min)
Goal: public repo + gateway answering /health and /v1/chat/completions in mock mode.

1. Create public GitHub repo `llm-serving-platform`, unzip this starter into it, first commit.
2. Run it: `docker compose up --build gateway`, then the two curls in README. Screenshot/save output.
3. Run tests: `pip install -r requirements.txt && pytest -q` (3 tests, all should pass).
4. YOUR exercises (do not skip — these become interview answers):
   a. Add a per-IP rate limit (e.g. 30 req/min, in-memory dict is fine) returning HTTP 429 + a test.
   b. Explain in README (3-4 lines): why a gateway in front of the model server at all?
   c. Break it on purpose: set MODEL_MOCK=0 with no Ollama running. Note the 502 you get — that error path is a talking point.
5. Commit + push. Send Duck: GitHub link, laptop OS/RAM/GPU, Docker installed yes/no.
   That decides Day 2: Ollama CPU (llama3.2:3b) vs vLLM GPU, and kind cluster sizing.
