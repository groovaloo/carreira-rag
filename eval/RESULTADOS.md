# Resultados da avaliação (07/12/2026)

Reproduzível com o que está no repositório:

```
python -m rag.cli indexar 'examples/corpus_exemplo/*.md'
python -m rag.cli avaliar              # recuperação
python -m rag.cli avaliar --respostas  # precisa do LLM local
```

- Corpus: 5 descrições de projetos → 24 pedaços.
- Embeddings: `intfloat/multilingual-e5-small` (CPU). Base: ChromaDB, distância de cosseno.
- Perguntas: 20 com resposta (`perguntas.json`) e 5 sem resposta (`sem_resposta.json`).

## Recuperação
| Métrica | Valor |
|---|---|
| recall@1 | 0.95 |
| recall@3 | 1.00 |
| recall@5 | 1.00 |

## Respostas geradas
Qwen3-4B (Q4_K_M) com llama.cpp, em CPU, k=4, temperatura 0.

| Medida (regras automáticas) | Resultado |
|---|---|
| Cita um excerto que existe | 20/20 |
| Cita o ficheiro esperado | 20/20 |
| Recusa quando devia responder | 0/20 |
| Recusa quando não há resposta | 5/5 |
| Resposta vazia (só a citação) | 2/20 |
| Tempo médio por resposta | 4,7 s |

## Revisão à mão: o que as regras não apanham
- **Uma resposta errada:** disse que é o Trataki que usa o orquestrador de agentes; é a Diane.
- **Duas respostas vazias**, só com o número da citação.
- Uma resposta vaga ("presentes no sistema") e uma que não responde ao "como" (cifra dos cookies; os documentos também não o explicam).

Ou seja: citar uma fonte não garante que a resposta está certa.

## Limites
- Corpus pequeno e fácil; perguntas escritas por quem conhece os documentos.
- Sem comparação com outros modelos, tamanhos de pedaço ou pesquisa híbrida (BM25).
