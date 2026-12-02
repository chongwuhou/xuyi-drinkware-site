"""Canonical product editorial source for the static renderer.

Product facts remain owned by the D1/CMS catalog.  This file owns only the
reviewed, source-backed editorial modules that are applied conditionally when
the corresponding D1 body still matches its recorded owner hash.  The former
phase/baseline files are migration inputs and are not part of the renderer
contract anymore.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
BUNDLE_PATH = ROOT / "data" / "product-editorial-modules.json"


def _load() -> dict[str, Any]:
    data = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
    if data.get("site") != "xuyi-drinkware-site" or data.get("schemaVersion") != 1:
        raise RuntimeError("Invalid product editorial source bundle")
    return data


BUNDLE = _load()
OPENINGS = BUNDLE["openings"]
FACTUAL_SECTIONS = BUNDLE["factualSections"]
VOLUME_SEO_BASELINES = BUNDLE["volumeSeoBaselines"]


def opening_source(name: str) -> dict[str, Any]:
    return OPENINGS[name]


def factual_source(name: str) -> dict[str, Any]:
    return FACTUAL_SECTIONS[name]
