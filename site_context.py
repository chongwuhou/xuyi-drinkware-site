"""Build-time project context shared by all source renderers.

This module owns only build identity and the authenticated D1/CMS snapshot.
It deliberately does not render HTML, apply SEO transforms, or write output.
Keeping this state outside ``site_renderer`` removes the old circular import
between the global renderer and Blog editorial code.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from locale_registry import approved_locales

ROOT = Path(__file__).resolve().parent


def load_build_state() -> dict[str, Any]:
    """Load and validate the one snapshot used by a clean build."""

    snapshot_path = os.environ.get("XUYI_BUILD_SNAPSHOT", "")
    if not snapshot_path:
        return {}
    path = Path(snapshot_path).resolve()
    if not path.is_file():
        raise RuntimeError("Missing XUYI build snapshot")
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("site") != "xuyi-drinkware-site" or state.get("schemaVersion") != 1:
        raise RuntimeError("Refusing build snapshot from another project")
    return state


BUILD_STATE = load_build_state()
BUILD_LANGUAGES = approved_locales(BUILD_STATE, require_resources=False) if BUILD_STATE else []
PAGE_OVERRIDES = {
    str(value.get("route")): value
    for value in BUILD_STATE.get("pages", [])
    if isinstance(value, dict)
}
PRODUCT_OVERRIDES = {
    str(value.get("model")): value.get("content", {})
    for value in BUILD_STATE.get("products", [])
    if isinstance(value, dict)
}
BRAND_CONFIG = BUILD_STATE.get("brand") or {}
BODY_OVERRIDES = {
    str(record.get("route")): record.get("mainHtml", "")
    for record in BUILD_STATE.get("pageBodies", [])
    if isinstance(record, dict)
}

BUILD_OUTPUT_DIR = os.environ.get("XUYI_OUTPUT_DIR", ".")
if BUILD_OUTPUT_DIR not in (".", "dist"):
    raise ValueError("XUYI_OUTPUT_DIR must be . or dist")
