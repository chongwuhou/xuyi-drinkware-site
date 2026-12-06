"""Single build-time Blog view model.

The reviewed D1 snapshot is the only build input for published Blog rows.
Historical JSON files are migration/audit inputs and are deliberately not
read by the renderer. This keeps static output, the optional dynamic route
and the admin editor on the same data contract.

The public compatibility names below are lazy projections: importing a
renderer does not load a snapshot. The first access resolves the current
BuildContext and reuses that context's immutable state for the process.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping, Sequence
from typing import Any

from blog_d1_contract import BLOG_D1_STATUS, has_blog_d1_snapshot_shape
from build_context import BuildContext, get_build_context


SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _valid_slug(value: object) -> bool:
    return bool(SLUG_RE.fullmatch(str(value or "")))


def _published_rows(context: BuildContext | None = None) -> list[dict]:
    """Read published rows from one explicit build context."""

    state = (context or get_build_context()).state
    rows = state.get("blogPosts")
    if not isinstance(rows, list):
        return []
    result = []
    seen = set()
    for row in rows:
        if not has_blog_d1_snapshot_shape(row) or row.get("status") != BLOG_D1_STATUS:
            continue
        slug = str(row.get("slug") or "")
        if not _valid_slug(slug) or slug in seen:
            continue
        seen.add(slug)
        result.append(row)
    return result


def published_blog_rows(context: BuildContext | None = None) -> list[dict]:
    """Return every valid published Blog row in D1 snapshot order."""

    return _published_rows(context)


def published_blog_index_rows(context: BuildContext | None = None) -> list[dict]:
    """Normalize D1/source rows for English and localized index cards."""

    result = []
    for row in published_blog_rows(context):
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


class _LazyPublishedBlogMapping(Mapping[str, dict[str, Any]]):
    """Compatibility mapping that resolves only when a caller uses it."""

    def __init__(self) -> None:
        self._context: BuildContext | None = None
        self._data: dict[str, dict[str, Any]] | None = None

    def _mapping(self) -> dict[str, dict[str, Any]]:
        context = get_build_context()
        if self._data is None or self._context is not context:
            self._context = context
            self._data = {
                str(row["slug"]): dict(row)
                for row in published_blog_rows(context)
            }
        return self._data

    def __getitem__(self, key: str) -> dict[str, Any]:
        return self._mapping()[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._mapping())

    def __len__(self) -> int:
        return len(self._mapping())


class _LazyArticles(Sequence[tuple[str, str, str]]):
    """Compatibility tuple sequence backed by the same D1 view model."""

    def __init__(self, posts: _LazyPublishedBlogMapping) -> None:
        self._posts = posts

    def _rows(self) -> list[tuple[str, str, str]]:
        return [
            (row["slug"], row["title"], row["description"])
            for row in self._posts.values()
        ]

    def __getitem__(self, index):
        return self._rows()[index]

    def __len__(self) -> int:
        return len(self._rows())

    def __iter__(self) -> Iterator[tuple[str, str, str]]:
        return iter(self._rows())


# Stable names for older callers; neither reads D1 during module import.
BLOG_POSTS = _LazyPublishedBlogMapping()
GUIDES = BLOG_POSTS
ARTICLES = _LazyArticles(BLOG_POSTS)
