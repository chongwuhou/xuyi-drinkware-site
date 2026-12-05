"""Conditional migration rules for reviewed localized D1 source records.

The locale route source stage does not import this module. It is used only by
``repair_localized_source.py`` to compute an exact D1 conditional migration.
The rules respect the current field fingerprint and therefore never overwrite
a later human edit or run as a hidden build-time patch.
"""

from __future__ import annotations

import json

from locale_build_context import ROOT
from locale_rules_turkish import reviewed_turkish_bottle_caps
from locale_rules_spanish import reviewed_spanish_copy
from blog_locale_inline import reviewed_localized_article
from blog_locale_meta import apply as apply_blog_meta_description_override
from about_company_page import source as about_source, apply_body, metadata_unchanged, baseline_body


def apply_route_editorial_rules(
    *,
    route: str,
    locale: str,
    fields: dict,
    original_owner_body: str,
    blog_sources: dict,
    translated: dict,
):
    """Apply only registered reviewed exceptions to one in-memory route."""

    fields = reviewed_turkish_bottle_caps(route, locale, fields)
    fields = reviewed_spanish_copy(route, locale, fields)

    if route.startswith("/blog/") and route != "/blog/":
        slug = route.strip("/").split("/")[-1]
        fields = {
            **fields,
            "mainHtml": reviewed_localized_article(
                fields["mainHtml"], route, locale,
                source_original=original_owner_body,
                post=blog_sources.get(slug),
            ),
        }

    fields = apply_blog_meta_description_override(fields, route, locale, translated)

    if route == "/about/":
        fields = {**fields}
        owner_body_is_baseline = baseline_body(fields["mainHtml"], locale)
        fields["mainHtml"] = apply_body(fields["mainHtml"], locale)
        if owner_body_is_baseline and metadata_unchanged(fields.get("title", ""), fields.get("description", ""), locale):
            fields["title"] = about_source(locale)["title"]
            fields["description"] = about_source(locale)["description"]

    if route == "/products/2506/":
        source_titles = json.loads(
            (ROOT / "data/product-2506-short-titles.json").read_text(encoding="utf8")
        )["locales"]
        previous = source_titles.get(locale)
        if previous and fields["title"] == previous["original"]:
            fields = {**fields, "title": previous["revised"]}

    return fields


# Compatibility name for offline tools and old tests. New route code must use
# apply_route_editorial_rules so the owner is expressed as a current rule
# registry rather than a historical batch.
apply_reviewed_editorial_rules = apply_route_editorial_rules

