"""Recall@k: para cada pergunta, a fonte esperada aparece nos k primeiros resultados?"""
import json
from pathlib import Path

from rag.store import search

DEFAULT = Path(__file__).resolve().parent.parent / "eval" / "perguntas.json"


def recall_at_k(items, k, db_dir=None):
    ok = 0
    for it in items:
        hits = search(it["pergunta"], k, db_dir)
        fontes = it["fonte"] if isinstance(it["fonte"], list) else [it["fonte"]]
        ok += any(h["source"] in fontes for h in hits)
    return ok / len(items)


def run(path=DEFAULT, ks=(1, 3, 5), db_dir=None):
    items = json.loads(Path(path).read_text(encoding="utf-8"))
    print(f"{len(items)} perguntas de teste")
    for k in ks:
        print(f"recall@{k} = {recall_at_k(items, k, db_dir):.2f}")
