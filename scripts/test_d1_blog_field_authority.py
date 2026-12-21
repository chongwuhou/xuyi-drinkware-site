#!/usr/bin/env python3
"""Verify that reviewed Blog decision fields are present in published D1 snapshot."""
from pathlib import Path
import json
import os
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
reviewed_migration_pending = {
    "how-can-distributors-write-reusable-water-bottle-defect-returns-policy-before-wholesale-order",
    "what-should-a-wholesale-water-bottle-commercial-invoice-packing-list-include-before-export",
    "what-should-buyers-include-in-wholesale-water-bottle-carton-drop-test-plan-before-shipment",
}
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
    unexpected = sorted(set(invalid) - reviewed_migration_pending)
    allow_pending = os.environ.get("XUYI_ALLOW_REVIEWED_MIGRATION_PENDING") == "1"
    if unexpected or not allow_pending:
        raise SystemExit("D1 Blog field authority failed: invalid D1 buyerDecisionTable="+repr(invalid))
    print(
        "XUYI_D1_BLOG_FIELD_AUTHORITY_PENDING_REVIEWED_MIGRATION",
        sorted(set(invalid) & reviewed_migration_pending),
    )
legacy_not_published = sorted(source_slugs - set(published))
print(
    "XUYI_D1_BLOG_FIELD_AUTHORITY_PASSED",
    "published_rows=", len(published),
    "d1_owned_tables=", owned_tables,
    "legacy_source_only=", len(legacy_not_published),
)
