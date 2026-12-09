"""Product-only transforms for localized routes."""

from __future__ import annotations

import re
from collections import Counter


def _product_for_route(route: str, series: dict):
    model = route.removeprefix("/products/").strip("/")
    return next((value for value in series.values() if value["slug"] == model), None)


def apply_product_source_fields(
    body: str,
    *,
    route: str,
    locale: str,
    product_overrides: dict,
    series: dict,
    context,
    catalog=None,
) -> str:
    """Apply D1-selected identity and main-photo fields to a product body."""

    if not route.startswith("/products/") or route == "/products/":
        return body
    product = _product_for_route(route, series)
    if product is None:
        return body

    from product_editorial_registry import editor_intro, verified_sku_sections
    from product_image_sitemap import image_path

    body = editor_intro(body, product, locale)
    body = verified_sku_sections(body, product, locale, series)
    from scripts.localized_catalog_dimension_reference import project_dimension_reference
    body = project_dimension_reference(body, route, locale, product)
    override = product_overrides.get(str(product.get("model")), {})
    selected = override.get("image") if isinstance(override, dict) else None
    if not isinstance(selected, str):
        return body
    selected = image_path(selected, context.origin)
    if not selected:
        return body
    pattern = r'(<img\b(?=[^>]*\bid="main-photo")[^>]*\bsrc=")[^"]+(")'
    body, count = re.subn(
        pattern,
        lambda match: match.group(1) + selected + match.group(2),
        body,
        count=1,
        flags=re.I,
    )
    if count != 1:
        raise RuntimeError(
            "D1-selected main photo missing from localized product body: "
            + locale
            + " "
            + route
        )
    return body


def apply_product_enrichment(
    body: str,
    *,
    route: str,
    locale: str,
    series: dict,
    routes_by_locale: dict,
    source_generated_routes: set,
    catalog=None,
) -> str:
    """Apply material, source-identity and buyer-facing product modules."""

    if not route.startswith("/products/") or route == "/products/":
        return body
    product = _product_for_route(route, series)
    if product is None:
        raise ValueError("Missing material source for " + route)

    from g_series_material_options import render_g_material_options
    from product_editorial_registry import inject_materials
    from product_source_identity import source_product_identity
    from scripts.catalog_enrichment import source_body_enrichment

    body = inject_materials(body, product, locale, route, routes_by_locale[locale], catalog=catalog)
    body = source_body_enrichment(body, locale, product)
    body = source_product_identity(
        body,
        product,
        locale,
        Counter(x["images"][0] for x in series.values()),
        allow_unbaselined=(route, locale) in source_generated_routes,
    )
    return body + render_g_material_options(route, locale, body)



