"""链路追踪 + 审计落库。"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from app import db
from app.domain import Answer


def new_trace_id() -> str:
    return uuid.uuid4().hex


def log(trace_id: str, query: str, route: str, channels: list[str], answer: Answer) -> None:
    conn = db.get_connection()
    db.init_schema(conn)
    conn.execute(
        "INSERT OR REPLACE INTO audit (trace_id, ts, query, route, channels, refused, degraded) VALUES (?,?,?,?,?,?,?)",
        (
            trace_id,
            datetime.now(timezone.utc).isoformat(),
            query,
            route,
            json.dumps(channels, ensure_ascii=False),
            int(answer.refused),
            json.dumps(answer.degraded, ensure_ascii=False),
        ),
    )
    conn.commit()
    conn.close()
