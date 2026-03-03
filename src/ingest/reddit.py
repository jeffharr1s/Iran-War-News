"""Reddit ingestion connector via PRAW (official Reddit API).

Requires REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in .env.
If credentials are absent, the connector logs a warning and returns [].
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Optional

from src.config import config
from src.ingest.base import BaseConnector
from src.models import NormalizedItem

logger = logging.getLogger(__name__)


def _reddit_client():
    """Lazy import and construction to avoid import errors when praw isn't installed."""
    try:
        import praw  # noqa: PLC0415
    except ImportError:
        logger.error("praw is not installed; run: pip install praw")
        return None

    if not config.reddit_client_id or not config.reddit_client_secret:
        logger.warning("Reddit credentials not set (REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET)")
        return None

    return praw.Reddit(
        client_id=config.reddit_client_id,
        client_secret=config.reddit_client_secret,
        user_agent=config.reddit_user_agent,
    )


class RedditConnector(BaseConnector):
    """Search multiple subreddits for keyword-matching posts."""

    @property
    def name(self) -> str:
        return "Reddit"

    @property
    def source_type(self) -> str:
        return "reddit"

    def fetch(self) -> list[NormalizedItem]:
        reddit = _reddit_client()
        if reddit is None:
            return []

        cfg = config.sources().get("reddit", {})
        if not cfg.get("enabled", True):
            logger.info("Reddit connector disabled in sources.yaml")
            return []

        subreddits: list[str] = cfg.get("subreddits", [])
        keywords: list[str] = cfg.get("keywords", [])
        limit: int = cfg.get("posts_per_subreddit", 25)
        sort: str = cfg.get("sort", "new")
        time_filter: str = cfg.get("time_filter", "day")

        if not subreddits or not keywords:
            logger.warning("Reddit: no subreddits or keywords configured")
            return []

        query = " OR ".join(f'"{kw}"' for kw in keywords[:8])
        items: list[NormalizedItem] = []
        seen_ids: set[str] = set()

        for sub_name in subreddits:
            try:
                sub = reddit.subreddit(sub_name)
                for post in sub.search(query, sort=sort, time_filter=time_filter, limit=limit):
                    if post.id in seen_ids:
                        continue
                    seen_ids.add(post.id)

                    published_at = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)
                    raw_data = {
                        "id": post.id,
                        "subreddit": sub_name,
                        "score": post.score,
                        "upvote_ratio": post.upvote_ratio,
                        "num_comments": post.num_comments,
                        "is_self": post.is_self,
                        "selftext": post.selftext[:2000] if post.selftext else "",
                    }
                    text = post.selftext.strip() if post.selftext else ""

                    items.append(
                        NormalizedItem(
                            source_type=self.source_type,
                            source_name=f"r/{sub_name}",
                            source_ref=sub_name,
                            url=f"https://www.reddit.com{post.permalink}",
                            title=post.title,
                            text=text or None,
                            author=str(post.author) if post.author else None,
                            published_at=published_at,
                            raw_json=json.dumps(raw_data),
                            tags=["reddit", sub_name],
                            media_type="text",
                        )
                    )
            except Exception as exc:
                logger.warning("Reddit fetch error for r/%s: %s", sub_name, exc)

        return items
