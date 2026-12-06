"""Coordinate source-owned transforms for one localized route.

Domain rules live in locale_route_* modules. This file is intentionally a
small orchestration boundary and never owns homepage, Blog, product or catalog
logic itself.
"""

from __future__ import annotations

import json
from locale_build_context import LocaleRenderContext
from locale_route_contract import LocaleRouteInputs
from locale_route_blog import prepare_blog_route_body
from locale_route_catalog import prepare_catalog_route_body
from locale_route_home import apply_home_route
from locale_route_product import apply_product_enrichment, apply_product_source_fields
from locale_route_special import prepare_special_route_body
from product_slug_fix import normalize_local_links


def prepare_localized_route(*, inputs: LocaleRouteInputs, route, locale, fields,
                            original, prefix, context: LocaleRenderContext):
    """Return a fields/prefix/body tuple for one D1-backed locale route."""

    from locale_route_source import prepare_fields

    fields, original_owner_body = prepare_fields(
        route, locale, fields, inputs.translated, inputs.blog_order, inputs.blog_sources
    )
    runtime = context.runtime_ui_translations.get(locale, {})
    encoded = json.dumps(runtime, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    prefix = prefix.replace(
        "</head>",
        '<script type="application/json" id="xuyi-runtime-ui">'
        + encoded
        + "</script></head>",
        1,
    )

    body = prepare_special_route_body(
        fields["mainHtml"], route=route, locale=locale, original=original
    )
    body = apply_product_source_fields(
        body,
        route=route,
        locale=locale,
        product_overrides=context.product_overrides,
        series=context.catalog.SERIES,
        context=context,
    )
    body = prepare_blog_route_body(
        body,
        original=original,
        route=route,
        locale=locale,
        blog_order=inputs.blog_order,
        blog_sources=inputs.blog_sources,
        translated=inputs.translated,
    )
    body = prepare_catalog_route_body(
        body,
        route=route,
        locale=locale,
        live=inputs.live,
        routes_by_locale=inputs.routes_by_locale,
        context=context,
    )
    body = normalize_local_links(body)
    body = apply_product_enrichment(
        body,
        route=route,
        locale=locale,
        series=context.catalog.SERIES,
        routes_by_locale=inputs.routes_by_locale,
        source_generated_routes=inputs.source_generated_routes,
    )
    if route == "/":
        body, prefix = apply_home_route(
            body,
            prefix,
            data=inputs.data,
            locale=locale,
            routes_by_locale=inputs.routes_by_locale,
            context=context,
        )

    return fields, prefix, body


