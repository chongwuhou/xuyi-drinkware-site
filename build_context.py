"""Canonical build context for one XUYI static release.

This module owns only build identity and the authenticated D1/CMS snapshot.
It deliberately does not render HTML, apply SEO transforms, or write output.
Compatibility imports remain in site_context.py while production modules
migrate to this owner.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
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

@dataclass(frozen=True)
class BuildContext:
    """Validated inputs for one static build.

    The renderer modules still expose the historic mutable dictionaries below
    for test and compatibility callers.  They are projections of this one
    context, not separate sources of truth.  New code should receive or read
    ``BUILD_CONTEXT`` instead of reconstructing snapshot-derived maps.
    """

    root: Path
    state: dict[str, Any]
    languages: list[dict[str, Any]]
    output_dir: str
    page_overrides: dict[str, dict[str, Any]]
    product_overrides: dict[str, Any]
    brand_config: dict[str, Any]
    body_overrides: dict[str, str]

    @classmethod
    def from_environment(cls) -> "BuildContext":
        state = load_build_state()
        output_dir = os.environ.get("XUYI_OUTPUT_DIR", ".")
        if output_dir not in (".", "dist"):
            raise ValueError("XUYI_OUTPUT_DIR must be . or dist")
        return cls(
            root=ROOT,
            state=state,
            languages=approved_locales(state, require_resources=False) if state else [],
            output_dir=output_dir,
            page_overrides={
                str(value.get("route")): value
                for value in state.get("pages", [])
                if isinstance(value, dict)
            },
            product_overrides={
                str(value.get("model")): value.get("content", {})
                for value in state.get("products", [])
                if isinstance(value, dict)
            },
            brand_config=state.get("brand") or {},
            body_overrides={
                str(record.get("route")): record.get("mainHtml", "")
                for record in state.get("pageBodies", [])
                if isinstance(record, dict)
            },
        )


BUILD_CONTEXT = BuildContext.from_environment()

# Compatibility projections. Existing tests intentionally mutate these maps to
# simulate an administrator edit; keeping the references preserves that test
# contract while all derived values are created in one place above.
BUILD_STATE = BUILD_CONTEXT.state
BUILD_LANGUAGES = BUILD_CONTEXT.languages
PAGE_OVERRIDES = BUILD_CONTEXT.page_overrides
PRODUCT_OVERRIDES = BUILD_CONTEXT.product_overrides
BRAND_CONFIG = BUILD_CONTEXT.brand_config
BODY_OVERRIDES = BUILD_CONTEXT.body_overrides
BUILD_OUTPUT_DIR = BUILD_CONTEXT.output_dir
