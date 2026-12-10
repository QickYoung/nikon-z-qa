"""连通性自检：调用一次豆包 embedding，打印维度并做余弦相似度合理性检查。

用法（填好 .env 后）：.venv\\Scripts\\python.exe scripts\\check_embedding.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.llm.client import LLMGateway  # noqa: E402


def cosine(a: list[float], b: list[float]) -> float:
    va, vb = np.array(a), np.array(b)
    return float(va @ vb / (np.linalg.norm(va) * np.linalg.norm(vb)))


def main() -> None:
    gw = LLMGateway()
    texts = [
        "尼康 Z8 的有效像素是多少",
        "Z8 有多少万像素",
        "Z 24-120mm 镜头最近对焦距离",
    ]
    vecs = gw.embed(texts)
    print(f"embedding OK  vectors={len(vecs)}  dim={len(vecs[0])}")
    # 语义相近的两句应更相似
    sim_close = cosine(vecs[0], vecs[1])
    sim_far = cosine(vecs[0], vecs[2])
    print(f"相似句 cos={sim_close:.4f}   不相关句 cos={sim_far:.4f}")
    print("判据：相似句应明显高于不相关句 ->", "通过" if sim_close > sim_far else "异常，请检查模型")


if __name__ == "__main__":
    main()
