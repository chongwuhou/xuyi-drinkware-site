"""Generic source preparation boundary for one localized route.

Domain-specific Blog preparation is delegated to locale_route_blog_source.
The generic source stage only reads D1-owned fields. Exact historical source
corrections are applied once by ``repair_localized_source.py`` through the
conditional D1 migration endpoint; they must not run on every build.
"""

from __future__ import annotations

from locale_route_blog_source import prepare_blog_source_fields


def prepare_fields(route, loc, fields, translated, blog_order, blog_sources):
    """Return fields after canonical source-stage transforms."""

    original_owner_body = fields.get("mainHtml")
    fields = prepare_blog_source_fields(
        route, loc, fields, translated, blog_order, blog_sources
    )
    return fields, original_owner_body
