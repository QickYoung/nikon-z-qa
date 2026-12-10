"""构建索引：读 data/docs/*.md -> 切块 -> 写入 SQLite chunks 表 -> 预热 BM25。

用法（项目根目录）：.venv\\Scripts\\python.exe scripts\\build_index.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import get_settings  # noqa: E402
from app.retrieval import bm25, chunker, loader, store  # noqa: E402


def build() -> int:
    settings = get_settings()
    docs = loader.load_docs(ROOT / settings.docs_dir)

    doc_rows, chunk_rows = [], []
    for d in docs:
        doc_rows.append({k: d.get(k) for k in ("doc_id", "title", "model", "topic", "source", "path")})
        for i, piece in enumerate(chunker.chunk_text(d["body"])):
            chunk_rows.append(
                {
                    "chunk_id": f"{d['doc_id']}#{i}",
                    "doc_id": d["doc_id"],
                    "model": d.get("model"),
                    "topic": d.get("topic"),
                    "source": d.get("source"),
                    "ord": i,
                    "text": piece,
                }
            )

    store.rebuild(doc_rows, chunk_rows)
    bm25.clear_cache()

    total = len(chunk_rows)
    print(f"文档 {len(docs)} 篇，块 {total} 个")
    print(f"  通用块(model=NULL): {len(store.all_chunks()) - sum(len(store.all_chunks(model=m)) for m in {c['model'] for c in chunk_rows if c['model']})}")
    for m in sorted({c["model"] for c in chunk_rows if c["model"]}):
        print(f"  model={m}: {len(store.all_chunks(model=m))} 块")
    return total


if __name__ == "__main__":
    build()
