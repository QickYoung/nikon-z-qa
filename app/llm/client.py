"""LLM 网关：embedding 走豆包，生成走 DeepSeek（失败可降级豆包）。

两家都是 OpenAI 兼容接口，所以统一用 openai SDK，只换 base_url / api_key / model。
"""

from __future__ import annotations

from collections.abc import Iterable

from openai import OpenAI

from app.config import get_settings

# 单次 embedding 请求的批大小（Ark 有数量/长度限制，保守一点）
EMBED_BATCH = 16


class LLMGateway:
    def __init__(self) -> None:
        s = get_settings()
        self._s = s
        self._embed_client: OpenAI | None = None
        self._chat_client: OpenAI | None = None
        self._fallback_client: OpenAI | None = None

        if s.doubao_api_key:
            self._embed_client = OpenAI(api_key=s.doubao_api_key, base_url=s.doubao_base_url)
            self._fallback_client = self._embed_client
        if s.deepseek_api_key:
            self._chat_client = OpenAI(api_key=s.deepseek_api_key, base_url=s.deepseek_base_url)

    # ---------------- Embedding ----------------
    def embed(self, texts: list[str]) -> list[list[float]]:
        if self._embed_client is None:
            raise RuntimeError("未配置 DOUBAO_API_KEY，无法调用 embedding")
        if not self._s.doubao_embedding_model:
            raise RuntimeError("未配置 DOUBAO_EMBEDDING_MODEL（模型 ID 或 endpoint ID）")

        vectors: list[list[float]] = []
        for i in range(0, len(texts), EMBED_BATCH):
            batch = texts[i : i + EMBED_BATCH]
            resp = self._embed_client.embeddings.create(
                model=self._s.doubao_embedding_model,
                input=batch,
            )
            data = sorted(resp.data, key=lambda d: d.index)
            vectors.extend([d.embedding for d in data])
        return vectors

    def embed_one(self, text: str) -> list[float]:
        return self.embed([text])[0]

    # ---------------- Chat（M5 用；此处先给非流式） ----------------
    def chat(self, messages: list[dict], *, temperature: float = 0.2) -> str:
        if self._chat_client is None:
            raise RuntimeError("未配置 DEEPSEEK_API_KEY，无法调用生成")
        resp = self._chat_client.chat.completions.create(
            model=self._s.deepseek_model,
            messages=messages,
            temperature=temperature,
        )
        return resp.choices[0].message.content or ""

    # ---------------- 流式（M5 用） ----------------
    def chat_stream(self, messages: list[dict], *, temperature: float = 0.2) -> Iterable[str]:
        if self._chat_client is None:
            raise RuntimeError("未配置 DEEPSEEK_API_KEY，无法调用生成")
        stream = self._chat_client.chat.completions.create(
            model=self._s.deepseek_model,
            messages=messages,
            temperature=temperature,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
