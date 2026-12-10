"""SQLite 连接与建表（本地原型：单文件数据库，直连即可）。"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from app.config import get_settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    model_id   TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT,          -- body / lens
    mount      TEXT,
    format     TEXT,
    aliases    TEXT,          -- JSON 数组
    best_for   TEXT,
    source_url TEXT,
    data_gaps  TEXT           -- JSON 数组：官网未载明的字段
);

CREATE TABLE IF NOT EXISTS product_params (
    model_id TEXT NOT NULL,
    key      TEXT NOT NULL,
    value    TEXT NOT NULL,
    PRIMARY KEY (model_id, key),
    FOREIGN KEY (model_id) REFERENCES products(model_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS documents (
    doc_id TEXT PRIMARY KEY,
    title  TEXT,
    model  TEXT,           -- 关联机型 model_id；通用文档为 NULL
    topic  TEXT,           -- compatibility / video / af_ibis / firmware / buying
    source TEXT,
    path   TEXT
);

CREATE TABLE IF NOT EXISTS chunks (
    chunk_id TEXT PRIMARY KEY,
    doc_id   TEXT NOT NULL,
    model    TEXT,
    topic    TEXT,
    source   TEXT,
    ord      INTEGER,      -- 文档内顺序
    text     TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_chunks_model ON chunks(model);
CREATE INDEX IF NOT EXISTS idx_chunks_topic ON chunks(topic);

CREATE TABLE IF NOT EXISTS audit (
    trace_id TEXT PRIMARY KEY,
    ts       TEXT,
    query    TEXT,
    route    TEXT,
    channels TEXT,          -- JSON 数组：本次调用了哪些通道
    refused  INTEGER,
    degraded TEXT           -- JSON 数组
);
"""


def get_connection() -> sqlite3.Connection:
    settings = get_settings()
    db_path = Path(settings.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()
