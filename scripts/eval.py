"""评测：跑 golden.jsonl，输出 Recall@5 / 引用命中率 / 拒答准确率 / 参数准确率 / 延迟。

用法（项目根目录）：.venv\\Scripts\\python.exe scripts\\eval.py
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.orchestrator import pipeline  # noqa: E402
from app.retrieval import bm25  # noqa: E402
from app.spec import parser, repository  # noqa: E402


def _pct(vals: list[float], p: float) -> float:
    if not vals:
        return 0.0
    vals = sorted(vals)
    k = (len(vals) - 1) * p
    f = int(k)
    c = min(f + 1, len(vals) - 1)
    return vals[f] + (vals[c] - vals[f]) * (k - f)


def _ratio(a: int, b: int) -> str:
    return f"{a}/{b} ({a / b * 100:.1f}%)" if b else "n/a"


def main() -> None:
    path = ROOT / "data" / "eval" / "golden.jsonl"
    entries = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]

    latencies: list[float] = []
    recall_total = recall_hit = 0
    cite_total = cite_hit = 0
    refuse_total = refuse_hit = 0
    spec_total = spec_hit = 0
    rows: list[tuple] = []

    for e in entries:
        q = e["q"]
        t0 = time.perf_counter()
        ans = pipeline.handle(q)
        dt = time.perf_counter() - t0
        latencies.append(dt)

        expected_refused = e["type"] == "out_of_scope"
        refuse_total += 1
        if ans.refused == expected_refused:
            refuse_hit += 1

        if e["type"] == "spec":
            spec_total += 1
            value = repository.get_param(e["model"], e["key"])
            if value and value in ans.text and not ans.refused:
                spec_hit += 1

        if e["type"] in ("doc", "mixed"):
            hits = bm25.search(q, top_k=5, model=parser.detect_model(q))
            got = {h.doc_id for h in hits}
            recall_total += 1
            if any(d in got for d in e["expect_docs"]):
                recall_hit += 1
            cite_total += 1
            cit = {c.doc_id for c in ans.citations}
            if not ans.refused and (cit & set(e["expect_docs"])):
                cite_hit += 1

        rows.append((q, e["type"], ans.route, ans.refused, round(dt, 2)))

    p50, p95 = _pct(latencies, 0.50), _pct(latencies, 0.95)

    report = [
        "# 评测报告\n",
        f"- 样本数：{len(entries)}",
        f"- Recall@5（文档/混合检索命中正确文档）：{_ratio(recall_hit, recall_total)}",
        f"- 引用命中率（引用文档属于期望文档）：{_ratio(cite_hit, cite_total)}",
        f"- 拒答准确率（拒答与否判断正确）：{_ratio(refuse_hit, refuse_total)}",
        f"- 参数准确率（答案含正确参数值）：{_ratio(spec_hit, spec_total)}",
        f"- 延迟 P50：{p50:.2f}s，P95：{p95:.2f}s\n",
        "## 逐题\n",
        "| # | 问句 | 类型 | 实际route | 拒答 | 耗时s |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for i, (q, t, r, ref, dt) in enumerate(rows, 1):
        report.append(f"| {i} | {q} | {t} | {r} | {ref} | {dt} |")

    text = "\n".join(report)
    (ROOT / "eval_report.md").write_text(text, encoding="utf-8")
    print(text)
    print("\n已写入 eval_report.md")


if __name__ == "__main__":
    main()
