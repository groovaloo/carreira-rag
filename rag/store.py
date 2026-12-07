"""Embeddings locais + ChromaDB persistente."""
import os
from pathlib import Path

import chromadb

_LOCAL = Path(__file__).resolve().parent.parent / ".venv" / "modelo"
MODEL = os.environ.get("RAG_MODEL") or (
    str(_LOCAL) if (_LOCAL / "model.safetensors").exists() else "intfloat/multilingual-e5-small"
)
DB_DIR = os.environ.get("RAG_DB", str(Path(__file__).resolve().parent.parent / "chroma_db"))
_model = None


def _prefix(kind):
    # os modelos e5 pedem prefixos "query: " / "passage: "
    return {"query": "query: ", "passage": "passage: "}[kind] if ("e5" in MODEL or MODEL == str(_LOCAL)) else ""


def embed(texts, kind="passage"):
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL)
    return _model.encode([_prefix(kind) + t for t in texts], normalize_embeddings=True).tolist()


def collection(db_dir=None, name="carreira"):
    client = chromadb.PersistentClient(path=db_dir or DB_DIR)
    return client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})


def index(chunks, db_dir=None, name="carreira"):
    client = chromadb.PersistentClient(path=db_dir or DB_DIR)
    try:
        client.delete_collection(name)
    except Exception:
        pass
    col = client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})
    if not chunks:
        return 0
    col.add(
        ids=[f"{c['source']}#{c['section']}#{c['chunk']}#{i}" for i, c in enumerate(chunks)],
        documents=[c["text"] for c in chunks],
        embeddings=embed([c["text"] for c in chunks]),
        metadatas=[{"source": c["source"], "section": c["section"], "chunk": c["chunk"]} for c in chunks],
    )
    return len(chunks)


def search(query, k=5, db_dir=None, name="carreira"):
    col = collection(db_dir, name)
    r = col.query(query_embeddings=embed([query], "query"), n_results=k)
    return [
        {"text": d, "score": 1 - dist, **m}
        for d, m, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0])
    ]
