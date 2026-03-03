"""X (Twitter) ingestion connector — UNDER DEVELOPMENT.

This module is intentionally disabled. It provides the connector interface
scaffold so that a future implementation can be dropped in without restructuring
the application.

Do NOT enable this connector in production; it will raise NotImplementedError.
The connector is excluded from the connector registry in app.py unless
X_CONNECTOR_ENABLED=true is set in the environment.
"""
from __future__ import annotations

import logging
import os

from src.ingest.base import BaseConnector
from src.models import NormalizedItem

logger = logging.getLogger(__name__)

_ENABLED = os.environ.get("X_CONNECTOR_ENABLED", "false").lower() == "true"


class XConnector(BaseConnector):
    """
    Placeholder for X (Twitter) API ingestion.

    TODO: Implement using the X API v2 (Filtered Stream or Recent Search).
          Requires a paid X Developer account.
          Suggested approach:
            - Use tweepy or httpx with OAuth 2.0 Bearer Token
            - Filter by keywords from config/sources.yaml
            - Normalize tweet objects to NormalizedItem
            - Rate-limit aware: respect X API rate limits
            - Store X_BEARER_TOKEN in .env

    Until implemented, safe_fetch() returns [] and logs a warning.
    """

    @property
    def name(self) -> str:
        return "X (under development)"

    @property
    def source_type(self) -> str:
        return "x"

    def fetch(self) -> list[NormalizedItem]:
        raise NotImplementedError(
            "X connector is not yet implemented. "
            "See src/ingest/x_under_development.py for the TODO scaffold."
        )
