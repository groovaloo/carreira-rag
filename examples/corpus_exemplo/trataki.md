# Trataki

**Um servidor MCP que deixa um assistente de IA consultar os portais do Estado português por ti.**

Segurança Social Direta, Portal das Finanças, IEFP Online e gov.pt, tudo através de um único servidor que qualquer agente compatível com MCP pode usar (Claude, assistentes próprios, etc.).

## Porque existe
Os portais públicos não têm API. O Trataki automatiza o browser (Playwright) e transforma cada portal numa ferramenta que um agente de IA consegue chamar: "que prazos tenho?", "que faturas estão por classificar?", "qual o estado da minha inscrição?".

## O que o distingue
- **Só leitura por regra**, gravada no código. Nada se submete sem decisão humana explícita.
- **O login é sempre feito por ti**, na janela do browser. O Trataki nunca escreve nem guarda passwords; só reutiliza a sessão, com cookies **cifrados** por utilizador.
- **Módulos à escolha** e **multi-utilizador**, com sessões isoladas.

## Tecnologias
Python · Playwright · MCP · cifra Fernet

## Como correr
```bash
pip install -r requirements.txt
playwright install chromium
export TRATAKI_MASTER_KEY=$(openssl rand -base64 32)
python3 server.py
```
O servidor fala por stdio: liga-lhe um cliente MCP.

## Estado
Em uso real para um assistente pessoal. Transporte só por stdio; pedidos de utilizadores diferentes são serializados.
