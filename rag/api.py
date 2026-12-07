"""Serviço HTTP do carreira-rag: /health, /ask e /metrics (Prometheus)."""
import time

from fastapi import FastAPI, HTTPException, Query
from prometheus_client import Counter, Histogram, make_asgi_app

from rag.store import search

app = FastAPI(title="carreira-rag")
PEDIDOS = Counter("rag_pedidos_total", "Pedidos a /ask", ["estado"])
LATENCIA = Histogram("rag_latencia_segundos", "Tempo de resposta de /ask")
app.mount("/metrics", make_asgi_app())


@app.get("/health")
def health():
    return {"estado": "ok"}


@app.get("/ask")
def ask(q: str = Query(max_length=2000), k: int = Query(4, ge=1, le=20)):
    if not q.strip():
        PEDIDOS.labels("invalido").inc()
        raise HTTPException(status_code=422, detail="pergunta vazia")
    t0 = time.time()
    try:
        hits = search(q, k)
    except Exception:
        PEDIDOS.labels("erro").inc()
        raise
    LATENCIA.observe(time.time() - t0)
    PEDIDOS.labels("ok").inc()
    return {"pergunta": q, "resultados": [
        {"fonte": h["source"], "secao": h["section"], "similaridade": round(h["score"], 3), "texto": h["text"]}
        for h in hits]}
