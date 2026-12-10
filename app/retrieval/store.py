"""块存储：documents / chunks 表的读写（无向量）。"""

from __future__ import annotations

from app import db


def count_chunks() -> int:
    conn = db.get_connection()
    n = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    conn.close()
    return n


def all_chunks(model: str | None = None, topic: str | None = None) -> list[dict]:
    conn = db.get_connection()
    query = "SELECT * FROM chunks"
    conds, args = [], []
    if model:
        conds.append("model = ?")
        args.append(model)
    if topic:
        conds.append("topic = ?")
        args.append(topic)
    if conds:
        query += " WHERE " + " AND ".join(conds)
    query += " ORDER BY doc_id, ord"
    rows = conn.execute(query, args).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def rebuild(documents: list[dict], chunks: list[dict]) -> None:
    """全量重建：清空后写入（原型阶段简单可靠）。"""
    conn = db.get_connection()
    db.init_schema(conn)
    conn.execute("DELETE FROM chunks")
    conn.execute("DELETE FROM documents")
    for d in documents:
        conn.execute(
            "INSERT OR REPLACE INTO documents (doc_id, title, model, topic, source, path) VALUES (?,?,?,?,?,?)",
            (d["doc_id"], d.get("title"), d.get("model"), d.get("topic"), d.get("source"), d.get("path")),
        )
    for c in chunks:
        conn.execute(
            "INSERT INTO chunks (chunk_id, doc_id, model, topic, source, ord, text) VALUES (?,?,?,?,?,?,?)",
            (c["chunk_id"], c["doc_id"], c.get("model"), c.get("topic"), c.get("source"), c.get("ord", 0), c["text"]),
        )
    conn.commit()
    conn.close()
