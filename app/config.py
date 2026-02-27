from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

def _get(name: str, default: str | None = None) -> str | None:
    v = os.getenv(name)
    if v is None or v.strip() == "":
        return default
    return v.strip()

def _get_int(name: str, default: int) -> int:
    v = _get(name)
    if v is None:
        return default
    try:
        return int(v)
    except ValueError:
        return default

def _get_list(name: str) -> list[str]:
    v = _get(name, "")
    if not v:
        return []
    return [x.strip() for x in v.split(",") if x.strip()]

@dataclass(frozen=True)
class Settings:
    database_url: str
    openai_api_key: str | None
    openai_model: str
    openai_embed_model: str
    embed_dim: int

    rss_feeds: list[str]
    topic_keywords: list[str]
    ingest_interval_minutes: int

    rag_lookback_hours: int
    rag_top_k: int
    rag_max_chars_context: int

_settings: Settings | None = None

def get_settings() -> Settings:
    global _settings
    if _settings is not None:
        return _settings

    database_url = _get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL missing in .env")

    _settings = Settings(
        database_url=database_url,
        openai_api_key=_get("OPENAI_API_KEY"),
        openai_model=_get("OPENAI_MODEL", "gpt-4o-mini") or "gpt-4o-mini",
        openai_embed_model=_get("OPENAI_EMBED_MODEL", "text-embedding-3-small") or "text-embedding-3-small",
        embed_dim=_get_int("EMBED_DIM", 1536),

        rss_feeds=_get_list("RSS_FEEDS"),
        topic_keywords=_get_list("TOPIC_KEYWORDS"),
        ingest_interval_minutes=_get_int("INGEST_INTERVAL_MINUTES", 15),

        rag_lookback_hours=_get_int("RAG_LOOKBACK_HOURS", 72),
        rag_top_k=_get_int("RAG_TOP_K", 24),
        rag_max_chars_context=_get_int("RAG_MAX_CHARS_CONTEXT", 28000),
    )
    return _settings