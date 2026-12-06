"""Explicit inputs shared by the localized route renderer stages."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class LocaleRouteInputs:
    data: dict[str, Any]
    languages: list[dict[str, Any]]
    ready: list[dict[str, Any]]
    live: dict[str, dict[str, Any]]
    translated: dict[tuple[str, str], dict[str, Any]]
    blog_order: list[str]
    blog_sources: dict[str, dict[str, Any]]
    source_generated_routes: set[str]
    routes_by_locale: dict[str, set[str]]


