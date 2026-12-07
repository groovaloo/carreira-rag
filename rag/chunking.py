"""Divide documentos em pedaços com sobreposição e metadados da fonte."""
import re
from pathlib import Path


def split_sections(text):
    """Separa por cabeçalhos Markdown; devolve [(titulo, corpo)]."""
    parts, title, buf = [], "", []
    for line in text.splitlines():
        if re.match(r"^#{1,3} ", line):
            if "".join(buf).strip():
                parts.append((title, "\n".join(buf).strip()))
            title, buf = line.lstrip("# ").strip(), []
        else:
            buf.append(line)
    if "".join(buf).strip():
        parts.append((title, "\n".join(buf).strip()))
    return parts


def chunk_text(text, size=600, overlap=120):
    """Janelas de `size` caracteres com `overlap` de sobreposição."""
    if overlap >= size:
        raise ValueError("overlap tem de ser menor que size")
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []
    out, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):  # tenta cortar em fim de linha/frase
            cut = max(text.rfind("\n", start, end), text.rfind(". ", start, end))
            if cut > start + size // 2:
                end = cut + 1
        out.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return out


def chunk_file(path, size=600, overlap=120):
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    chunks = []
    for title, body in split_sections(text):
        for i, c in enumerate(chunk_text(body, size, overlap)):
            chunks.append({
                "text": (title + "\n" + c) if title else c,
                "source": path.name,
                "section": title,
                "chunk": i,
            })
    return chunks


def chunk_dir(files, size=600, overlap=120):
    out = []
    for f in files:
        out.extend(chunk_file(f, size, overlap))
    return out
