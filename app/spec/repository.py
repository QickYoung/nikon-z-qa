"""参数层数据访问：机型解析 + 参数键取值。

M1 只做精确查询（model, key）-> value；M2 再加自然语言解析。
"""

from __future__ import annotations

import json

from app import db


def list_models() -> list[dict]:
    conn = db.get_connection()
    rows = conn.execute("SELECT * FROM products").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product(model_id: str) -> dict | None:
    conn = db.get_connection()
    row = conn.execute("SELECT * FROM products WHERE model_id=?", (model_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def resolve_model(token: str) -> str | None:
    """把用户输入的机型（别名 / 大小写 / 空格）归一为 model_id。"""
    if not token:
        return None
    t = token.strip().lower().replace(" ", "")
    for p in list_models():
        if p["model_id"].lower().replace(" ", "") == t:
            return p["model_id"]
        if p["name"].lower().replace(" ", "") == t:
            return p["model_id"]
        for alias in json.loads(p["aliases"] or "[]"):
            if str(alias).lower().replace(" ", "") == t:
                return p["model_id"]
    return None


def get_param(model_id: str, key: str) -> str | None:
    conn = db.get_connection()
    row = conn.execute(
        "SELECT value FROM product_params WHERE model_id=? AND key=?", (model_id, key)
    ).fetchone()
    conn.close()
    return row["value"] if row else None


def all_params(model_id: str) -> dict[str, str]:
    conn = db.get_connection()
    rows = conn.execute(
        "SELECT key, value FROM product_params WHERE model_id=?", (model_id,)
    ).fetchall()
    conn.close()
    return {r["key"]: r["value"] for r in rows}
