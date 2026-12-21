import os
os.environ["MODEL_MOCK"] = "1"
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)

def test_health():
    r = client.get("/health"); assert r.status_code == 200 and r.json()["status"] == "ok"

def test_chat_mock_shape():
    r = client.post("/v1/chat/completions", json={"messages": [{"role": "user", "content": "hi"}]})
    assert r.status_code == 200
    assert r.json()["choices"][0]["message"]["role"] == "assistant"
    assert r.headers["x-request-id"]

def test_chat_rejects_empty_messages():
    assert client.post("/v1/chat/completions", json={"messages": []}).status_code == 422
