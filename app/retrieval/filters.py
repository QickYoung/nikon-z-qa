"""元数据过滤：按机型 / 主题筛选候选块。"""

from __future__ import annotations


def apply(
    scored: list[tuple[dict, float]],
    model: str | None = None,
    topic: str | None = None,
    include_general: bool = False,
):
    """scored: [(chunk_dict, score)] -> 过滤后的同结构列表。

    include_general=True 时，通用块(model=NULL)也会被保留（供文档通道跨机型使用）。
    """
    out = []
    for chunk, score in scored:
        if model:
            cm = chunk.get("model")
            if cm != model and not (include_general and cm is None):
                continue
        if topic and chunk.get("topic") != topic:
            continue
        out.append((chunk, score))
    return out
