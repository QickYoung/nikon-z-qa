"""数据契约（domain models）。

各层之间只通过这里的 Pydantic 模型传递数据，避免隐式字典耦合。
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class Document(BaseModel):
    """一篇原始文档（data/docs/*.md）。"""

    doc_id: str
    title: str
    model: str | None = None  # 关联机型，如 "Z8"
    topic: str | None = None  # 主题：兼容 / 视频 / 对焦 / 固件 / 选购
    source: str | None = None
    path: str | None = None


class Chunk(BaseModel):
    """文档切块单元，带可选向量。"""

    chunk_id: str
    doc_id: str
    text: str
    model: str | None = None
    topic: str | None = None
    embedding: list[float] | None = None


class Hit(BaseModel):
    """一次检索命中。"""

    chunk_id: str
    doc_id: str
    text: str
    score: float
    model: str | None = None
    topic: str | None = None


class Citation(BaseModel):
    """答案中的一条引用（编号 [n]）。"""

    index: int
    doc_id: str
    chunk_id: str


class Answer(BaseModel):
    """一次问答的最终结果。"""

    text: str
    citations: list[Citation] = Field(default_factory=list)
    route: str | None = None
    trace_id: str | None = None
    refused: bool = False
    degraded: list[str] = Field(default_factory=list)
