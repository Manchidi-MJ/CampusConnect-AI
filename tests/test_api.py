from fastapi.testclient import TestClient
import main


def test_home(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "running"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_kb_status(client):
    r = client.get("/knowledge-base/status")
    assert r.status_code == 200
    assert r.json()["article_count"] == 3


def test_chat_relevant(client, mock_gemini):
    r = client.post("/chat", json={"message": "How do I register for my university modules in CampusNet?"})
    assert r.status_code == 200
    data = r.json()
    assert data["grounded"] is True
    assert any(s["url"] for s in data["sources"])


def test_chat_unsupported_no_gemini(client, monkeypatch):
    called = {"n": 0}

    class FakeInteractions:
        def create(self, **kwargs):
            called["n"] += 1
            raise RuntimeError("should not be called")

    fake = type("C", (), {})()
    fake.interactions = FakeInteractions()
    monkeypatch.setattr(main, "client", fake)

    r = client.post("/chat", json={"message": "What is the exact tuition fee for next semester?"})
    assert r.status_code == 200
    data = r.json()
    assert data["grounded"] is False
    assert data["sources"] == []
    assert called["n"] == 0


def test_chat_empty(client):
    r = client.post("/chat", json={"message": "   "})
    assert r.status_code == 422


def test_chat_missing(client):
    r = client.post("/chat", json={})
    assert r.status_code == 422


def test_chat_too_long(client):
    r = client.post("/chat", json={"message": "a" * 1001})
    assert r.status_code == 422
