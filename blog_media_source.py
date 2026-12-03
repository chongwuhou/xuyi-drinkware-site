"""D1-owned Blog media alignment for the localized static build.

The old module rewrote HTML from checked-in cover correction maps. Published
D1 Blog rows now contain the approved cover and alt text, so this adapter only
copies those D1 values into translated HTML before it is written to dist.
"""

from __future__ import annotations

import html
import json
import re

from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE_CONFIG = json.loads((ROOT / "deployment/site.config.json").read_text(encoding="utf8"))
ORIGIN = SITE_CONFIG["site"]["origin"]


def _safe_media(value: object) -> str:
    path = str(value or "")
    if not path.startswith(("/assets/", "/media/")) or ".." in path or any(char in path for char in '<>\\"\''):
        return ""
    return path


def _replace_hero(markup: str, cover: str, alt: str) -> str:
    pattern = r'(<div class="blog-detail__cover"><img\b[^>]*\bsrc=")[^"]*("[^>]*\balt=")[^"]*(")'
    return re.sub(pattern, lambda match: match.group(1) + html.escape(cover, quote=True) + match.group(2) + html.escape(alt, quote=True) + match.group(3), markup, count=1)


def _replace_card(markup: str, slug: str, post: dict) -> str:
    cover = _safe_media(post.get("cover"))
    if not cover:
        return markup
    alt = str(post.get("coverAlt") or post.get("title") or slug)
    # Attribute order is not part of the CMS/HTML contract.  English cards
    # historically used href-before-class while localized cards used
    # class-before-href; both must resolve to the same D1-owned cover.
    pattern = r'(<article class="(?:news-card|blog-related__item)"[^>]*>[\s\S]*?<a\b(?=[^>]*\bhref="(?:/[a-z]{2})?/blog/' + re.escape(slug) + r'/")[^>]*>\s*<img\b[^>]*\bsrc=")[^"]*("[^>]*\balt=")[^"]*(")'
    return re.sub(pattern, lambda match: match.group(1) + html.escape(cover, quote=True) + match.group(2) + html.escape(alt, quote=True) + match.group(3), markup, count=1, flags=re.I)


def blog_cover_from_cms_source(markup: str, route: str, locale: str, post: dict | None = None, posts: dict | None = None) -> str:
    """Align only Blog images with the published D1 row values."""
    if not re.fullmatch(r"[a-z]{2,3}(?:-[a-z0-9]{2,8})*", str(locale or "")) or not route.startswith("/blog/"):
        return markup
    source = str(markup or "")
    if route == "/blog/":
        for slug, item in (posts or {}).items():
            if isinstance(item, dict):
                source = _replace_card(source, str(slug), item)
        return source
    if not isinstance(post, dict):
        return source
    cover = _safe_media(post.get("cover"))
    if cover:
        source = _replace_hero(source, cover, str(post.get("coverAlt") or post.get("title") or post.get("slug") or "Blog guide"))
    # Related cards are part of the localized owner body, but their media is
    # still the same published Blog row.  Reconcile every linked card here so
    # listing, article hero, related cards and social metadata cannot diverge.
    for linked_slug, item in (posts or {}).items():
        if isinstance(item, dict):
            source = _replace_card(source, str(linked_slug), item)
    return source


def article_social_image_from_cms_source(markup: str, route: str, post: dict | None = None) -> str:
    """Align Blog social metadata with the same D1-selected cover."""
    if not re.fullmatch(r"/blog/[a-z0-9-]+/", route) or not isinstance(post, dict):
        return markup
    cover = _safe_media(post.get("cover"))
    if not cover:
        return markup
    absolute = ORIGIN + cover
    output = re.sub(r'(<meta property="og:image" content=")[^"]*(")', lambda match: match.group(1) + html.escape(absolute, quote=True) + match.group(2), markup, count=1)
    output = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', lambda match: match.group(1) + html.escape(absolute, quote=True) + match.group(2), output, count=1)

    def update_schema(found: re.Match[str]) -> str:
        try:
            data = json.loads(found.group(1))
        except (TypeError, ValueError):
            return found.group(0)
        nodes = data.get("@graph", []) if isinstance(data, dict) else []
        nodes = list(nodes) + [data] if isinstance(nodes, list) and isinstance(data, dict) and data.get("@type") else nodes
        changed = False
        for node in nodes:
            if isinstance(node, dict) and node.get("@type") == "BlogPosting":
                node["image"] = [absolute]
                changed = True
        if not changed:
            return found.group(0)
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c") + "</script>"

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', update_schema, output, flags=re.S)

