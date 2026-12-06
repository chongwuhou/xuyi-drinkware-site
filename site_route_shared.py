"""Small shared primitives for English route-family handlers."""

from __future__ import annotations

import re

BODY_UNSAFE = re.compile(
    r"<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b"
    r"|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:",
    re.I,
)


def split_main(content: str):
    marker = '<main id="main-content">'
    if marker not in content or "</main>" not in content:
        return None
    start, tail = content.split(marker, 1)
    main, end = tail.split("</main>", 1)
    return start, marker, main, end


def apply_body_override(main: str, route: str, body_overrides: dict[str, str]) -> str:
    value = body_overrides.get(route)
    if isinstance(value, str) and len(value) >= 100 and not BODY_UNSAFE.search(value):
        return value
    return main


def dedupe_catalog_cards(body: str) -> str:
    """Keep one card per href before locale/catalog enrichers append cards."""
    seen = set()
    pattern = re.compile(r'<a\b[^>]*\bdata-product-card\b[^>]*>[\s\S]*?</a>', re.I | re.S)

    def replace(match):
        card = match.group(0)
        opening = card.split(">", 1)[0]
        href = re.search(r'\bhref=["\']([^"\']+)["\']', opening, re.I)
        if not href:
            return card
        url = href.group(1)
        if url in seen:
            return ""
        seen.add(url)
        return card

    return pattern.sub(replace, body)


def append_global_editorial(main: str, route: str, catalog=None) -> str:
    """Apply source-checked supplements shared by all route families."""
    from editorial_support import for_route

    if route != "/about/" or 'id="xuyi-about-company"' not in main:
        main += for_route(route, main, catalog)
    if route.startswith(("/applications/", "/features/")):
        from scripts.curated_application_feature_answers import render_buyer_evidence

        main += render_buyer_evidence(route, "en", main)
    return main



