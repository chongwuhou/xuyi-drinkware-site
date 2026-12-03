"""Canonical reviewed product-buyer introductions.

All reviewed opening cohorts are assembled here from the single
``product-editorial-modules.json`` bundle. Cohort names remain data
identifiers for auditability; they are not separate runtime pipelines.
"""

from __future__ import annotations

from hashlib import sha256
from html import escape
import re

from product_editorial_source import opening_source


OPENING_COHORTS = (
    "pilot",
    "phase2-6",
    "phase2-next14",
    "phase3-next14",
    "phase4-next14",
    "phase5-next14",
    "phase6-lo8",
    "phase7-g8",
    "phase8-last3",
)
SECOND_WAVE_COHORTS = OPENING_COHORTS[1:]
CATEGORY = {
    "sports": "Plastic Sports Water Bottles",
    "kids": "Kids Plastic Water Bottles",
    "jugs": "Large Capacity Water Jugs",
    "shakers": "Plastic Shaker Bottles",
}


def _copy_source(name: str) -> dict:
    source = opening_source(name)
    en = {group: dict(items) for group, items in source["en"].items()}
    locales = {
        slug: _locale_copy(source, group, slug)
        for group, items in en.items()
        for slug in items
    }
    owner = dict(source.get("owner", {}))
    addenda = {slug: dict(values) for slug, values in source.get("addenda", {}).items()}
    return {"en": en, "locales": locales, "owner": owner, "addenda": addenda}


def _locale_copy(source: dict, group: str, slug: str) -> dict:
    """Normalize both historical locale bundle shapes into slug-first data.

    The pilot bundle is grouped as ``locales[group][slug][locale]`` while
    later cohorts are grouped as ``locales[locale][slug]``.  Keeping this
    compatibility at the single source adapter prevents every renderer and
    test from having to know the historical storage shape.
    """
    locales = source.get("locales", {})
    if group in locales and slug in locales[group]:
        return dict(locales[group][slug])
    if slug in locales and isinstance(locales[slug], dict):
        return dict(locales[slug])
    return {
        locale: values[slug]
        for locale, values in locales.items()
        if isinstance(values, dict) and slug in values
    }


def _merge(cohorts: tuple[str, ...]) -> dict:
    merged = {"en": {}, "locales": {}, "owner": {}, "addenda": {}}
    for name in cohorts:
        source = opening_source(name)
        for group, models in source["en"].items():
            target = merged["en"].setdefault(group, {})
            overlap = set(target).intersection(models)
            if overlap:
                raise ValueError(
                    "Product editorial opening overlap: "
                    + name
                    + " / "
                    + ",".join(sorted(overlap))
                )
            target.update(models)
        for group, models in source["en"].items():
            for slug in models:
                merged["locales"][slug] = _locale_copy(source, group, slug)
        merged["owner"].update(source.get("owner", {}))
        merged["addenda"].update(source.get("addenda", {}))
    return merged


def _copy(merged: dict) -> dict[str, dict[str, str]]:
    copy = {
        slug: {"en": paragraph, **merged["locales"].get(slug, {})}
        for group, items in merged["en"].items()
        for slug, paragraph in items.items()
    }
    for sku, extras in merged["addenda"].items():
        for locale, extra in extras.items():
            if sku in copy and locale in copy[sku]:
                copy[sku][locale] = copy[sku][locale].rstrip() + " " + extra.strip()
    return copy


PILOT = _copy_source("pilot")
SECOND_WAVE = _merge(SECOND_WAVE_COHORTS)
ALL = _merge(OPENING_COHORTS)
PILOT_COPY = _copy(PILOT)
SECOND_WAVE_COPY = _copy(SECOND_WAVE)
COPY = _copy(ALL)
SELECTED_GROUP = {
    slug: group for group, items in ALL["en"].items() for slug in items
}


def editor_intro(body, row, locale, owner_edited=False):
    """Insert one reviewed introduction only while the owner hash is intact."""
    if owner_edited:
        return body
    slug = str(row.get("slug", ""))
    item = COPY.get(slug)
    if item is None or locale not in item:
        return body
    group = SELECTED_GROUP.get(slug)
    if group is None or row.get("category") != CATEGORY[group]:
        raise ValueError("Product editorial SKU/category mismatch: " + slug)
    if 'data-pilot-intro="' + slug + '"' in body:
        return body
    if locale != "en":
        baseline = ALL["owner"].get(slug, {}).get(locale)
        if not baseline or sha256(body.encode("utf8")).hexdigest() != baseline:
            return body
    h1 = re.search(r"<h1\b[^>]*>.*?</h1>", body, re.I | re.S)
    if not h1:
        return body
    rest = body[h1.end():]
    original = re.match(r"\s*<p class=\"copy-muted\">[\s\S]*?</p>", rest)
    if not original:
        return body
    paragraph = item[locale]
    expected_model = str(row.get("model", "")).split("透明款", 1)[0]
    if expected_model not in paragraph and slug not in paragraph:
        raise ValueError("Reviewed product introduction missing source model: " + slug + "/" + locale)
    rendered = '<p class="copy-muted product-buyer-intro" data-pilot-intro="' + escape(slug) + '">' + escape(paragraph) + "</p>"
    return body[:h1.end()] + rendered + rest[original.end():]
