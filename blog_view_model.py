"""Single build-time Blog view model.

The reviewed D1 snapshot is the only build input for published Blog rows.
Historical JSON files are migration/audit inputs and are deliberately not
read by the renderer.  This keeps static output, the optional dynamic route
and the admin editor on the same data contract.
"""

from __future__ import annotations

import re

from build_context import BUILD_STATE
from blog_d1_contract import BLOG_D1_CONTENT_FIELDS, has_blog_d1_row_shape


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
        if not has_blog_d1_row_shape(row) or row.get("status") != "published":
            continue
        slug = str(row.get("slug") or "")
        if not _valid_slug(slug) or slug in seen:
            continue
        # Content fields are validated by the shared contract; missing fields
        # remain renderable for legacy reviewed rows but are not invented.
        if not all(field in row for field in BLOG_D1_CONTENT_FIELDS if field in row):
            continue
        seen.add(slug)
        result.append(row)
    return result


BLOG_POSTS = {str(row["slug"]): dict(row) for row in _published_rows()}
GUIDES = BLOG_POSTS


def published_blog_rows() -> list[dict]:
    """Return every valid published Blog row in D1 snapshot order."""
    return _published_rows()


def published_blog_index_rows() -> list[dict]:
    """Normalize D1/source rows for English and localized index cards."""
    result = []
    for row in published_blog_rows():
        slug = str(row.get("slug") or "")
        title = str(row.get("title") or "").strip()
        description = str(row.get("description") or "").strip()
        cover = str(row.get("cover") or "").strip()
        if not title or not description or not cover:
            continue
        if not cover.startswith("/"):
            cover = "/media/ppt/" + cover
        result.append({
            "slug": slug,
            "title": title,
            "description": description,
            "cover": cover,
            "group": str(row.get("group") or "BUYER RESOURCES"),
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


