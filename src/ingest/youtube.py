"""YouTube Data API v3 connector.

Fetches latest videos from configured channel IDs.
Skipped entirely if YOUTUBE_API_KEY is not set.

API reference: https://developers.google.com/youtube/v3/docs/search/list
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any

import requests

from src.config import config
from src.ingest.base import BaseConnector
from src.models import NormalizedItem

logger = logging.getLogger(__name__)

_YT_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
_TIMEOUT = 20


class YouTubeConnector(BaseConnector):

    @property
    def name(self) -> str:
        return "YouTube"

    @property
    def source_type(self) -> str:
        return "youtube"

    def fetch(self) -> list[NormalizedItem]:
        if not config.youtube_api_key:
            logger.info("YOUTUBE_API_KEY not set — skipping YouTube ingestion")
            return []

        yt_cfg = config.youtube_config()
        if not yt_cfg.get("enabled", True):
            logger.info("YouTube connector disabled in youtube.yaml")
            return []

        channel_ids: list[dict] = yt_cfg.get("channel_ids", [])
        max_results: int = yt_cfg.get("max_results_per_channel", 10)
        items: list[NormalizedItem] = []

        for ch in channel_ids:
            if isinstance(ch, dict):
                ch_id: str = ch.get("id", "")
                ch_name: str = ch.get("name", ch_id)
                ch_enabled: bool = ch.get("enabled", True)
                ch_tags: list[str] = ch.get("tags", [])
            else:
                ch_id = str(ch)
                ch_name = ch_id
                ch_enabled = True
                ch_tags = []

            if not ch_enabled or not ch_id or ch_id.startswith("UC0H-9w"):
                # skip placeholder IDs
                continue

            try:
                params: dict[str, Any] = {
                    "part": "snippet",
                    "channelId": ch_id,
                    "type": "video",
                    "order": "date",
                    "maxResults": max_results,
                    "key": config.youtube_api_key,
                }
                resp = requests.get(_YT_SEARCH_URL, params=params, timeout=_TIMEOUT)
                resp.raise_for_status()
                data = resp.json()
            except Exception as exc:
                logger.warning("YouTube fetch error for channel %s: %s", ch_name, exc)
                continue

            for video in data.get("items", []):
                snippet = video.get("snippet", {})
                video_id = video.get("id", {}).get("videoId", "")
                title = snippet.get("title", "").strip()
                if not title or not video_id:
                    continue

                published_raw = snippet.get("publishedAt", "")
                published_at: datetime | None = None
                if published_raw:
                    try:
                        published_at = datetime.fromisoformat(
                            published_raw.replace("Z", "+00:00")
                        )
                    except ValueError:
                        pass

                url = f"https://www.youtube.com/watch?v={video_id}"
                text = snippet.get("description", "")

                items.append(
                    NormalizedItem(
                        source_type=self.source_type,
                        source_name=ch_name,
                        source_ref=ch_id,
                        url=url,
                        title=title,
                        text=text or None,
                        author=snippet.get("channelTitle"),
                        published_at=published_at,
                        raw_json=json.dumps(video),
                        tags=["youtube"] + ch_tags,
                        media_type="video",
                        media_url=url,
                    )
                )

        return items
