# MMECO

**Protótipo de uma blockchain própria, construída com Substrate (Rust).**

## O que faz
Três módulos (pallets): reputação por área de trabalho, projetos com avaliação e recompensa em moeda, e governação com propostas e votação com prazo.

## Regras de segurança
Só a administração avalia projetos; uma recompensa que não possa ser paga é recusada; uma votação só se encerra depois do prazo.

## Tecnologias
Rust · Substrate (polkadot-sdk) · consenso Aura e GRANDPA

## Estado
Protótipo: o nó compila, produz e finaliza blocos numa rede de desenvolvimento. Não há rede pública.
