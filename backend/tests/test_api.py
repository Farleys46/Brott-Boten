from fastapi.testclient import TestClient

from backend import api


def test_chat_fel_ger_500(monkeypatch):
    async def trasig(_):
        raise RuntimeError("test")

    monkeypatch.setattr(api, "svara", trasig)
    resp = TestClient(api.app).post("/chat", json={"question": "hej"})
    assert resp.status_code == 500
    assert resp.json()["detail"] == "Fel vid RAG-anropet"


def test_chat_for_kort_fraga_ger_422():
    resp = TestClient(api.app).post("/chat", json={"question": "a"})
    assert resp.status_code == 422


def test_health_ok():
    resp = TestClient(api.app).get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
