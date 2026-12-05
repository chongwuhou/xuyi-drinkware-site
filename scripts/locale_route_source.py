"""D1-owned field preparation for one localized route.

This stage changes only the in-memory fields that are about to be rendered.
It never edits generated HTML or writes to D1.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from locale_build_context import ROOT
    from locale_content_stages import (
        _localized_blog_card,
        repair_blog_related_routes,
        sort_localized_blog_index,
    )
except ModuleNotFoundError:  # Direct package import from repository tooling/tests.
    from scripts.locale_build_context import ROOT
    from scripts.locale_content_stages import (
        _localized_blog_card,
        repair_blog_related_routes,
        sort_localized_blog_index,
    )


def prepare_fields(route, loc, fields, translated, blog_order, blog_sources):
    """Apply reviewed source transforms before the shared route renderer."""
    original_owner_body = fields.get("mainHtml")

    if route.startswith("/blog/"):
        from blog_media_source import blog_cover_from_cms_source

        slug = route.strip("/").split("/")[-1]
        fields = {
            **fields,
            "mainHtml": blog_cover_from_cms_source(
                fields["mainHtml"], route, loc,
                post=blog_sources.get(slug), posts=blog_sources,
            ),
        }

    if route == "/blog/":
        from blog_listing_layout import single_blog_index_heading

        fields = {**fields, "mainHtml": single_blog_index_heading(fields["mainHtml"], loc)}
        fallback_cards = {
            slug: _localized_blog_card(
                slug, loc, translated.get(("/blog/" + slug + "/", loc), {}),
                blog_sources.get(slug, {}),
            )
            for slug in blog_order
        }
        fields = {
            **fields,
            "mainHtml": sort_localized_blog_index(fields["mainHtml"], blog_order, fallback_cards),
        }

    from turkish_bottle_cap_source import reviewed_turkish_bottle_caps
    from spanish_reviewed_copy import reviewed_spanish_copy

    fields = reviewed_turkish_bottle_caps(route, loc, fields)
    fields = reviewed_spanish_copy(route, loc, fields)

    if route.startswith("/blog/"):
        from blog_editorial_inline import reviewed_localized_article

        slug = route.strip("/").split("/")[-1]
        fields = {
            **fields,
            "mainHtml": reviewed_localized_article(
                fields["mainHtml"], route, loc,
                source_original=original_owner_body,
                post=blog_sources.get(slug),
            ),
        }
        if route != "/blog/":
            fields = {
                **fields,
                "mainHtml": repair_blog_related_routes(
                    fields["mainHtml"],
                    loc,
                    route,
                    blog_order,
                    blog_sources,
                    translated,
                ),
            }

    from blog_meta_description_overrides import apply as apply_blog_meta_description_override

    fields = apply_blog_meta_description_override(fields, route, loc, translated)

    if route == "/about/":
        from about_company_page import source as about_source, apply_body, metadata_unchanged, baseline_body

        fields = {**fields}
        owner_body_is_baseline = baseline_body(fields["mainHtml"], loc)
        fields["mainHtml"] = apply_body(fields["mainHtml"], loc)
        if owner_body_is_baseline and metadata_unchanged(fields.get("title", ""), fields.get("description", ""), loc):
            fields["title"] = about_source(loc)["title"]
            fields["description"] = about_source(loc)["description"]

    if route == "/products/2506/":
        source_titles = json.loads(
            (ROOT / "data/product-2506-short-titles.json").read_text(encoding="utf8")
        )["locales"]
        previous = source_titles.get(loc)
        if previous and fields["title"] == previous["original"]:
            fields = {**fields, "title": previous["revised"]}

    return fields, original_owner_body

