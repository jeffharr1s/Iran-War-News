"""Configuration loader: environment variables (via python-dotenv) + YAML files."""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")
CONFIG_DIR = ROOT / "config"

logger = logging.getLogger(__name__)


def _env(key: str, default: Any = None, cast=str) -> Any:
    val = os.environ.get(key)
    if val is None:
        return default
    try:
        return cast(val)
    except (ValueError, TypeError):
        logger.warning("Cannot cast env var %s=%r to %s; using default", key, val, cast)
        return default


def _load_yaml(filename: str) -> dict:
    path = CONFIG_DIR / filename
    if not path.exists():
        logger.warning("Config file not found: %s", path)
        return {}
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


class AppConfig:
    # ── Paths ────────────────────────────────────────────────────────────────────
    root: Path = ROOT
    db_path: str = _env("DB_PATH", str(ROOT / "data" / "iran_news.db"))

    # ── Web server ───────────────────────────────────────────────────────────────
    host: str = _env("HOST", "127.0.0.1")
    port: int = _env("PORT", 8000, int)

    # ── Polling ──────────────────────────────────────────────────────────────────
    poll_interval: int = _env("POLL_INTERVAL_SECONDS", 300, int)

    # ── Logging ──────────────────────────────────────────────────────────────────
    log_level: str = _env("LOG_LEVEL", "INFO")

    # ── Reddit ───────────────────────────────────────────────────────────────────
    reddit_client_id: str | None = _env("REDDIT_CLIENT_ID")
    reddit_client_secret: str | None = _env("REDDIT_CLIENT_SECRET")
    reddit_user_agent: str = _env("REDDIT_USER_AGENT", "IranWarNews/1.0 (+local)")

    # ── YouTube ──────────────────────────────────────────────────────────────────
    youtube_api_key: str | None = _env("YOUTUBE_API_KEY")

    # ── Dedup / clustering ───────────────────────────────────────────────────────
    dedupe_similarity_threshold: float = _env("DEDUPE_SIMILARITY_THRESHOLD", 85.0, float)
    cluster_time_window_hours: int = _env("CLUSTER_TIME_WINDOW_HOURS", 6, int)
    cluster_keyword_overlap_min: int = _env("CLUSTER_KEYWORD_OVERLAP_MIN", 2, int)

    # ── Confidence thresholds ────────────────────────────────────────────────────
    confidence_developing: float = _env("CONFIDENCE_DEVELOPING", 0.40, float)
    confidence_confirmed: float = _env("CONFIDENCE_CONFIRMED", 0.70, float)

    # ── YAML loaders (called at runtime, not import time) ────────────────────────
    @staticmethod
    def feeds() -> list[dict]:
        return _load_yaml("feeds.yaml").get("feeds", [])

    @staticmethod
    def sources() -> dict:
        return _load_yaml("sources.yaml")

    @staticmethod
    def official_sources() -> list[dict]:
        return _load_yaml("official_sources.yaml").get("sources", [])

    @staticmethod
    def youtube_config() -> dict:
        return _load_yaml("youtube.yaml")

    @staticmethod
    def watchlists() -> dict:
        return _load_yaml("watchlists.yaml")


config = AppConfig()
