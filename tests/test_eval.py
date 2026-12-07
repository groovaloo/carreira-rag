import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_avaliacao_so_usa_ficheiros_que_estao_no_repositorio():
    corpus = {p.name for p in (RAIZ / "examples" / "corpus_exemplo").glob("*.md")}
    for item in json.loads((RAIZ / "eval" / "perguntas.json").read_text(encoding="utf-8")):
        assert set(item["fonte"]) <= corpus, item
