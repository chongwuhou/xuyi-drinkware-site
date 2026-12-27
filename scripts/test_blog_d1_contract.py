#!/usr/bin/env python3
"""Keep Python static Blog and JS dynamic Blog on one D1 record contract."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
contract = json.loads((ROOT / "contracts/blog-d1-record.json").read_text(encoding="utf-8"))
assert contract["table"] == "xuyi_blog_posts"
assert contract["publishedStatus"] == "published"
assert contract["rowFields"] == ["slug", "status", "content_json", "updated_at", "published_at"]
assert contract["snapshotFields"] == ["slug", "status"]
assert contract["order"] == ["COALESCE(published_at,updated_at) DESC", "slug ASC"]
py = (ROOT / "blog_d1_contract.py").read_text(encoding="utf-8")
view = (ROOT / "blog_view_model.py").read_text(encoding="utf-8")
records = (ROOT / "functions/_shared/blog-cms-records.js").read_text(encoding="utf-8")
snapshot = (ROOT / "functions/api/build-snapshot.js").read_text(encoding="utf-8")
contract_js = (ROOT / "functions/_shared/blog-d1-contract.js").read_text(encoding="utf-8")
assert "blog_d1_contract" in view and "has_blog_d1_snapshot_shape" in view
assert "contracts/blog-d1-record.json" in py
assert "blog-d1-contract.js" in records and "BLOG_D1_ORDER_SQL" in records
assert "blog-d1-contract.js" in snapshot and "parsePublishedBlogRow" in snapshot
assert "contracts/blog-d1-record.json" in contract_js
print("XUYI_BLOG_D1_CONTRACT_PASSED", contract["table"], "static/dynamic readers")

