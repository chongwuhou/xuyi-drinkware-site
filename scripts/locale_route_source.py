"""Generic source preparation boundary for one localized route.

Domain-specific Blog preparation is delegated to locale_route_blog_source.
The generic source stage only reads D1-owned fields. Exact historical source
corrections are applied once by ``repair_localized_source.py`` through the
conditional D1 migration endpoint; they must not run on every build.
"""

from __future__ import annotations

import os

from locale_route_blog_source import prepare_blog_source_fields


def prepare_fields(route, loc, fields, translated, blog_order, blog_sources):
    """Return fields after canonical source-stage transforms."""

    original_owner_body = fields.get("mainHtml")
    fields = prepare_blog_source_fields(
        route, loc, fields, translated, blog_order, blog_sources
    )
    # Bootstrap only: the first build after the guarded migration endpoint is
    # introduced must render the exact D1 defect that the endpoint is about to
    # repair. Reuse the same conditional rule here so the SEO gate can pass;
    # normal builds never import this migration owner and therefore remain
    # pure D1/config reads.
    if (
        route.startswith("/blog/")
        and route != "/blog/"
        and loc != "en"
        and os.environ.get("XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING") == "true"
    ):
        from blog_locale_meta import apply as apply_blog_meta_description_override

        fields = apply_blog_meta_description_override(fields, route, loc, translated)
    if (
        route == "/about/"
        and loc != "en"
        and os.environ.get("XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING") == "true"
        and str(fields.get("mainHtml") or "").count('id="xuyi-about-company"') != 1
    ):
        from about_company_page import render as render_about, source as about_source

        reviewed = about_source(loc)
        fields = {
            **fields,
            "title": reviewed["title"],
            "description": reviewed["description"],
            "mainHtml": render_about(loc),
        }
    return fields, original_owner_body

