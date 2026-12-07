"""Cliente mínimo para um LLM local com API compatível com a da OpenAI (llama-server, Ollama)."""
import os
import re

import httpx

URL = os.environ.get("RAG_LLM_URL", "http://127.0.0.1:8080/v1")


def chat(system, user, max_tokens=300):
    r = httpx.post(
        f"{URL}/chat/completions",
        json={
            "model": os.environ.get("RAG_LLM_MODEL", "local"),
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0,
            "max_tokens": max_tokens,
            # Qwen3: sem "pensamento", para responder depressa em CPU
            "chat_template_kwargs": {"enable_thinking": False},
        },
        timeout=300,
    )
    r.raise_for_status()
    text = r.json()["choices"][0]["message"]["content"]
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
