"""Generic source preparation boundary for one localized route.

Domain-specific Blog preparation is delegated to locale_route_blog_source.
Registered editorial rules are delegated to locale_editorial_rules. This
module only coordinates those stages and never owns a historical repair.
"""

from __future__ import annotations

from locale_editorial_rules import apply_route_editorial_rules
from locale_route_blog_source import prepare_blog_source_fields


def prepare_fields(route, loc, fields, translated, blog_order, blog_sources):
    """Return fields after canonical source-stage transforms."""

    original_owner_body = fields.get("mainHtml")
    fields = prepare_blog_source_fields(
        route, loc, fields, translated, blog_order, blog_sources
    )
    fields = apply_route_editorial_rules(
        route=route,
        locale=loc,
        fields=fields,
        original_owner_body=original_owner_body,
        blog_sources=blog_sources,
        translated=translated,
    )
    return fields, original_owner_body
