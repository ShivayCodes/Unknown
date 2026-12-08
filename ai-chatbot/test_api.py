from fastapi.testclient import TestClient

from app import main


async def fake_complete(messages):
    return "hi there"


async def fake_stream(messages):
    for t in ["hel", "lo"]:
        yield t


def test_chat_saves_history(monkeypatch):
    monkeypatch.setattr(main.llm, "complete", fake_complete)
    c = TestClient(main.app)
    r = c.post("/api/chat", json={"session_id": "s1", "message": "hello"})
    assert r.status_code == 200 and r.json()["reply"] == "hi there"
    assert len(main.store.history("s1")) == 2


def test_stream_and_reset(monkeypatch):
    monkeypatch.setattr(main.llm, "stream", fake_stream)
    c = TestClient(main.app)
    r = c.post("/api/chat/stream", json={"session_id": "s2", "message": "hello"})
    assert '"hel"' in r.text and "[DONE]" in r.text
    assert c.delete("/api/sessions/s2").status_code == 204
    assert main.store.history("s2") == []
