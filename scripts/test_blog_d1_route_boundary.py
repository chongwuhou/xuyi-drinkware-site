#!/usr/bin/env python3
"""Ensure a populated D1 Blog snapshot is the public static route boundary."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
snapshot = ROOT / "_local_ops" / "build-snapshot.json"
dist = ROOT / "dist"
if not snapshot.is_file() or not dist.is_dir():
    print("XUYI_BLOG_D1_ROUTE_BOUNDARY_SKIPPED")
    raise SystemExit(0)

state = json.loads(snapshot.read_text(encoding="utf8"))
rows = state.get("blogPosts") or []
if not rows:
    print("XUYI_BLOG_D1_ROUTE_BOUNDARY_SKIPPED_EMPTY_D1")
    raise SystemExit(0)

published = {
    str(row.get("slug"))
    for row in rows
    if isinstance(row, dict)
    and row.get("status") == "published"
    and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(row.get("slug") or ""))
}
routes = {
    page.parent.name
    for page in (dist / "blog").glob("*/index.html")
    if page.parent.name != "index.html"
}
unexpected = sorted(routes - published)
missing = sorted(published - routes)
if unexpected or missing:
    raise SystemExit(
        "XUYI_BLOG_D1_ROUTE_BOUNDARY_FAILED unexpected="
        + repr(unexpected)
        + " missing="
        + repr(missing)
    )
print("XUYI_BLOG_D1_ROUTE_BOUNDARY_PASSED", len(routes), "published D1 routes")
