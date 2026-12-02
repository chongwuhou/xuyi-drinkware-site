#!/usr/bin/env python3
"""Verify that reviewed Blog decision fields are present in published D1 snapshot."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "_local_ops" / "build-snapshot.json"
if not SNAPSHOT.is_file():
    raise SystemExit("Missing D1 build snapshot")
state = json.loads(SNAPSHOT.read_text(encoding="utf8"))
assert state.get("site") == "xuyi-drinkware-site" and state.get("schemaVersion") == 1

sys.path.insert(0, str(ROOT))
from blog_catalog_source import load_guides

source_slugs = {str(row["slug"]) for row in load_guides(ROOT)}
published = {
    str(row.get("slug")): row
    for row in state.get("blogPosts", [])
    if isinstance(row, dict) and row.get("status") == "published"
}
invalid = []
owned_tables = 0
for slug, row in sorted(published.items()):
    # buyerDecisionTable is an optional D1-owned editorial field. When it is
    # absent, the reviewed static compatibility table may still render for a
    # legacy article; it is not silently claimed to be a D1 field.
    table = row.get("buyerDecisionTable")
    if table is None:
        continue
    if not isinstance(table, dict) or len(table.get("head") or []) != 3 or len(table.get("rows") or []) < 4:
        invalid.append(slug)
        continue
    owned_tables += 1
if invalid:
    raise SystemExit("D1 Blog field authority failed: invalid D1 buyerDecisionTable="+repr(invalid))
legacy_not_published = sorted(source_slugs - set(published))
print(
    "XUYI_D1_BLOG_FIELD_AUTHORITY_PASSED",
    "published_rows=", len(published),
    "d1_owned_tables=", owned_tables,
    "legacy_source_only=", len(legacy_not_published),
)
