"""文档加载：解析 data/docs/*.md 的 YAML front matter 与正文。"""

from __future__ import annotations

from pathlib import Path

import yaml


def parse_front_matter(text: str) -> tuple[dict, str]:
    """文档以 `---` 包裹的 YAML 头开始；没有则整篇为正文。"""
    if text.lstrip().startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            meta = yaml.safe_load(parts[1]) or {}
            return meta, parts[2].strip()
    return {}, text.strip()


def load_docs(docs_dir: Path) -> list[dict]:
    docs: list[dict] = []
    for p in sorted(Path(docs_dir).glob("*.md")):
        meta, body = parse_front_matter(p.read_text(encoding="utf-8"))
        docs.append(
            {
                "doc_id": meta.get("doc_id") or p.stem,
                "title": meta.get("title") or p.stem,
                "model": meta.get("model"),
                "topic": meta.get("topic"),
                "source": meta.get("source"),
                "path": str(p),
                "body": body,
            }
        )
    return docs
