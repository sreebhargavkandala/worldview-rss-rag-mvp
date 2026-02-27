from __future__ import annotations
import re

_ws = re.compile(r"\s+")
_bad = re.compile(r"\u0000")

def clean_text_basic(text: str) -> str:
    text = _bad.sub("", text or "")
    text = _ws.sub(" ", text).strip()
    return text

def chunk_text(text: str, target_chars: int = 1200, overlap: int = 200) -> list[str]:
    text = clean_text_basic(text)
    if not text:
        return []
    chunks: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        j = min(n, i + target_chars)
        chunks.append(text[i:j])
        if j == n:
            break
        i = max(0, j - overlap)
    return chunks