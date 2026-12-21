"""Day 1 gateway: health + OpenAI-compatible chat proxy.

Mock mode (MODEL_MOCK=1, the default in docker-compose) lets you verify the
gateway end-to-end before downloading any model or deciding vLLM vs Ollama.
Your Day-1 exercises are marked TODO in DAY1.md - do those yourself, they are
the interview talking points.
"""
import os, time, uuid
import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

MODEL_BASE_URL = os.getenv("MODEL_BASE_URL", "http://localhost:11434/v1")  # Ollama default
MODEL_MOCK = os.getenv("MODEL_MOCK", "1") == "1"
API_KEY = os.getenv("GATEWAY_API_KEY", "")  # empty = no auth (local dev only)

app = FastAPI(title="llm-serving-platform gateway", version="0.1.0-dev")

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str = "llama3.2:3b"
    messages: list[Message] = Field(min_length=1)
    temperature: float = 0.7
    max_tokens: int | None = None

@app.get("/health")
def health():
    return {"status": "ok", "mock_model": MODEL_MOCK, "model_base_url": MODEL_BASE_URL}

@app.post("/v1/chat/completions")
async def chat(req: ChatRequest, request: Request, authorization: str | None = Header(default=None)):
    if API_KEY and authorization != f"Bearer {API_KEY}":
        raise HTTPException(401, "invalid or missing API key")
    start = time.perf_counter()
    request_id = str(uuid.uuid4())
    if MODEL_MOCK:
        body = {
            "id": f"chatcmpl-{request_id}", "object": "chat.completion", "model": req.model,
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant",
                                     "content": f"[mock] gateway received {len(req.messages)} message(s); "
                                                "set MODEL_MOCK=0 once Ollama/vLLM is running."}}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        }
    else:
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                r = await client.post(f"{MODEL_BASE_URL}/chat/completions", json=req.model_dump(exclude_none=True))
            body = r.json()
            if r.status_code >= 400:
                return JSONResponse(body, status_code=r.status_code)
        except httpx.HTTPError as e:
            raise HTTPException(502, f"model server unreachable at {MODEL_BASE_URL}: {e}") from e
    latency_ms = round((time.perf_counter() - start) * 1000, 1)
    # Day 4 turns this print into Prometheus histogram + structured logs.
    print(f"request_id={request_id} model={req.model} latency_ms={latency_ms}", flush=True)
    return JSONResponse(body, headers={"x-request-id": request_id, "x-latency-ms": str(latency_ms)})
