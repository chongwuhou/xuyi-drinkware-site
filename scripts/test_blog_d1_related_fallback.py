#!/usr/bin/env python3
"""D1-only regression test for stale Blog related slugs."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from blog_editorial import resolve_related_cards


guides = {
    "owner": {"slug": "owner"},
    "published-a": {"slug": "published-a", "title": "A", "description": "A"},
    "published-b": {"slug": "published-b", "title": "B", "description": "B"},
    "published-c": {"slug": "published-c", "title": "C", "description": "C"},
}

resolved = resolve_related_cards(
    {
        "slug": "owner",
        "related": ["removed-before-release", "published-a", "published-b"],
    },
    guides,
)
assert [row["slug"] for row in resolved] == ["published-a", "published-b", "published-c"]

two = resolve_related_cards(
    {"slug": "owner", "related": ["published-a", "published-b"]},
    guides,
)
assert [row["slug"] for row in two] == ["published-a", "published-b"]

print("XUYI_BLOG_D1_RELATED_FALLBACK_PASSED")

