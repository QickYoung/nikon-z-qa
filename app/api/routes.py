"""接入层路由：/chat、/admin/ingest、/health。

M0 阶段：/health 完整可用；/chat 与 /admin/ingest 为占位桩，后续里程碑填充。
"""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.orchestrator import pipeline
from app.spec import repository as spec_repo

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

router = APIRouter()


@router.get("/", include_in_schema=False)
def index() -> FileResponse:
    """聊天 UI 首页。"""
    return FileResponse(
        STATIC_DIR / "index.html",
        headers={"Cache-Control": "no-store, max-age=0"},
    )


class ChatRequest(BaseModel):
    query: str
    session_id: str | None = None


@router.get("/health")
def health() -> dict:
    """探活：本地原型返回 ok；生产可扩展为探测上游 API 可达性。"""
    return {"status": "ok"}


@router.get("/catalog")
def catalog() -> dict:
    """当前支持的产品范围，供欢迎语和前端能力说明动态读取。"""
    products = spec_repo.list_models()
    return {
        "bodies": [
            {"model_id": p["model_id"], "name": p["name"]}
            for p in products
            if p.get("category") == "body"
        ],
        "lenses": [
            {"model_id": p["model_id"], "name": p["name"]}
            for p in products
            if p.get("category") == "lens"
        ],
    }


@router.get("/spec")
def spec(
    model: str = Query(..., description="机型，如 Z8 / Z 8 / z8"),
    key: str = Query(..., description="参数键，如 effective_pixels"),
) -> dict:
    """参数精确查询（M1 验收用；M2 会加自然语言解析再调用它）。"""
    model_id = spec_repo.resolve_model(model)
    if model_id is None:
        raise HTTPException(status_code=404, detail=f"未收录机型：{model}")
    value = spec_repo.get_param(model_id, key)
    if value is None:
        raise HTTPException(status_code=404, detail=f"机型 {model_id} 未载明字段 {key}")
    return {"model": model_id, "key": key, "value": value}


@router.post("/chat")
def chat(req: ChatRequest) -> dict:
    """问答入口：交给编排层做四分类路由与通道编排。"""
    ans = pipeline.handle(req.query)
    return ans.model_dump()


@router.post("/admin/ingest")
def ingest() -> dict:
    """重建索引。"""
    from scripts.build_index import build

    total = build()
    return {"rebuilt": True, "chunks": total}
