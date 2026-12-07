"""Avalia as respostas geradas com regras verificáveis (sem usar outro LLM como juiz).

- citou: a resposta cita pelo menos um excerto e nenhum número inexistente
- vazia: a resposta é só uma citação, sem texto
- fonte_certa: um dos excertos citados vem do ficheiro esperado
- recusa_certa: nas perguntas sem resposta nos documentos, o modelo diz que não sabe
"""
import json
import re
import time
from pathlib import Path

from rag.answer import SEM_RESPOSTA, generate_answer
from rag.store import search

EVAL = Path(__file__).resolve().parent.parent / "eval"


def score(text, hits, fontes):
    """fontes vazia = pergunta sem resposta nos documentos."""
    recusou = SEM_RESPOSTA.rstrip(".").lower() in text.lower()
    if not fontes:
        return {"recusa_certa": recusou}
    nums = [int(n) for n in re.findall(r"\[(\d+)\]", text)]
    validos = [n for n in nums if 1 <= n <= len(hits)]
    return {
        "citou": bool(nums) and len(validos) == len(nums),
        "fonte_certa": any(hits[n - 1]["source"] in fontes for n in validos),
        "recusou_mal": recusou,
        "vazia": len(re.sub(r"\[\d+\]", "", text).split()) < 2,
    }


def run(k=4, db_dir=None, out=EVAL / "respostas.json"):
    items = json.loads((EVAL / "perguntas.json").read_text(encoding="utf-8"))
    items += json.loads((EVAL / "sem_resposta.json").read_text(encoding="utf-8"))
    rows = []
    for it in items:
        fontes = it.get("fonte", [])
        fontes = fontes if isinstance(fontes, list) else [fontes]
        hits = search(it["pergunta"], k, db_dir)
        t0 = time.time()
        text = generate_answer(it["pergunta"], hits)
        rows.append({"pergunta": it["pergunta"], "resposta": text,
                     "segundos": round(time.time() - t0, 1), **score(text, hits, fontes)})
        print(f"{len(rows)}/{len(items)} ({rows[-1]['segundos']} s)", flush=True)
    Path(out).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for m in ("citou", "vazia", "fonte_certa", "recusou_mal", "recusa_certa"):
        vals = [r[m] for r in rows if m in r]
        print(f"{m} = {sum(vals)}/{len(vals)}")
    print(f"tempo médio = {sum(r['segundos'] for r in rows) / len(rows):.1f} s")
