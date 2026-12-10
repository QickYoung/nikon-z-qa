"""文档通道 RAG：检索 -> Prompt -> 生成 -> 引用校验 -> 拒答/兜底。"""

from __future__ import annotations

from app.domain import Answer, Citation
from app.llm.client import LLMGateway
from app.rag import citation, extractive, prompt, refusal
from app.retrieval import bm25
from app.spec import parser

REFUSE_TEXT = "抱歉，现有资料不足以可靠回答这个问题。可以换个问法，或参考尼康官方规格与说明。"

_gateway: LLMGateway | None = None


def _gw() -> LLMGateway:
    global _gateway
    if _gateway is None:
        _gateway = LLMGateway()
    return _gateway


def answer(query: str, top_k: int = 5) -> Answer:
    # 问句里若点名机型，则按机型过滤；否则全库检索
    model = parser.detect_model(query)
    hits = bm25.search(query, top_k=top_k, model=model)
    if not hits:
        return Answer(text=REFUSE_TEXT, route="doc", refused=True, degraded=["no_hits"])

    degraded: list[str] = []
    try:
        text = _gw().chat(prompt.build_messages(query, hits))
    except Exception:  # 生成服务不可用 -> 跨片段抽取相关句子并保留引用
        text = extractive.answer(query, hits)
        degraded.append("gen_fallback")

    _idxs, valid, invalid = citation.validate(text, len(hits))
    if invalid:
        degraded.append("invalid_citation")

    refuse, reason = refusal.decide(hits, text, valid)
    citations = [
        Citation(index=i, doc_id=hits[i - 1].doc_id, chunk_id=hits[i - 1].chunk_id)
        for i in sorted(set(valid))
    ]
    if refuse:
        return Answer(
            text=REFUSE_TEXT,
            route="doc",
            refused=True,
            citations=citations,
            degraded=degraded + [reason],
        )
    return Answer(text=text, citations=citations, route="doc", degraded=degraded)
