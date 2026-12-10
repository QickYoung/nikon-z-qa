"""集中式配置：全部参数从环境变量 / .env 读取，代码里不硬编码密钥。"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- 运行 ---
    app_name: str = "nikon-z-qa"
    host: str = "127.0.0.1"
    port: int = 8000

    # --- LLM 生成：DeepSeek 为主 ---
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-flash"

    # --- Embedding：豆包 / 火山方舟 ---
    doubao_api_key: str = ""
    doubao_base_url: str = "https://ark.cn-beijing.volces.com/api/v3"
    doubao_embedding_model: str = ""

    # --- 生成兜底：豆包 ---
    doubao_chat_model: str = ""

    # --- 数据路径 ---
    db_path: str = "data/db/app.db"
    docs_dir: str = "data/docs"
    specs_path: str = "data/specs/products.yaml"

    # --- 检索参数 ---
    top_k: int = 5
    vector_weight: float = 0.65
    bm25_weight: float = 0.35
    min_score: float = 0.2

    # --- 语义缓存 ---
    cache_similarity_threshold: float = 0.92


@lru_cache
def get_settings() -> Settings:
    """全局单例配置。"""
    return Settings()
