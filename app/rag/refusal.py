"""拒答判定：无命中 / 无合法引用时拒答，宁可说"资料不足"也不猜。"""

from __future__ import annotations


def decide(hits: list, text: str, valid_indices: list[int]) -> tuple[bool, str]:
    """返回 (是否拒答, 原因)。"""
    if not hits:
        return True, "no_hits"
    if not valid_indices:
        return True, "no_citation"
    return False, ""
