"""Immutable renderer context shared by shell and page modules."""

from __future__ import annotations

import hashlib
import json

from build_context import ROOT


SITE_CONFIG = json.loads((ROOT / "deployment/site.config.json").read_text(encoding="utf-8"))
SITE_ORIGIN = SITE_CONFIG["site"]["origin"]
INDEXING_APPROVED = SITE_CONFIG.get("site", {}).get("indexingApproved") is True


def _asset_version() -> str:
    assets = []
    for name in ("site.css", "site-settings.css"):
        asset = ROOT / "assets" / name
        if asset.is_file():
            assets.append(asset.read_bytes())
    return hashlib.sha256(b"\0".join(assets)).hexdigest()[:12]


ASSET_VERSION = _asset_version()

