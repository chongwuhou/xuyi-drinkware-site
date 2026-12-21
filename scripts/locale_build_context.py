"""Read-only inputs shared by the localized release stages.

This module owns paths and reviewed source resources only. It does not render
HTML, mutate D1/R2, or write ``dist/``; the locale pipeline consumes the
validated snapshot and performs those stages explicitly.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from locale_registry import approved_locales

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SNAPSHOT = ROOT / "_local_ops" / "build-snapshot.json"
SITE_CONFIG = json.loads((ROOT / "deployment/site.config.json").read_text(encoding="utf-8"))
ORIGIN = SITE_CONFIG["site"]["origin"]
UI_TRANSLATIONS = json.loads((ROOT / "data/ui-translations.json").read_text(encoding="utf-8"))
RUNTIME_UI_TRANSLATIONS = json.loads((ROOT / "data/runtime-ui-translations.json").read_text(encoding="utf-8"))
LOCALIZED_DATE_LABELS = {
    locale: (labels["published"], labels["reviewed"])
    for locale, labels in json.loads((ROOT / "data/blog-date-labels.json").read_text(encoding="utf-8")).items()
}
GALLERY_FALLBACK_TITLES = {
    locale: entry["title"]
    for locale, entry in json.loads((ROOT / "data/gallery-short-titles.json").read_text(encoding="utf-8")).items()
}


@dataclass(frozen=True)
class LocaleRenderContext:
    """Explicit immutable inputs shared by one localized release."""

    root: Path
    dist: Path
    origin: str
    ui_translations: dict
    runtime_ui_translations: dict
    localized_date_labels: dict
    gallery_fallback_titles: dict
    product_overrides: dict
    state: dict
    catalog: Any

    @classmethod
    def from_snapshot(cls, _snapshot):
        from catalog_repository import load_catalog
        return cls(
            root=ROOT,
            dist=DIST,
            origin=ORIGIN,
            ui_translations=UI_TRANSLATIONS,
            runtime_ui_translations=RUNTIME_UI_TRANSLATIONS,
            localized_date_labels=LOCALIZED_DATE_LABELS,
            gallery_fallback_titles=GALLERY_FALLBACK_TITLES,
            product_overrides={
                str(row.get("model")): row.get("content", {})
                for row in (_snapshot.get("products") or [])
                if isinstance(row, dict) and isinstance(row.get("model"), str)
            },
            state=_snapshot,
            catalog=load_catalog(SimpleNamespace(root=ROOT, state=_snapshot)),
        )


def load_reviewed_snapshot():
    """Return the reviewed D1 snapshot or ``None`` when locale build is skipped."""

    if not SNAPSHOT.is_file():
        print("XUYI_LOCALES_SKIPPED: no reviewed D1 snapshot")
        return None
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    if data.get("site") != "xuyi-drinkware-site":
        raise RuntimeError("Wrong locale source site")
    return data


def live_locales(snapshot):
    """Return the configured non-source locales with their reviewed labels."""

    languages = (snapshot.get("languages") or {}).get("languages", [])
    original = {row.get("code"): row for row in languages}
    ready = approved_locales(snapshot)
    return {
        row["code"]: {**original.get(row["code"], {}), **row}
        for row in ready
        if row["code"] != snapshot.get("languages", {}).get("sourceLocale", "en")
    }


