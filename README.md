# carreira-rag

Protótipo de **RAG** (retrieval-augmented generation) local, com base vetorial, para responder a perguntas sobre um percurso profissional com **citação das fontes**, e para escolher os factos mais relevantes para um anúncio de emprego.

## Resposta gerada por um LLM local (opcional)
Com um servidor compatível com a API da OpenAI em `127.0.0.1:8080` (testado com `llama-server` do llama.cpp e Qwen3-4B):

```
llama-server -m Qwen3-4B-Q4_K_M.gguf --port 8080 -c 4096 --jinja
python -m rag.cli perguntar "Que tecnologias usa o Trataki?" --gerar
python -m rag.cli avaliar --respostas
```

O modelo responde só com base nos excertos, cita-os e diz quando não sabe. Resultados e limites em `eval/RESULTADOS.md`. Nada sai do computador.

## Agente (LangGraph)
`python -m rag.cli agente examples/vaga_exemplo.txt` (precisa do LLM local) compara um anúncio com os documentos:

extrair requisitos → procurar e julgar cada um → reformular a pesquisa dos que faltam (uma vez) → relatório.

Cada passo fica em `traces/agente.jsonl` (tempo, pesquisa, excertos usados, decisão). Um "tem" sem citação a um excerto existente passa a "falta".

**Limites vistos no teste:** a citação existir não garante que o raciocínio está certo. O modelo afirmou que o SQLite é uma base de dados vetorial (não é) e atribuiu à Diane o cliente-piloto, que era da Mecano IA. O relatório tem de ser revisto por uma pessoa.

*English version below.*

## O que é RAG

Um modelo de linguagem não sabe nada sobre os teus documentos. RAG resolve isso em dois passos:

1. **Recuperação:** os documentos são divididos em pedaços, cada pedaço é convertido num vetor (embedding) que representa o seu significado, e os vetores são guardados numa base vetorial. Uma pergunta é convertida no mesmo tipo de vetor e a base devolve os pedaços mais próximos em significado (não só por palavras iguais).
2. **Geração:** esses pedaços são dados a um LLM como contexto, e a resposta cita de onde veio cada informação.

Neste protótipo a **recuperação está sempre ligada e é 100% local**. A geração com LLM é **opcional** (`--gerar`): sem ela, a resposta são os excertos recuperados com as fontes.

## Arquitetura

```
ficheiros .md ──► chunking ──► embeddings ──► ChromaDB (disco)
                  (secções +    (multilingual-      │
                  janelas com    e5-small, local)   │
                  sobreposição)                     ▼
pergunta / anúncio ──► embedding ──► top-k pedaços ──► resposta com fontes
```

- `rag/chunking.py`: divide por cabeçalhos Markdown e depois em janelas de ~600 caracteres com 120 de sobreposição; guarda ficheiro, secção e nº do pedaço.
- `rag/store.py`: embeddings com `sentence-transformers` (modelo `intfloat/multilingual-e5-small`, corre no CPU) e ChromaDB persistente com distância de cosseno.
- `rag/answer.py`: `perguntar` (top-k com fontes) e `vaga` (8 factos mais relevantes, sem repetir a mesma secção).
- `rag/evaluate.py` + `eval/perguntas.json`: avaliação com **recall@k**.

## Como correr

```bash
python3 -m venv .venv
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -r requirements.txt

# indexar (o corpus real fica em data/, fora do git; para testar usa o de exemplo)
.venv/bin/python -m rag.cli indexar 'examples/corpus_exemplo/*.md'

.venv/bin/python -m rag.cli perguntar "Que projeto usa MCP?"
.venv/bin/python -m rag.cli vaga examples/vaga_exemplo.txt
.venv/bin/python -m rag.cli avaliar
.venv/bin/python -m pytest -q
```

Variáveis opcionais: `RAG_MODEL` (outro modelo de embeddings), `RAG_DB` (pasta da base).

## Avaliação

`eval/perguntas.json` tem perguntas com o(s) ficheiro(s) onde a resposta está. **recall@k** = fração das perguntas em que um desses ficheiros aparece entre os k primeiros pedaços recuperados. Mede a **recuperação**, não a qualidade de uma resposta gerada. Os resultados reais estão em `eval/RESULTADOS.md`.

## Privacidade

