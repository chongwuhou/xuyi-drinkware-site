"""D1-owned field preparation for one localized route.

This stage changes only the in-memory fields that are about to be rendered.
It never edits generated HTML or writes to D1.
"""

from __future__ import annotations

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
    from locale_editorial_rules import apply_reviewed_editorial_rules
except ModuleNotFoundError:  # Direct package import from repository tooling/tests.
    from scripts.locale_build_context import ROOT
    from scripts.locale_content_stages import (
        _localized_blog_card,
        repair_blog_related_routes,
        sort_localized_blog_index,
    )
    from scripts.locale_editorial_rules import apply_reviewed_editorial_rules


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

    if route.startswith("/blog/"):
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

    fields = apply_reviewed_editorial_rules(
        route=route,
        locale=loc,
        fields=fields,
        original_owner_body=original_owner_body,
        blog_sources=blog_sources,
        translated=translated,
    )

    return fields, original_owner_body


