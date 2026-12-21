#!/usr/bin/env python3
"""Source gates for contracts that have repeatedly caused regressions."""
from __future__ import annotations
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(path): return (ROOT/path).read_text(encoding="utf-8")
route=read("functions/media/blog/[filename].js"); replacement=read("functions/api/admin/blog-media-replace.js")
contract=read("functions/_shared/blog-media-contract.js")
publisher=read("scripts/publish_blog_batch.py")
inputs=read("scripts/blog_batch_input.py")
transport=read("scripts/blog_batch_transport.py")
render=read("scripts/blog_batch_render.py")
workflow=read(".github/workflows/publish-xuyi.yml")
assert "BLOG_FILENAME_RE" in contract and "BLOG_MEDIA_MAX_BYTES" in contract
assert 'from "../../_shared/blog-media-contract.js"' in route
assert 'from "../../_shared/blog-media-contract.js"' in replacement
assert "const BLOG_FILENAME=" not in route and "/^[a-z0-9_-]{20,100}" not in replacement
assert "BLOG_FILENAME_RE.test(filename)" in route and "BLOG_FILENAME_RE.test(filename)" in replacement
assert '"publishedAt"' in inputs
assert 'required = (' in inputs and '"publishedAt"' in inputs
assert 'source["publishedAt"]' in inputs
assert 'source_path = str(row["sourcePath"]).replace("\\\\", "/")' in inputs
assert "def validate_source_post(post, targets):" in inputs
assert 'FAQs must be 4 objects with question and answer' in inputs
assert 'section {index} paragraph must be at least 650 characters' in inputs
assert "def render_post(post, locale, data, prefixes, source_locale):" in render
assert "def publish_media(token: str, media: list[dict]):" in transport
assert "def publish_d1_batch(token: str, payload: dict):" in transport
assert "payload = validate_and_prepare(batch_path)" in publisher
assert "media = payload.pop(\"media\")" in publisher
assert publisher.index("publish_media(token, media)") < publisher.index("publish_d1_batch(token, payload)")
assert publisher.index("payload = validate_and_prepare(batch_path)") < publisher.index("publish_media(token, media)")
assert "python scripts/test_publish_contract.py" in workflow and "scripts/verify_blog_batch_live.py" in workflow
assert "reviewed-blog-batch.json" not in workflow
assert "hashFiles('data/" not in workflow
print("XUYI_PUBLISH_CONTRACT_PASS")

