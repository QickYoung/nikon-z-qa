"""参数通道作答：命中 -> 模板化；未载明 -> 拒答。

全程不调用 LLM，数值只来自 products.yaml -> SQLite。
"""

from __future__ import annotations

from app.domain import Answer
from app.spec import parser, repository


def answer(query: str) -> Answer | None:
    """返回参数通道的答案；若判为非参数类查询（未识别机型）则返回 None，交给其他通道。"""
    parsed = parser.parse(query)
    if parsed.model_id is None:
        return None

    product = repository.get_product(parsed.model_id) or {}
    name = product.get("name", parsed.model_id)
    source = product.get("source_url")

    if parsed.param_key is None:
        # 未识别到具体参数键 -> 不是纯参数查询，交给文档通道
        return None

    value = repository.get_param(parsed.model_id, parsed.param_key)
    label = parser.KEY_LABELS.get(parsed.param_key, parsed.param_key)

    if value is None:
        tail = f"（参考官方规格：{source}）" if source else ""
        return Answer(
            text=f"{name} 的「{label}」官方规格未载明{tail}。",
            route="spec",
            refused=True,
        )

    tail = f"\n（来源：{source}）" if source else ""
    return Answer(text=f"{name} 的{label}：{value}{tail}", route="spec")
