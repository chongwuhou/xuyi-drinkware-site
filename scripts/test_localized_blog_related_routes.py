#!/usr/bin/env python3
"""Reject localized Blog related links to retired or absent D1 slugs."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from locale_content_stages import repair_blog_related_routes


body = (
    '<section class="blog-related">'
    '<article class="blog-related__item"><a href="/pt/blog/retired-guide/">Old</a><p>Old</p></article>'
    '<article class="blog-related__item"><a href="/pt/blog/live-a/">A</a><p>A</p></article>'
    '<article class="blog-related__item"><a href="/pt/blog/live-b/">B</a><p>B</p></article>'
    '</section>'
)
updated = repair_blog_related_routes(
    body,
    "pt",
    "/blog/owner/",
    ["live-a", "live-b", "live-c", "owner"],
    {
        "live-a": {"title": "A", "description": "A"},
        "live-b": {"title": "B", "description": "B"},
        "live-c": {"title": "C", "description": "C"},
        "owner": {"title": "Owner", "description": "Owner"},
    },
    {("/blog/live-c/", "pt"): {"title": "C localized", "description": "C localized"}},
)
assert "/pt/blog/retired-guide/" not in updated
assert "/pt/blog/live-c/" in updated
assert "C localized" in updated
assert updated.count('class="blog-related__item"') == 3
print("XUYI_LOCALIZED_BLOG_RELATED_ROUTES_PASSED")

