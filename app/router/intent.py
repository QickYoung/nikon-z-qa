"""意图路由：四分类 —— 参数类 / 经验类(doc) / 混合类 / 超范围。规则为主，可解释、离线。"""

from __future__ import annotations

from app.spec import parser

# 非尼康信号（品牌词 + 常见别家机型片段）
_NON_NIKON_BRANDS = [
    "索尼", "sony", "佳能", "canon", "富士", "fujifilm", "fuji",
    "松下", "panasonic", "徕卡", "leica", "哈苏", "hasselblad",
    "奥林巴斯", "理光", "ricoh",
]
_NON_NIKON_MODEL_HINTS = ["a7", "a9", "a1", "a6", "r5", "r6", "r7", "r8", "x-t", "x100", "gfx", "gh5", "gh6"]

# 结合/兼容类信号 -> 混合类
_COMPAT_SIGNALS = ["配", "搭配", "兼容", "能不能", "会不会", "裁切", "转接", "增距", "组合", "合用", "能装", "装得上"]

# 经验/拍摄建议信号。即使问句里出现“快门”“ISO”等参数词，
# 只要用户在问“怎么设/怎么拍”，仍应交给文档通道。
_ADVICE_SIGNALS = [
    "怎么设", "如何设", "怎么调", "如何调", "怎么拍", "如何拍",
    "设置建议", "设置技巧", "设置多少", "参数建议", "拍摄建议",
    "拍摄思路",
    "要注意什么", "需要注意",
]


def _is_non_nikon(query: str) -> bool:
    q = query.lower()
    return any(b in q for b in _NON_NIKON_BRANDS) or any(h in q for h in _NON_NIKON_MODEL_HINTS)


def _has_compat(query: str) -> bool:
    return any(s in query for s in _COMPAT_SIGNALS)


def _has_advice(query: str) -> bool:
    return any(s in query for s in _ADVICE_SIGNALS)


def classify(query: str) -> str:
    """返回 'spec' | 'doc' | 'mixed' | 'out_of_scope'。"""
    model = parser.detect_model(query)
    key = parser.detect_param(query)

    # 没识别到尼康机型，但出现别家品牌/机型 -> 超范围
    if model is None and _is_non_nikon(query):
        return "out_of_scope"

    # 拍摄建议优先于参数词命中，避免“快门怎么设”被当作“查快门规格”
    if model and _has_advice(query):
        return "doc"

    # 机型 + 参数键都命中 -> 纯参数类
    if model and key:
        return "spec"

    # 机型 + 结合/兼容语义 -> 混合类（参数+文档双通道）
    if model and _has_compat(query):
        return "mixed"

    # 其余 -> 经验类（文档通道）
    return "doc"
