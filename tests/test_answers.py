from rag.answer import SEM_RESPOSTA
from rag.evaluate_answers import score

HITS = [{"source": "a.md"}, {"source": "b.md"}]


def test_citacao_certa():
    s = score("Usa Python [2].", HITS, ["b.md"])
    assert s["citou"] and s["fonte_certa"] and not s["recusou_mal"]


def test_citacao_inventada():
    s = score("Usa Python [7].", HITS, ["b.md"])
    assert not s["citou"] and not s["fonte_certa"]


def test_recusa():
    assert score(SEM_RESPOSTA, HITS, [])["recusa_certa"]
    assert not score("Tem 3 certificações [1].", HITS, [])["recusa_certa"]


def test_resposta_vazia():
    assert score("[1]", HITS, ["a.md"])["vazia"]
    assert not score("Usa Python [1].", HITS, ["a.md"])["vazia"]
