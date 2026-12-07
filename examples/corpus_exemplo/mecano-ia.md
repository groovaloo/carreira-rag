# Mecano IA (Sofia)

**Uma secretária virtual para oficinas automóveis, no Telegram.**

A Sofia atende os clientes da oficina a qualquer hora, por texto ou por voz, e avisa o patrão do que importa.

## O que faz
- **Cliente:** primeiro um fluxo fixo e seguro (nome, telemóvel, assunto), depois conversa livre com IA, em português ou inglês.
- **Patrão:** menu de botões para consultar e gerir pedidos e agenda; pode também falar diretamente com a IA.
- **Segurança:** filtros que impedem a IA de inventar preços ou marcar o que o plano não permite; dados pessoais dos clientes cifrados.
- **Várias oficinas no mesmo sistema** (multi-tenant), cada uma com o seu bot, plano (Basic, Standard ou Premium) e bases de dados; testado com bots simulados.
- **Armazém e encomendas** consultados por MCP, com um programa de oficina de demonstração.

## Estado
Testado ponta a ponta com um cliente-piloto real (uma oficina de detailing automóvel).

## Tecnologias
Python · python-telegram-bot · SQLite · OpenAI (texto, Whisper, TTS)

## Como correr
Copiar `.env.example` para `.env`, preencher as chaves, `pip install -r requirements.txt` e `python main.py`.
