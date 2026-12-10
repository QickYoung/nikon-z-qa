"""中文分词（BM25 用）。jieba 纯本地，无外部依赖。"""

from __future__ import annotations

import jieba

jieba.setLogLevel(20)  # 抑制 "Building prefix dict..." 之类日志


def tokenize(text: str) -> list[str]:
    return [t for t in jieba.lcut(text.lower()) if t.strip()]
