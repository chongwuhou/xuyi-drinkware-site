#!/usr/bin/env python3
"""Create the D1 navigation presentation bundle once, without overwriting it.

The JSON file is a migration input only. Production rendering consumes the
resulting ``site_state.navigation_config`` from the authenticated snapshot.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "site-navigation-defaults.json"
ORIGIN = os.environ.get("SITE_ORIGIN", "https://xuyibottles.com").rstrip("/")


def main() -> None:
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "")
    if not token:
        raise SystemExit("CLOUDFLARE_API_TOKEN is required for the guarded D1 navigation bootstrap")
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    payload = {
        "action": "bootstrap_navigation_config",
        "navigationConfig": {
            "schemaVersion": 1,
            "productColumns": source["productColumns"],
            "miniMenus": source["miniMenus"],
        },
    }
    request = urllib.request.Request(
        ORIGIN + "/api/admin/site-config",
        data=json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Cache-Control": "no-store",
            "User-Agent": "XUYI-Navigation-D1-Bootstrap/1.0",
            "x-xuyi-publish-intent": "explicit-owner-approval",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:1200]
        raise SystemExit(f"navigation D1 bootstrap returned HTTP {error.code}: {detail}") from error
    if not isinstance(result, dict) or result.get("error") or result.get("saved") is not True:
        raise SystemExit("navigation D1 bootstrap was not confirmed: " + str(result))
    print("XUYI_NAVIGATION_D1_BOOTSTRAP", json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()

