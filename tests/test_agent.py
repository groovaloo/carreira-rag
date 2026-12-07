import json

from rag.agent import build, parse_list, report, verdict

HITS = [{"source": "a.md", "text": "Usa Python."}]


def test_tem_sem_citacao_valida_passa_a_falta():
    assert verdict('{"estado": "tem", "excertos": [9]}', HITS)["estado"] == "falta"
    assert verdict("não é JSON", HITS)["estado"] == "falta"
    assert verdict('{"estado": "tem", "excertos": [1]}', HITS)["fontes"] == ["a.md"]


def test_grafo_reformula_uma_vez_e_regista_os_passos(tmp_path):
    def llm(system, user, max_tokens=300):
        if system.startswith("Extrais"):
            return '["Python", "Java"]'
        if system.startswith("Reescreves"):
            return "Java JVM"
        ok = user.startswith("Requisito: Python")
        return json.dumps({"estado": "tem" if ok else "falta", "excertos": [1] if ok else []})

    trace = tmp_path / "t.jsonl"
    state = build(llm=llm, find=lambda *a: HITS, trace=trace).invoke({"anuncio": "x"})
    passos = [json.loads(line)["passo"] for line in trace.read_text().splitlines()]
    assert passos == ["extrair_requisitos", "avaliar", "avaliar", "reformular", "avaliar"]
    assert "## Tens (1)" in report(state) and "- **Java**" in report(state)


def test_lista_em_topicos():
    assert parse_list("- Python  \n- RAG\n") == ["Python", "RAG"]
    assert parse_list('["Python"]') == ["Python"]
