"""缓存：因改用纯 BM25（无向量），这里用"归一化问句精确命中"代替向量语义缓存。

相同的问句（忽略大小写/空白）直接返回缓存，省一次生成调用。
报告里应如实说明：这是语义缓存的降级替代，不做相似度匹配。
"""

from __future__ import annotations

from app.domain import Answer

_store: dict[str, Answer] = {}


def _norm(query: str) -> str:
    return "".join(query.lower().split())


def get(query: str) -> Answer | None:
    return _store.get(_norm(query))


def put(query: str, answer: Answer) -> None:
    _store[_norm(query)] = answer


def clear() -> None:
    _store.clear()
