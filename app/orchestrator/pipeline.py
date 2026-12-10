"""编排层主干：路由 -> 调用通道 -> 合并 -> 追踪/缓存。

固定主干 + 受控决策点（意图路由 / 通道选择 / 结果合并）。
"""

from __future__ import annotations

from app.cache import semantic as cache
from app.domain import Answer
from app.obs import trace
from app.rag import generator as rag_generator
from app.router import intent
from app.spec import answerer as spec_answerer

OUT_OF_SCOPE_TEXT = "抱歉，本系统只回答尼康 Z 系列相关问题，暂不支持其他品牌机型的咨询。"
REFUSE_TEXT = "抱歉，现有资料不足以可靠回答这个问题。"


def _merge(spec_ans: Answer | None, doc_ans: Answer | None) -> Answer:
    """混合类：合并参数通道与文档通道结果。"""
    spec_ok = spec_ans is not None and not spec_ans.refused and spec_ans.text
    if spec_ok and doc_ans is not None:
        text = f"{spec_ans.text}\n\n{doc_ans.text}"
        return Answer(
            text=text,
            citations=doc_ans.citations,
            route="mixed",
            refused=doc_ans.refused,
            degraded=doc_ans.degraded,
        )
    if spec_ok:
        return spec_ans.model_copy(update={"route": "mixed"})
    if doc_ans is not None:
        return doc_ans.model_copy(update={"route": "mixed"})
    return Answer(text=REFUSE_TEXT, route="mixed", refused=True)


def handle(query: str) -> Answer:
    trace_id = trace.new_trace_id()

    cached = cache.get(query)
    if cached is not None:
        ans = cached.model_copy(update={"trace_id": trace_id})
        trace.log(trace_id, query, ans.route or "cache", ["cache"], ans)
        return ans

    route = intent.classify(query)
    invoked: list[str] = []

    if route == "out_of_scope":
        ans = Answer(text=OUT_OF_SCOPE_TEXT, route="out_of_scope", refused=True)
    elif route == "spec":
        invoked = ["spec"]
        ans = spec_answerer.answer(query) or Answer(text=REFUSE_TEXT, route="spec", refused=True)
    elif route == "mixed":
        invoked = ["spec", "doc"]
        ans = _merge(spec_answerer.answer(query), rag_generator.answer(query))
    else:  # doc
        invoked = ["doc"]
        ans = rag_generator.answer(query).model_copy(update={"route": "doc"})

    ans.trace_id = trace_id
    cache.put(query, ans.model_copy())
    trace.log(trace_id, query, ans.route or route, invoked, ans)
    return ans
