"""Blog cover and related-guide resolution from the D1 Blog view model."""

from __future__ import annotations

import re

from blog_view_model import BLOG_POSTS as GUIDES
from site_template_render import e, photo


def cover_path(slug):
    cover = str(GUIDES[slug].get("cover") or "")
    return cover if cover.startswith("/") else "/media/ppt/" + cover


def related_cover_path(item):
    """Resolve a related-card image from the current D1 row first."""
    cover = str(item.get("cover") or "")
    if cover:
        return cover if cover.startswith("/") else "/media/ppt/" + cover
    return cover_path(str(item["slug"]))


def resolve_related_cards(post, guides=None):
    """Resolve only published related rows, preserving the owner order."""
    owners = GUIDES if guides is None else guides
    requested_cards = post.get("related_cards")
    requested = []
    if isinstance(requested_cards, list) and requested_cards:
        for item in requested_cards:
            if not isinstance(item, dict):
                continue
            item_slug = str(item.get("slug") or "")
            if item_slug and item_slug not in {x["slug"] for x in requested}:
                requested.append(item)
    else:
        for value in post.get("related", []) or []:
            item_slug = str(value or "")
            if item_slug and item_slug not in {x["slug"] for x in requested}:
                requested.append({"slug": item_slug})

    target_count = len(requested)
    if target_count == 0:
        return []
    resolved = []
    seen = set()
    for item in requested:
        item_slug = str(item.get("slug") or "")
        current = owners.get(item_slug)
        if current is None or item_slug == str(post.get("slug") or "") or item_slug in seen:
            continue
        resolved.append(current)
        seen.add(item_slug)
    if len(resolved) < target_count:
        for current in owners.values():
            item_slug = str(current.get("slug") or "")
            if item_slug == str(post.get("slug") or "") or item_slug in seen:
                continue
            resolved.append(current)
            seen.add(item_slug)
            if len(resolved) == target_count:
                break
    if len(resolved) != target_count:
        raise ValueError("D1 Blog related cards cannot be resolved: " + str(post.get("slug")))
    return resolved


def ensure_related_guides(route, body):
    """Fill only a missing English related-card module from current D1 rows."""
    match = re.fullmatch(r"/blog/([a-z0-9-]+)/", route)
    if not match:
        return body
    slug = match.group(1)
    post = GUIDES.get(slug)
    if not post:
        return body
    existing = body.count('class="blog-related__item"')
    if existing == 3:
        return body
    if existing:
        raise ValueError("Incomplete owner Blog related-card module: " + slug)
    related = resolve_related_cards(post)
    pos = body.rfind("</article>")
    if pos < 0:
        return body
    html = (
        '<section class="section section--soft blog-related"><div class="shell"><div class="section__head"><div><span class="eyebrow">CONTINUE READING</span><h2 class="section__title">Related Buying Guides</h2></div></div>'
        '<div class="blog-related__grid">'
    )
    for item in related:
        html += '<article class="blog-related__item"><a href="/blog/' + e(item["slug"]) + '/">'
        html += photo(related_cover_path(item), item["title"], aspect_ratio="3/2")
        html += '<strong>' + e(item["title"]) + '</strong></a><p>' + e(item["description"]) + '</p></article>'
    html += '</div><p class="blog-related__all"><a href="/blog/">View all XUYI buyer guides →</a></p></div></section>'
    return body[:pos] + html + body[pos:]

