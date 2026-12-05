"""Network side of the reviewed Blog batch publisher.

This module is intentionally limited to authenticated HTTP transport.  Batch
validation and HTML rendering live in separate modules so a failed editorial
batch cannot reach R2 or D1.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


ORIGIN = os.environ.get("XUYI_SITE_ORIGIN", "https://xuyibottles.com").rstrip("/")
INTENT = "explicit-owner-approval"


def request_json(path: str, token: str | None = None, payload=None):
    """Call one CMS endpoint and return its JSON response."""

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "XUYI-Blog-Batch-Publisher/2.0",
        "x-xuyi-publish-intent": INTENT,
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None if payload is None else json.dumps(
        payload, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    request = urllib.request.Request(
        ORIGIN + path,
        data=body,
        method="GET" if body is None else "POST",
        headers=headers,
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:1000]
        raise SystemExit(
            "XUYI request " + path + " HTTP " + str(err.code) + ": " + detail
        )


def publish_media(token: str, media: list[dict]):
    """Upload the already validated media set to R2."""

    if not media:
        return {"uploaded": [], "kept": []}
    result = request_json("/api/admin/blog-media-batch", token, {"media": media})
    if result.get("success") is not True:
        raise SystemExit("R2 media upload was not confirmed")
    print("XUYI_BLOG_MEDIA_UPLOADED", json.dumps(result, ensure_ascii=False, sort_keys=True))
    return result


def publish_d1_batch(token: str, payload: dict):
    """Commit the validated Blog records and translations to D1."""

    result = request_json("/api/admin/blog-batch", token, payload)
    if result.get("success") is not True:
        raise SystemExit("D1 Blog batch publication was not confirmed")
    print("XUYI_BLOG_BATCH_PUBLISHED", json.dumps(result, ensure_ascii=False, sort_keys=True))
    return result
