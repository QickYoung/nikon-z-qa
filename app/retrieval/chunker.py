"""按固定窗口 + 重叠切块。默认 220 字、重叠 60。"""

from __future__ import annotations


def chunk_text(text: str, size: int = 220, overlap: int = 60) -> list[str]:
    text = " ".join(text.split())
    if not text:
        return []
    if len(text) <= size:
        return [text]

    step = max(1, size - overlap)
    chunks: list[str] = []
    start = 0
    while start < len(text):
        chunks.append(text[start : start + size])
        if start + size >= len(text):
            break
        start += step
    return chunks
