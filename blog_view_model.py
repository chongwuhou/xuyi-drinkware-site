"""Single build-time Blog view model.

Cloudflare D1 owns the published Blog catalogue and article fields.  The
checked-in editorial file is only a compatibility source for rows that have
not yet completed their D1/R2 migration.  Keeping that merge here prevents
the English build, localized build and editorial helpers from each inventing
their own fallback rules.
"""

from __future__ import annotations

import re

from blog_catalog_source import load_guides
from site_context import BUILD_STATE, ROOT


SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _valid_slug(value: object) -> bool:
    return bool(SLUG_RE.fullmatch(str(value or "")))


def _published_rows() -> list[dict]:
    rows = BUILD_STATE.get("blogPosts")
    if not isinstance(rows, list):
        return []
    result = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or row.get("status") != "published":
            continue
        slug = str(row.get("slug") or "")
        if not _valid_slug(slug) or slug in seen:
            continue
        seen.add(slug)
        result.append(row)
    return result


def _merge_source_rows() -> dict[str, dict]:
    """Return D1 published rows, using the checked-in source only at bootstrap.

    The old implementation loaded ``blog-guides.json`` first and then overlaid
    D1 rows. That made the repository list look like a hidden second catalogue
    and forced the static renderer to discard published D1-only articles. A
    non-empty reviewed snapshot is now the complete model; the checked-in file
    is read only when D1 has no published rows at all.
    """
    d1 = _published_rows()
    if d1:
        return {str(row["slug"]): dict(row) for row in d1}
    return {str(row["slug"]): dict(row) for row in load_guides(ROOT)}


BLOG_POSTS = _merge_source_rows()
GUIDES = BLOG_POSTS


def published_blog_rows() -> list[dict]:
    """Return the complete public Blog row set in D1 order.

    An empty snapshot is treated as the bootstrap case only.  Once D1 has
    published rows, source-only slugs are never reintroduced into the public
    catalogue by a static rebuild.
    """
    rows = _published_rows()
    if rows:
        return rows
    return [
        {
            "slug": slug,
            "title": post["title"],
            "description": post["description"],
            "cover": post.get("cover", ""),
            "group": post.get("group", "Buyer Resources"),
            "status": "published",
        }
        for slug, post in reversed(list(BLOG_POSTS.items()))
    ]


def published_blog_index_rows() -> list[dict]:
    """Normalize D1/source rows for English and localized index cards."""
    result = []
    for row in published_blog_rows():
        slug = str(row.get("slug") or "")
        source = BLOG_POSTS.get(slug, {})
        title = str(row.get("title") or source.get("title") or "").strip()
        description = str(row.get("description") or source.get("description") or "").strip()
        cover = str(row.get("cover") or source.get("cover") or "").strip()
        if not title or not description or not cover:
            continue
        if not cover.startswith("/"):
            cover = "/media/ppt/" + cover
        result.append({
            "slug": slug,
            "title": title,
            "description": description,
            "cover": cover,
            "group": str(row.get("group") or source.get("group") or "BUYER RESOURCES"),
        })
    return result


# `ARTICLES` remains a compatibility-shaped tuple interface for build.py, but
# its rows now come from the same D1-first model as the public index. This
# prevents CMS-only articles from taking a separate static rendering path.
_editorial_rows = published_blog_rows()
ARTICLES = [
    (row["slug"], row["title"], row["description"])
    for row in _editorial_rows
    if str(row.get("slug") or "") in BLOG_POSTS
]

