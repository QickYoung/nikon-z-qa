"""读取 data/specs/products.yaml，建表并导入 products / product_params。

用法（项目根目录）：.venv\\Scripts\\python.exe scripts\\seed.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db  # noqa: E402
from app.config import get_settings  # noqa: E402

# 这些字段进 products 表，其余全部作为参数键进 product_params
PRODUCT_COLS = {
    "model_id", "name", "category", "mount", "format",
    "aliases", "best_for", "source_url", "data_gaps",
}


def _to_text(value) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def seed() -> None:
    settings = get_settings()
    yaml_path = ROOT / settings.specs_path
    raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    products = raw.get("products", [])

    conn = db.get_connection()
    db.init_schema(conn)

    # 全量重建：先清空（子表先删，避免外键约束）
    conn.execute("DELETE FROM product_params")
    conn.execute("DELETE FROM products")

    for p in products:
        conn.execute(
            """INSERT INTO products
               (model_id, name, category, mount, format, aliases, best_for, source_url, data_gaps)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                p["model_id"], p["name"], p.get("category"), p.get("mount"),
                p.get("format"), _to_text(p.get("aliases", [])),
                p.get("best_for"), p.get("source_url"), _to_text(p.get("data_gaps", [])),
            ),
        )
        for key, value in p.items():
            if key in PRODUCT_COLS or value is None:
                continue
            conn.execute(
                "INSERT INTO product_params (model_id, key, value) VALUES (?,?,?)",
                (p["model_id"], key, _to_text(value)),
            )

    conn.commit()

    n_prod = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    n_para = conn.execute("SELECT COUNT(*) FROM product_params").fetchone()[0]
    print(f"导入完成：products={n_prod}, product_params={n_para}")

    row = conn.execute(
        "SELECT value FROM product_params WHERE model_id='z8' AND key='effective_pixels'"
    ).fetchone()
    print(f"自检 Z8 effective_pixels = {row['value'] if row else '未找到'}")
    conn.close()


if __name__ == "__main__":
    seed()
