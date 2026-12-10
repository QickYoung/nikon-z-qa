"""Prompt 组装：把检索片段编号后喂给模型，强制"只依据片段 + 标引用"。"""

from __future__ import annotations

SYSTEM = (
    "你是一个尼康 Z 系列相机问答助手。规则：\n"
    "1) 只能依据用户提供的资料片段作答，不得引入片段之外的任何数字或事实；\n"
    "2) 每条结论后必须用 [编号] 标注来源，编号对应片段序号；\n"
    "3) 如果片段不足以回答，直说信息不足，不要猜测。"
)


def build_messages(query: str, hits: list) -> list[dict]:
    context = "\n\n".join(f"[{i + 1}] {h.text}" for i, h in enumerate(hits))
    user = (
        f"资料片段：\n{context}\n\n"
        f"问题：{query}\n\n"
        "请依据上述片段回答，并用 [n] 标注每句结论的来源编号。"
    )
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user},
    ]
