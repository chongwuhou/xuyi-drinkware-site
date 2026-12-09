#!/usr/bin/env python3
"""Single reviewed Blog batch entry point.

The entry point is an orchestration boundary only:

    validate/configure -> render payload -> prepare media -> commit R2/D1

Every row and locale is validated before the first R2 request. All business
content remains in D1 after publication; this script never edits static output.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from blog_batch_input import build_batch_payload, public_locale_config
from blog_batch_render import render_post
from blog_batch_transport import publish_d1_batch, publish_media, verify_reviewed_catalog, verify_reviewed_media


def validate_and_prepare(batch_path: Path):
    """Read D1 language configuration and build a complete validated payload."""

    document = json.loads(batch_path.read_text(encoding="utf-8"))
    source_locale, prefixes, targets = public_locale_config()
    return build_batch_payload(
        document,
        source_locale,
        prefixes,
        targets,
        batch_path,
        render_post,
    )


def publish_batch(batch_path: Path, token: str):
    """Run the explicit four-stage publish flow."""

    payload = validate_and_prepare(batch_path)
    doc = json.loads(batch_path.read_text(encoding="utf-8"))
    verify_reviewed_catalog(payload, doc.get("sourceReview") if isinstance(doc, dict) else None, token)
    media = payload.pop("media")
    publish_media(token, media)
    verify_reviewed_media(media)
    return publish_d1_batch(token, payload)


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: publish_blog_batch.py <reviewed-batch.json>")
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "")
    if not token:
        raise SystemExit("CLOUDFLARE_API_TOKEN unavailable")
    publish_batch(Path(sys.argv[1]), token)


if __name__ == "__main__":
    main()