O corpus real (CV) tem dados pessoais e fica em `data/`, ignorado pelo git. O corpus de exemplo só tem descrições curtas de projetos, sem dados pessoais, e é o que a avaliação usa.

O serviço HTTP não tem autenticação: o `docker-compose.yml` só o expõe a este computador. Não o publiques na internet assim.

---

## English

A local **RAG** (retrieval-augmented generation) prototype with a vector database. It answers questions about a professional background **citing its sources**, and picks the facts most relevant to a job ad.

**What RAG is:** documents are split into chunks, each chunk is turned into an embedding vector, and the vectors are stored in a vector database. A question is embedded the same way and the database returns the chunks closest in meaning. Those chunks can then be passed to an LLM to generate a grounded, cited answer. Here **retrieval is always on and fully local**; LLM generation is optional (`--gerar`, local model via an OpenAI-compatible server); without it the output is the retrieved excerpts plus their sources.

**Architecture:** Markdown chunking (by heading, then ~600-char windows with 120-char overlap, with file/section metadata) → local embeddings (`intfloat/multilingual-e5-small` via `sentence-transformers`, CPU) → persistent ChromaDB (cosine) → top-k retrieval. Commands: `indexar` (index), `perguntar` (ask), `vaga` (top 8 facts for a job ad), `avaliar` (evaluate).

**Evaluation:** recall@k over the questions in `eval/perguntas.json`: share of questions whose expected source file appears in the top-k retrieved chunks. It measures retrieval only. Real numbers are in `eval/RESULTADOS.md`.

**Run:** see the commands above. The real corpus (with personal data) lives in `data/`, which is git-ignored; `examples/corpus_exemplo/` holds short project descriptions only, and the evaluation runs on it. The HTTP service has no authentication, so Compose binds it to localhost only.

---

## Operação / Operations (DevOps)

Testado em 06/12/2026 (Ubuntu 24.04, Docker 29, kind 0.30, Terraform 1.9, kubectl 1.37).

| Componente | Ficheiros | Como correr |
|---|---|---|
| Serviço HTTP (`/health`, `/ask`, `/metrics`) | `rag/api.py` | `uvicorn rag.api:app` |
| Contentor | `Dockerfile` | `docker build -t carreira-rag:local .` |
| Vários serviços + monitorização | `docker-compose.yml`, `monitoring/prometheus.yml` | `docker compose up -d` (RAG :8000, Prometheus :9090, Grafana :3000) |
| CI/CD | `.github/workflows/ci.yml` | testes a cada push; imagem publicada no GHCR em `main` |
| Kubernetes | `k8s/deployment.yaml` | `kubectl apply -f k8s/` |
| Infraestrutura como código | `terraform/main.tf` | `terraform init && terraform apply` (cluster kind local + deploy) |

Nota: com Docker 29 e kind 0.30, `kind load docker-image` falha ("unknown containerd config version"); contorno usado: `docker save carreira-rag:local | docker exec -i carreira-rag-control-plane ctr -n k8s.io images import --all-platforms -`.

English: the service runs as a container, behind Docker Compose with Prometheus scraping `/metrics` and Grafana, is built and tested by GitHub Actions, and deploys to a local Kubernetes (kind) cluster created and configured with Terraform. Verified end to end: `/health` and `/ask` answer inside the cluster; Prometheus scrapes the request counter.

### AWS com Terraform (LocalStack) / AWS with Terraform (LocalStack)
`terraform-aws/main.tf` descreve em código uma infraestrutura AWS: VPC, sub-rede privada, grupo de segurança, bucket S3 de backups (com versões e sem acesso público; ainda sem cifragem configurada), papel IAM de privilégio mínimo, grupo de registos e alarme no CloudWatch (10 recursos). Testada com o **LocalStack 4.4** (AWS simulada, `docker run -p 4566:4566 localstack/localstack:4.4`); `terraform plan` sem diferenças depois do `apply`. **Não foi aplicada numa conta AWS real.** Para a AWS real, remover o bloco `endpoints` e as chaves de teste.

English: AWS infrastructure as code (VPC, private subnet, security group, S3 backup bucket, least-privilege IAM role, CloudWatch log group and alarm; 10 resources), applied against LocalStack 4.4 (simulated AWS). Not applied to a real AWS account.

## Licença / License
MIT. Ver / see [LICENSE](LICENSE).
