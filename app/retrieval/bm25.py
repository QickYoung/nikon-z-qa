"""BM25 关键词检索（rank_bm25，内存索引，按需缓存）。

原型规模（数百块）下，全量在内存建索引 + 打分足够快，无需外部向量库。
"""

from __future__ import annotations

import json
import re

from rank_bm25 import BM25Okapi

from app.domain import Hit
from app.retrieval import filters, store, tokenizer
from app.spec import repository

_cache: dict = {}


def _index() -> tuple[BM25Okapi | None, list[dict]]:
    if "idx" not in _cache:
        chunks = store.all_chunks()
        corpus = [tokenizer.tokenize(c["text"]) for c in chunks]
        bm25 = BM25Okapi(corpus) if corpus else None
        _cache["idx"] = (bm25, chunks)
    return _cache["idx"]


_STOPWORDS = {
    "怎么", "怎么样", "怎样", "如何", "什么", "多少",
    "吗", "呢", "的", "了", "是", "请问", "一下", "介绍", "说",
}
_GENERIC_QUERY_TERMS = {
    "设置", "拍摄", "拍", "使用", "建议", "参数", "注意",
    "需要", "可以", "应该", "能够", "是否", "有没有", "哪里",
}
_TOKEN_EXPANSIONS = {
    "升级": ["更新"],
    "刷机": ["更新"],
}


def _strip_model_terms(query: str, model_id: str | None) -> str:
    """已按机型过滤时，机型词会污染 BM25 排序（如 "Z8 vs Z9" 文档因 Z8 词频高而胜出）。

    这里把该机型的别名/型号从问句里剔除，让"拍星空"这类真正意图词主导排序。
    """
    if not model_id:
        return query
    product = repository.get_product(model_id)
    if not product:
        return query
    terms = {product.get("name") or "", product["model_id"], *json.loads(product.get("aliases") or "[]")}
    q = query
    for t in sorted((str(x) for x in terms if x), key=len, reverse=True):
        q = re.sub(re.escape(t), " ", q, flags=re.IGNORECASE)
    return q


def clean_query(query: str, model_id: str | None = None) -> list[str]:
    """生成用于 BM25 打分的词元：去机型词 + 去停用词。"""
    tokens = [t for t in tokenizer.tokenize(_strip_model_terms(query, model_id)) if t not in _STOPWORDS]
    expanded = [
        replacement
        for token in tokens
        for replacement in _TOKEN_EXPANSIONS.get(token, [token])
    ]
    return expanded or tokenizer.tokenize(query)


def clear_cache() -> None:
    _cache.clear()


def search(
    query: str,
    top_k: int = 5,
    model: str | None = None,
    topic: str | None = None,
    include_general: bool = True,
) -> list[Hit]:
    bm25, chunks = _index()
    if bm25 is None:
        return []

    scores = bm25.get_scores(clean_query(query, model))
    scored = filters.apply(
        list(zip(chunks, scores)), model=model, topic=topic, include_general=include_general
    )
    scored.sort(key=lambda x: x[1], reverse=True)

    # 零分表示与问句没有任何词项重合，不能把任意文档当作候选。
    scored = [x for x in scored if x[1] > 0]
    if not scored:
        return []

    # 若问句含明确主题词（如“手机”“价格”），至少有一个主题词要出现在块中，
    # 防止仅凭“能/吗/怎么”等泛词返回无关资料。
    significant = {
        token
        for token in clean_query(query, model)
        if len(token) >= 2 and token not in _STOPWORDS and token not in _GENERIC_QUERY_TERMS
    }
    if significant:
        scored = [
            (chunk, score)
            for chunk, score in scored
            if any(term in chunk["text"].lower() for term in significant)
        ]
        if not scored:
            return []

    # 相对阈值：低于最高分 40% 的弱相关块丢弃（至少保留 1 个），减少上下文噪声
    if scored:
        cutoff = scored[0][1] * 0.4
        kept = [x for x in scored if x[1] >= cutoff]
        scored = kept or scored[:1]

    hits: list[Hit] = []
    for chunk, score in scored[:top_k]:
        hits.append(
            Hit(
                chunk_id=chunk["chunk_id"],
                doc_id=chunk["doc_id"],
                text=chunk["text"],
                score=float(score),
                model=chunk.get("model"),
                topic=chunk.get("topic"),
            )
        )
    return hits
