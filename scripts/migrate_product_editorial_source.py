#!/usr/bin/env python3
"""Conditionally move the reviewed product editorial bundle into D1.

The checked-in bundle is a migration payload only. The endpoint is create-only:
an existing different D1 value is a hard conflict, so a later run cannot
overwrite an owner edit or silently restore an old batch.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "product-editorial-modules.json"
TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")
ORIGIN = os.environ.get("SITE_ORIGIN", "https://xuyibottles.com").rstrip("/")
ALLOW_BOOTSTRAP = "--allow-bootstrap" in sys.argv[1:]


def output(name: str, value: object) -> None:
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(f"{name}={value}\n")


def env(name: str, value: str) -> None:
    target = os.environ.get("GITHUB_ENV")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(f"{name}={value}\n")


def call(bundle: dict) -> dict:
    if not TOKEN:
        raise RuntimeError("CLOUDFLARE_API_TOKEN is required for the product editorial D1 migration")
    raw = SOURCE.read_bytes()
    payload = {
        "site": "xuyi-drinkware-site",
        "schemaVersion": 1,
        "sourceVersion": str(bundle.get("sourceVersion") or ""),
        "sourceHash": hashlib.sha256(raw).hexdigest(),
        "bundle": bundle,
    }
    request = urllib.request.Request(
        ORIGIN + "/api/admin/product-editorial-source",
        data=json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": "Bearer " + TOKEN,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Cache-Control": "no-store",
            "User-Agent": "XUYI-Product-Editorial-D1-Migration/1.0",
            "x-xuyi-publish-intent": "explicit-owner-approval",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:1200]
        # The pre-migration production build has no POST handler at this path.
        # Pages may answer that old route with 404 or 405; both are a narrow,
        # expected bootstrap signal. Keep 400/401 gated by their diagnostics so
        # malformed payloads and authorization failures never become bootstrap.
        old_route = error.code in (404, 405) or (
            error.code in (400, 401)
            and ("Unknown" in detail or "Not Found" in detail or "Unauthorized" in detail)
        )
        if ALLOW_BOOTSTRAP and old_route:
            raise SystemExit(2) from error
        raise RuntimeError(f"product editorial migration returned HTTP {error.code}: {detail}") from error
    if not isinstance(result, dict) or result.get("error"):
        raise RuntimeError("product editorial migration failed: " + str(result.get("error") if isinstance(result, dict) else result))
    if result.get("success") is not True or result.get("sourceMigration") is not True:
        raise RuntimeError("D1 product editorial migration was not confirmed")
    return result


def main() -> None:
    bundle = json.loads(SOURCE.read_text(encoding="utf-8"))
    try:
        result = call(bundle)
    except SystemExit as pending:
        if pending.code == 2 and ALLOW_BOOTSTRAP:
            env("XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING", "true")
            output("pending", "true")
            output("changed", "0")
            print("XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING")
        raise
    env("XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING", "false")
    output("pending", "false")
    output("changed", int(result.get("changed") or 0))
    print("XUYI_PRODUCT_EDITORIAL_MIGRATION", json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()

