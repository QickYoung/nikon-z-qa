"""无外部生成服务时的抽取式回答。

从多个检索片段中挑选与问题最相关的句子，并为每句保留原片段编号。
这是降级路径：不生成新事实，只重组已有证据。
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher

from app.retrieval import bm25

_HEADING = re.compile(r"^\s*#{1,6}\s*")
_PUNCT = re.compile(r"[^\w\u4e00-\u9fff]+")
_GENERIC_TERMS = {
    "怎么", "如何", "什么", "多少", "设置", "拍摄", "拍", "使用",
    "建议", "参数", "注意", "需要", "可以", "应该",
}
_TERM_EXPANSIONS = {
    "银河": {"银河", "星空"},
    "星轨": {"星轨", "星空"},
    "夜景": {"夜景", "弱光"},
}


def _sentences(text: str) -> list[str]:
    """清理 Markdown 标题，并按中英文句末标点和换行切句。"""
    text = _HEADING.sub("", text, count=1)
    text = text.replace("\r", "\n")
    parts = re.split(r"(?<=[。！？；!?;])|\n+", text)
    return [" ".join(p.split()).strip() for p in parts if p and p.strip()]


def _query_terms(query: str, model: str | None) -> set[str]:
    terms: set[str] = set()
    for token in bm25.clean_query(query, model):
        token = _PUNCT.sub("", token)
        if len(token) >= 2 and not token.isdigit() and token not in _GENERIC_TERMS:
            terms.update(_TERM_EXPANSIONS.get(token, {token}))
    return terms


def answer(query: str, hits: list, max_sentences: int = 2) -> str:
    """返回带 `[n]` 引用的抽取式摘要；hits 顺序即引用编号。"""
    if not hits:
        return ""

    from app.spec import parser

    model = parser.detect_model(query)
    terms = _query_terms(query, model)
    candidates: list[tuple[float, int, str]] = []

    for idx, hit in enumerate(hits, 1):
        for sentence in _sentences(hit.text):
            if len(sentence) < 8:
                continue
            folded = sentence.lower()
            overlap = sum(1 + min(len(term), 4) for term in terms if term in folded)
            if terms and overlap == 0:
                continue
            # 轻微保留检索排序，但不让单个高分片段垄断全部句子。
            score = overlap + max(hit.score, 0.0) * 0.15
            candidates.append((score, idx, sentence))

    candidates.sort(key=lambda item: (item[0], -item[1]), reverse=True)

    selected: list[tuple[int, str]] = []
    seen: set[str] = set()
    used_per_hit: dict[int, int] = {}
    for _score, idx, sentence in candidates:
        if sentence in seen or used_per_hit.get(idx, 0) >= 2:
            continue
        if any(SequenceMatcher(None, sentence, existing).ratio() > 0.62 for existing in seen):
            continue
        if len(sentence) > 240:
            sentence = sentence[:237].rstrip("，,。；; ") + "……"
        selected.append((idx, sentence))
        seen.add(sentence)
        used_per_hit[idx] = used_per_hit.get(idx, 0) + 1
        if len(selected) >= max_sentences:
            break

    if not selected:
        first = _sentences(hits[0].text)
        if first:
            selected = [(1, first[0])]

    return "根据现有资料：\n" + "\n".join(
        f"- {sentence}[{idx}]" for idx, sentence in selected
    )
