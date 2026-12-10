"""引用校验：抽取答案中的 [n] 编号，判断是否落在片段范围内。

注意：这里只校验"编号合法性"，不做"语义是否支撑"的判断（那是更重的活）。
报告里应如实写清这个边界。
"""

from __future__ import annotations

import re

_RE = re.compile(r"\[(\d+)\]")


def extract(text: str) -> list[int]:
    return [int(x) for x in _RE.findall(text)]


def validate(text: str, n_hits: int) -> tuple[list[int], list[int], list[int]]:
    """返回 (全部编号, 合法编号, 越界编号)。合法范围是 [1, n_hits]。"""
    idxs = extract(text)
    valid = [i for i in idxs if 1 <= i <= n_hits]
    invalid = [i for i in idxs if not (1 <= i <= n_hits)]
    return idxs, valid, invalid
