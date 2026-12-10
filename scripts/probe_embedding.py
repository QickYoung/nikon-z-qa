"""探测：逐个尝试 embedding 模型，找出账号真正能调用的那个。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from openai import OpenAI  # noqa: E402

from app.config import get_settings  # noqa: E402

CANDS = [
    "doubao-embedding-large-text-250515",
    "doubao-embedding-large-text-240915",
    "doubao-embedding-text-240715",
    "doubao-embedding-text-240515",
    "doubao-embedding-vision-251215",
    "doubao-embedding-vision-250615",
]


def main() -> None:
    s = get_settings()
    client = OpenAI(api_key=s.doubao_api_key, base_url=s.doubao_base_url)
    for m in CANDS:
        try:
            r = client.embeddings.create(model=m, input=["测试文本"])
            print(f"{m}: OK  dim={len(r.data[0].embedding)}")
        except Exception as e:  # noqa: BLE001
            msg = str(e).splitlines()[0][:90]
            print(f"{m}: FAIL  {msg}")


if __name__ == "__main__":
    main()
