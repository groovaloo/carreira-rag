# Diane

**Uma assistente pessoal de IA com agentes, memória e ferramentas reais.**

A Diane não é só um chat: tem um ciclo de decisão (ReAct), usa ferramentas e lembra-se do que importa.

## O que faz
- **Email e calendário** (Google): triagem do email, prazos e lembretes, resumo diário "Hoje".
- **Portais do Estado** (Segurança Social, Finanças, IEFP): consulta através de browser automatizado, só leitura (esta parte foi extraída para o projeto Trataki).
- **Vários agentes** especializados, coordenados por um orquestrador.
- **Memória de longo prazo** e acompanhamento entre sessões; voz (Whisper e TTS).
- **Segurança:** credenciais cifradas; login sempre feito pelo utilizador.

## Tecnologias
Python · FastAPI · SQLite · Playwright · APIs de LLMs (OpenAI)

## Estado
Em uso diário pelo autor.
