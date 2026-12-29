"""Blog-only source transforms for localized routes.

The route orchestrator must not know how Blog cards, related links, dates or
media geometry are repaired. These transforms are presentation-only: D1
records remain the source and no file or database is written here.
"""

from __future__ import annotations

from locale_content_stages import (
    dedupe_blog_evidence_heading,
    dedupe_localized_blog_sections,
    localize_blog_byline,
    localize_blog_timeline,
    repair_blog_related_routes,
)
from locale_media_stages import ensure_blog_image_geometry


def prepare_blog_route_body(
    body: str,
    *,
    original: str,
    route: str,
    locale: str,
    blog_order: list[str],
    blog_sources: dict,
    translated: dict,
) -> str:
    """Apply the complete Blog body contract for one localized route."""

    if not route.startswith("/blog/"):
        return body
    body = localize_blog_timeline(body, original, locale, route)
    body = localize_blog_byline(body, locale, route)
    body = dedupe_blog_evidence_heading(body, route)
    body = dedupe_localized_blog_sections(body, route)
    if route != "/blog/":
        body = ensure_blog_image_geometry(body)
        body = repair_blog_related_routes(
            body, locale, route, blog_order, blog_sources, translated
        )
    return body

