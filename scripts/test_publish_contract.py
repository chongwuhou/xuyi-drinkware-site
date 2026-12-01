#!/usr/bin/env python3
"""Source gates for contracts that have repeatedly caused regressions."""
from __future__ import annotations
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BATCH=ROOT/"data"/"reviewed-blog-batch.json"
MEDIA_RE=re.compile(r"^/media/blog/[a-z0-9_-]{20,100}\.(?:jpg|png|webp)$")
DATE_RE=re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$")
def read(path): return (ROOT/path).read_text(encoding="utf-8")
route=read("functions/media/blog/[filename].js"); replacement=read("functions/api/admin/blog-media-replace.js")
contract=read("functions/_shared/blog-media-contract.js"); publisher=read("scripts/publish_blog_batch.py")
workflow=read(".github/workflows/publish-xuyi.yml")
assert "BLOG_FILENAME_RE" in contract and "BLOG_MEDIA_MAX_BYTES" in contract
assert 'from "../../_shared/blog-media-contract.js"' in route
assert 'from "../../_shared/blog-media-contract.js"' in replacement
assert "const BLOG_FILENAME=" not in route and "/^[a-z0-9_-]{20,100}" not in replacement
assert "BLOG_FILENAME_RE.test(filename)" in route and "BLOG_FILENAME_RE.test(filename)" in replacement
assert '"publishedAt"' in publisher
assert 'required = ("slug", "title", "description", "intro", "cover", "updated", "publishedAt"' in publisher
assert 'source["publishedAt"]' in publisher
assert "python scripts/test_publish_contract.py" in workflow and "scripts/verify_blog_batch_live.py" in workflow
if BATCH.is_file():
 data=json.loads(BATCH.read_text(encoding="utf-8")); posts=data.get("posts",[]) if isinstance(data,dict) else data; media=data.get("media",[]) if isinstance(data,dict) else []
 assert posts
 for post in posts: assert DATE_RE.fullmatch(str(post.get("publishedAt",""))),(post.get("slug"),"publishedAt required")
 seen=set()
 for item in media:
  path=str(item.get("path","")); assert MEDIA_RE.fullmatch(path),path; assert path not in seen,path; seen.add(path)
print("XUYI_PUBLISH_CONTRACT_PASS")
