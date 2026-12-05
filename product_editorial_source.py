"""Canonical product editorial source for the static renderer.

Product facts remain owned by the D1/CMS catalog.  This file owns only the
reviewed, source-backed editorial modules that are applied conditionally when
the corresponding D1 body still matches its recorded owner hash.  The former
phase/baseline files are migration inputs and are not part of the renderer
contract anymore.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
BUNDLE_PATH = ROOT / "data" / "product-editorial-modules.json"


def _validate(data: dict[str, Any]) -> dict[str, Any]:
    if data.get("site") != "xuyi-drinkware-site" or data.get("schemaVersion") != 1:
        raise RuntimeError("Invalid product editorial source bundle")
    required = {
        "openings", "factualSections", "volumeSeoBaselines", "productIdentity",
        "transparentVariantTitles", "noVolumeSeo", "pendingFactoryFactVerification",
    }
    missing = sorted(required.difference(data))
    if missing:
        raise RuntimeError("D1 product editorial source is incomplete: " + ", ".join(missing))
    return data


def _load() -> dict[str, Any]:
    # A production release always has an authenticated snapshot. In that
    # mode the editorial bundle must come from D1; the checked-in JSON is only
    # an explicitly bounded first-deploy bootstrap input.
    snapshot_name = os.environ.get("XUYI_BUILD_SNAPSHOT", "")
    if snapshot_name and Path(snapshot_name).is_file():
        snapshot = json.loads(Path(snapshot_name).read_text(encoding="utf-8"))
        bundle = snapshot.get("productEditorial")
        if isinstance(bundle, dict):
            return _validate(bundle)
        if os.environ.get("XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING") == "true":
            return _validate(json.loads(BUNDLE_PATH.read_text(encoding="utf-8")))
        raise RuntimeError(
            "Authenticated D1 snapshot is missing productEditorial; "
            "run the guarded product editorial source migration before building"
        )
    # Offline unit tests and the one-time bootstrap deployment may read the
    # bundled migration payload. They never define the post-migration source.
    return _validate(json.loads(BUNDLE_PATH.read_text(encoding="utf-8")))


BUNDLE = _load()
OPENINGS = BUNDLE["openings"]
FACTUAL_SECTIONS = BUNDLE["factualSections"]
VOLUME_SEO_BASELINES = BUNDLE["volumeSeoBaselines"]


def opening_source(name: str) -> dict[str, Any]:
    return OPENINGS[name]


def factual_source(name: str) -> dict[str, Any]:
    return FACTUAL_SECTIONS[name]

