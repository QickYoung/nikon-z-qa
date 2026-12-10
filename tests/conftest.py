"""pytest 引导：确保测试前数据库已 seed 过。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import db  # noqa: E402


def _ensure_seeded() -> None:
    conn = db.get_connection()
    db.init_schema(conn)
    n = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    conn.close()
    if n == 0:
        from scripts.seed import seed  # noqa: E402

        seed()


def _ensure_index() -> None:
    conn = db.get_connection()
    db.init_schema(conn)
    n = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    conn.close()
    if n == 0:
        from scripts.build_index import build  # noqa: E402

        build()


_ensure_seeded()
_ensure_index()
