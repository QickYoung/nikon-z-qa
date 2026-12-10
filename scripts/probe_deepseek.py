"""确认 DeepSeek 是否提供 embedding 接口，以及可用模型列表。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from openai import OpenAI  # noqa: E402

from app.config import get_settings  # noqa: E402


def main() -> None:
    s = get_settings()
    client = OpenAI(api_key=s.deepseek_api_key, base_url=s.deepseek_base_url)

    try:
        models = [m.id for m in client.models.list().data]
        print("可用模型:", models)
    except Exception as e:  # noqa: BLE001
        print("列模型失败:", str(e).splitlines()[0][:120])

    for model in ("deepseek-embedding", "deepseek-chat"):
        try:
            r = client.embeddings.create(model=model, input=["测试"])
            print(f"embedding[{model}]: OK dim={len(r.data[0].embedding)}")
        except Exception as e:  # noqa: BLE001
            print(f"embedding[{model}]: FAIL {str(e).splitlines()[0][:120]}")


if __name__ == "__main__":
    main()
