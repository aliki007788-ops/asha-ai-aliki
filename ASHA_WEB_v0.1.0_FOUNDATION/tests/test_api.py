import os
import tempfile
from pathlib import Path

# Isolate SQLite for the tests before importing the ASHA application.
_tmp = tempfile.TemporaryDirectory()
os.environ["ASHA_DATA_DIR"] = _tmp.name
os.environ["ASHA_APP_SECRET"] = "test-secret-with-more-than-thirty-two-characters"
os.environ["ASHA_ENGINE"] = "offline"

from fastapi.testclient import TestClient
from backend.app.main import app


def test_health_and_capabilities_are_truthful():
    with TestClient(app) as client:
        h = client.get("/api/v1/health")
        assert h.status_code == 200
        assert h.json()["status"] == "ok"
        assert h.headers.get("x-content-type-options") == "nosniff"
        caps = client.get("/api/v1/capabilities").json()
        assert caps["persistent_conversations"]["available"] is True
        assert caps["chat"]["available"] is False
        assert caps["billing"]["available"] is False


def test_chat_persists_conversation_and_messages():
    with TestClient(app) as client:
        response = client.post("/chat/stream", json={"message": "سلام آشا", "category": "general"})
        assert response.status_code == 200
        assert client.cookies.get("asha_visitor") is not None
        assert "HttpOnly" in response.headers.get("set-cookie", "")
        assert "conversation_id" in response.text
        assert "هسته و حافظه محلی آشا فعال‌اند" in response.text
        conversations = client.get("/api/v1/conversations").json()["items"]
        assert len(conversations) == 1
        cid = conversations[0]["id"]
        messages = client.get(f"/api/v1/conversations/{cid}/messages").json()["items"]
        assert [x["role"] for x in messages] == ["user", "assistant"]
        assert messages[0]["content"] == "سلام آشا"


def test_guest_isolation_between_clients():
    with TestClient(app) as first, TestClient(app) as second:
        first.post("/api/v1/memories", json={"content": "حافظه خصوصی نشست اول"})
        first_rows = first.get("/api/v1/memories").json()["items"]
        second_rows = second.get("/api/v1/memories").json()["items"]
        assert len(first_rows) == 1
        assert second_rows == []


def test_safe_calculator_and_rejects_code_execution():
    with TestClient(app) as client:
        good = client.post("/api/v1/skills/calculator", json={"expression": "(12 + 8) * 3"})
        assert good.status_code == 200 and good.json()["result"] == 60
        bad = client.post("/api/v1/skills/calculator", json={"expression": "__import__('os').system('whoami')"})
        assert bad.status_code == 422


def test_invalid_origin_rejected_for_writes():
    with TestClient(app) as client:
        response = client.post("/api/v1/memories", headers={"Origin": "https://evil.example"}, json={"content": "x"})
        assert response.status_code == 403


def test_configured_engine_streaming_path(monkeypatch):
    import backend.app.main as module

    async def fake_stream(messages, deep_think):
        assert messages[0]["role"] == "system"
        assert deep_think is True
        yield "پاسخ "
        yield "آزمایشی موتور"

    monkeypatch.setattr(module, "ENGINE_KIND", "openai-compatible")
    monkeypatch.setattr(module, "ENGINE_BASE_URL", "http://model.test/v1")
    monkeypatch.setattr(module, "ENGINE_MODEL", "test-model")
    monkeypatch.setattr(module, "stream_openai_compatible", fake_stream)

    with TestClient(app) as client:
        response = client.post("/chat/stream", json={"message": "این تست است", "deep_think": True})
        assert response.status_code == 200
        assert '"content": "پاسخ "' in response.text
        assert '"content": "آزمایشی موتور"' in response.text
        assert '"done": true' in response.text
        rows = client.get("/api/v1/conversations").json()["items"]
        cid = rows[0]["id"]
        messages = client.get(f"/api/v1/conversations/{cid}/messages").json()["items"]
        assert messages[-1]["content"] == "پاسخ آزمایشی موتور"
