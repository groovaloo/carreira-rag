import argparse
import glob
import sys

from rag.answer import answer, best_facts, format_sources
from rag.chunking import chunk_dir
from rag.store import index


def main(argv=None):
    p = argparse.ArgumentParser(prog="rag")
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("indexar", help="indexa ficheiros .md")
    i.add_argument("ficheiros", nargs="+", help="ficheiros ou padrões glob")
    q = sub.add_parser("perguntar")
    q.add_argument("pergunta")
    q.add_argument("-k", type=int, default=4)
    q.add_argument("--gerar", action="store_true", help="resposta escrita pelo LLM local")
    v = sub.add_parser("vaga")
    v.add_argument("ficheiro")
    g = sub.add_parser("agente", help="compara um anúncio com os documentos (LLM local)")
    g.add_argument("ficheiro")
    e = sub.add_parser("avaliar")
    e.add_argument("--respostas", action="store_true", help="avalia também as respostas do LLM")
    a = p.parse_args(argv)

    if a.cmd == "indexar":
        files = sorted(f for pat in a.ficheiros for f in glob.glob(pat))
        n = index(chunk_dir(files))
        print(f"{n} pedaços indexados de {len(files)} ficheiros.")
    elif a.cmd == "perguntar":
        print(answer(a.pergunta, a.k, generate=a.gerar))
    elif a.cmd == "vaga":
        text = open(a.ficheiro, encoding="utf-8").read()
        hits = best_facts(text)
        for i, h in enumerate(hits, 1):
            print(f"{i}. {h['text'][:300].replace(chr(10), ' ')}\n   fonte: {h['source']} › {h['section']}\n")
    elif a.cmd == "agente":
        from rag.agent import run as run_agent
        print(run_agent(a.ficheiro))
    elif a.cmd == "avaliar":
        from rag.evaluate import run
        run()
        if a.respostas:
            from rag.evaluate_answers import run as run_answers
            run_answers()
    return 0


if __name__ == "__main__":
    sys.exit(main())
