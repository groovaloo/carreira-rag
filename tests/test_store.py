import pytest
pytest.importorskip("chromadb")
pytest.importorskip("sentence_transformers")
from rag.store import index, search


def test_index_and_search(tmp_path):
    chunks = [
        {"text": "Servidor MCP para portais do Estado", "source": "a.md", "section": "A", "chunk": 0},
        {"text": "Bot de Telegram para oficinas automóveis", "source": "b.md", "section": "B", "chunk": 0},
    ]
    assert index(chunks, str(tmp_path)) == 2
    hits = search("oficina de carros", 1, str(tmp_path))
    assert hits[0]["source"] == "b.md"
