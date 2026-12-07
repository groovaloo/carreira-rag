from fastapi.testclient import TestClient

from rag.api import app

c = TestClient(app)


def test_health():
    r = c.get("/health")
    assert r.status_code == 200 and r.json() == {"estado": "ok"}


def test_ask_pergunta_vazia():
    assert c.get("/ask", params={"q": "  "}).status_code == 422


def test_metrics_expostas():
    assert "rag_pedidos_total" in c.get("/metrics/").text


def test_ask_recusa_pedidos_exagerados():
    assert c.get("/ask", params={"q": "a", "k": 1000}).status_code == 422
    assert c.get("/ask", params={"q": "a" * 5000}).status_code == 422
