#!/usr/bin/env python3
"""Move exact localized source repairs into D1, once and conditionally.

The renderer no longer applies reviewed title/body substitutions. This script
reads the current D1 translation rows, computes only the registered exact
correction, and writes through the conditional CMS endpoint. An owner edit that
does not match the original fingerprint is never overwritten.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from locale_editorial_rules import apply_route_editorial_rules


TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")
ORIGIN = os.environ.get("SITE_ORIGIN", "https://xuyibottles.com").rstrip("/")
ALLOW_BOOTSTRAP = "--allow-bootstrap" in sys.argv[1:]
PAGE_SIZE = 100


def write_output(name: str, value: object) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            handle.write(f"{name}={value}\n")


def request(path: str, payload: dict | None = None):
    if not TOKEN:
        raise RuntimeError("CLOUDFLARE_API_TOKEN is required for the localized D1 source migration")
    body = None if payload is None else json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    headers = {
        "Authorization": "Bearer " + TOKEN,
        "Accept": "application/json",
        "Cache-Control": "no-store",
        "User-Agent": "XUYI-Localized-Source-Migration/1.0",
        "x-xuyi-publish-intent": "explicit-owner-approval",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(ORIGIN + path, data=body, method="GET" if body is None else "POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:1200]
        if ALLOW_BOOTSTRAP and error.code == 503 and ("Error 1102" in detail or "worker_exceeded_resources" in detail):
            # The previous Pages revision cannot enumerate the raw translation
            # table within its Worker budget.  Let this release deploy the
            # bounded endpoint first; the post-deploy migration will run there.
            raise SystemExit(2) from error
        if ALLOW_BOOTSTRAP and error.code == 401 and path.startswith("/api/admin/page-translations"):
            # The first rollout may still be served by the old read-only or
            # unbound migration route. Deploy the binding and endpoint first;
            # post-deploy migration runs without bootstrap tolerance.
            raise SystemExit(2) from error
        if ALLOW_BOOTSTRAP and error.code in (400, 404) and "Unknown" in detail:
            raise SystemExit(2) from error
        raise RuntimeError(f"{path} returned HTTP {error.code}: {detail}") from error
    if not isinstance(result, dict):
        raise RuntimeError(path + " returned invalid JSON")
    if result.get("error"):
        if ALLOW_BOOTSTRAP and "Unknown" in str(result["error"]):
            raise SystemExit(2)
        raise RuntimeError(f"{path} failed: {result['error']}")
    return result


def migration_changes():
    pages = []
    offset = 0
    while True:
        page_response = request(f"/api/admin/page-translations?raw=1&limit={PAGE_SIZE}&offset={offset}")
        batch = page_response.get("items") or []
        # A pre-pagination Pages revision may ignore the query parameters.
        # Accept that one legacy response once; never loop on the same rows.
        if len(batch) > PAGE_SIZE:
            pages = batch
            break
        pages.extend(batch)
        if len(batch) < PAGE_SIZE:
            break
        offset += len(batch)
    # The first rollout may still be served by the previous Pages revision.
    # A legacy response can look valid but omit the raw fingerprint required
    # for an owner-safe conditional write. Treat that as bootstrap-pending;
    # never silently report zero changes and build stale localized content.
    if pages and any("rawJson" not in item for item in pages if isinstance(item, dict)):
        if ALLOW_BOOTSTRAP:
            raise SystemExit(2)
        raise RuntimeError("/api/admin/page-translations does not expose raw migration fingerprints")
    # Blog source content must come from the same authenticated D1 snapshot
    # used by the renderer.  Do not widen the admin Blog endpoint just for a
    # migration: the browser/admin route has a different authorization
    # boundary and is not a build input.
    blog_rows = request("/api/build-snapshot").get("blogPosts") or []
    blog_sources = {str(row.get("slug")): row for row in blog_rows if row.get("slug")}
    translation_index = {
        (str(item.get("route") or ""), str(item.get("locale") or "")): item.get("content")
        for item in pages
        if item.get("route") and item.get("locale") and isinstance(item.get("content"), dict)
    }
    changes = []
    for item in pages:
        route = str(item.get("route") or "")
        locale = str(item.get("locale") or "")
        current = item.get("content")
        if not route or not locale or not isinstance(current, dict) or not item.get("rawJson"):
            continue
        next_fields = apply_route_editorial_rules(
            route=route,
            locale=locale,
            fields=current,
            original_owner_body=current.get("mainHtml", ""),
            blog_sources=blog_sources,
            translated=translation_index,
        )
        if next_fields != current:
            changes.append({
                "route": route,
                "locale": locale,
                "expectedRaw": item["rawJson"],
                "next": next_fields,
            })
    return changes


def main() -> None:
    # This article is NOT part of automatic build/post-deploy migrations.
    # Stage 1 reads only. Stage 2 requires the current plan fingerprint.
    args = sys.argv[1:]
    if args and args != ["--allow-bootstrap"]:
        from handover_matrix_migration import run as run_handover
        if args == ["--handover-matrix-plan"]:
            run_handover(request)
            return
        if len(args) == 2 and args[0] == "--handover-matrix-apply":
            import re
            if re.fullmatch(r"[0-9a-f]{64}", args[1]):
                run_handover(request, approved_digest=args[1])
                return
        raise SystemExit("Use --handover-matrix-plan or --handover-matrix-apply PLAN_SHA256, without bootstrap.")
    changes = migration_changes()
    changed = 0
    already = 0
    for start in range(0, len(changes), PAGE_SIZE):
        result = request(
            "/api/admin/page-translations",
            {"action": "conditional-source-migration", "changes": changes[start:start + PAGE_SIZE]},
        )
        changed += int(result.get("changed") or 0)
        already += int(result.get("alreadyCorrect") or 0)
    write_output("localized_changed", changed)
    print("XUYI_LOCALIZED_SOURCE_MIGRATION", json.dumps({"planned": len(changes), "changed": changed, "alreadyCorrect": already}, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()


