"""Network side of the reviewed Blog batch publisher.

This module is intentionally limited to authenticated HTTP transport.  Batch
validation and HTML rendering live in separate modules so a failed editorial
batch cannot reach R2 or D1.
"""

from __future__ import annotations

import json
import hashlib
import re
import time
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


def verify_reviewed_media(media, *, opener=urllib.request.urlopen, pause=time.sleep):
    """Public, credential-free exact-byte check before the D1 commit; legacy rows opt out."""
    for item in media:
        if "sha256" not in item:
            continue
        expected, path = item["sha256"], item.get("path", "")
        if not re.fullmatch(r"[a-f0-9]{64}", str(expected)) or not re.fullmatch(r"/media/blog/[a-z0-9_-]+[.]webp", path):
            raise ValueError("Invalid reviewed WebP hash or public path")
        url = ORIGIN + path + "?reviewed=" + expected[:16]
        request = urllib.request.Request(url, headers={"User-Agent": "XUYI-Reviewed-Media/1.0", "Cache-Control": "no-cache"})
        for attempt in range(4):
            try:
                with opener(request, timeout=20) as response:
                    if response.status != 200 or response.geturl() != url or response.headers.get_content_type() != "image/webp":
                        raise ValueError("Reviewed cover HTTP, destination or MIME mismatch: " + path)
                    content = response.read(350 * 1024 + 1)
                    if not (30000 <= len(content) <= 350 * 1024) or hashlib.sha256(content).hexdigest() != expected:
                        raise ValueError("Reviewed cover SHA or size mismatch: " + path)
                break
            except urllib.error.HTTPError as error:
                if error.code not in (404, 429, 500, 502, 503, 504) or attempt == 3:
                    raise
            except (TimeoutError, urllib.error.URLError):
                if attempt == 3:
                    raise
            pause(2 ** attempt)
        print("XUYI_REVIEWED_MEDIA_SHA_VERIFIED", path, expected)


def verify_reviewed_catalog(payload, review, token):
    """Fresh read checks changes since the human topic and linked-catalog audit."""
    if not review:
        return
    snapshot = request_json("/api/build-snapshot", token)
    if snapshot.get("site") != "xuyi-drinkware-site" or type(snapshot.get("publishRevision")) is not int:
        raise ValueError("Unrecognized source snapshot")
    existing = {row["slug"] for row in snapshot["blogPosts"] if row.get("status") == "published"}
    known = set(review["auditedBlogSlugs"])
    new = {row["slug"] for row in payload["posts"]}
    if existing != known or new & existing:
        raise ValueError("Reviewed Blog catalog changed; inspect before any write. Added: " +
                         str(sorted(existing-known)) + "; removed: " + str(sorted(known-existing)))
    products = {str(row["model"]).lower() for row in snapshot["catalogProducts"]}
    for row in payload["posts"]:
        post = row["post"]
        if not set(post["related"]) <= existing or any(note["sku"].lower() not in products for note in post["product_notes"]):
            raise ValueError("Linked D1 article or model is no longer published: " + post["slug"])
    print("XUYI_REVIEWED_D1_TOPICS_AND_PRODUCTS", len(existing), "revision", snapshot["publishRevision"])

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
