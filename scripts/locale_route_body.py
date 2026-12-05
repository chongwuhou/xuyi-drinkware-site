"""Prepare one localized route's source-owned body before document rendering.

The locale renderer is intentionally only a loop and write boundary.  This
module owns the route-specific body rules: D1 field preparation, product
modules, Blog/list ordering, catalog cards, homepage media and the final body
inputs passed to ``locale_route_document``.  It never writes files or D1.
"""

from __future__ import annotations

import html
import json
import re

from home_banner_config import tag as banner_tag, for_locale as banner_slides
from locale_content_stages import (
    correct_reviewed_drinkware_terms,
    dedupe_catalog_cards,
    dedupe_localized_blog_sections,
    localize_blog_byline,
    localize_blog_timeline,
)
from locale_media_stages import ensure_blog_image_geometry
from locale_metadata_stages import localized_contact_body
from locale_build_context import LocaleRenderContext
from build_context import PRODUCT_OVERRIDES


def prepare_localized_route(
    *,
    data,
    route,
    locale,
    fields,
    translated,
    blog_order,
    blog_sources,
    source_generated_routes,
    routes_by_locale,
    live,
    languages,
    original,
    prefix,
    context: LocaleRenderContext,
):
    """Return ``(fields, prefix, body)`` for one D1-backed locale route."""

    from locale_route_source import prepare_fields

    fields, original_owner_body = prepare_fields(
        route, locale, fields, translated, blog_order, blog_sources
    )
    ui = live[locale].get("uiText", {})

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

    body = (
        localized_contact_body(original, fields["mainHtml"], locale)
        if route == "/contact/"
        else fields["mainHtml"]
    )

    if route == "/":
        from home_bpa_source import add_home_bpa_note

        body = add_home_bpa_note(body, locale)
    if route == "/why-us/":
        from why_us_source import augment as why_us_buyer_evidence

        body = why_us_buyer_evidence(body, locale)

    if route.startswith("/applications/") or route.startswith("/features/"):
        from curated_application_feature_answers import render_buyer_evidence

        body += render_buyer_evidence(route, locale, body)

    if route.startswith("/products/") and route != "/products/":
        from catalog_repository import SERIES
        from product_editorial_openings import editor_intro
        from product_factual_sections import apply as verified_sku_sections
        from product_image_sitemap import image_path

        current_product = next(
            (value for value in SERIES.values() if value["slug"] == route.split("/")[2]),
            None,
        )
        if current_product is not None:
            body = editor_intro(body, current_product, locale)
            body = verified_sku_sections(body, current_product, locale)
            override = PRODUCT_OVERRIDES.get(str(current_product.get("model")), {})
            selected = override.get("image") if isinstance(override, dict) else None
            if isinstance(selected, str):
                selected = image_path(selected, context.origin)
                if selected:
                    pattern = r'(<img\b(?=[^>]*\bid="main-photo")[^>]*\bsrc=")[^"]+("")'
                    # The second quote in the source pattern is intentionally
                    # kept separate below; it makes the replacement safe when
                    # localized HTML contains additional attributes.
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

    if route.startswith("/blog/"):
        body = localize_blog_timeline(body, original, locale, route)
        body = localize_blog_byline(body, locale, route)
        body = dedupe_localized_blog_sections(body, route)
        if route != "/blog/":
            body = ensure_blog_image_geometry(body)

    if route == "/products/" or route.startswith("/collections/"):
        from factory_catalog_locales import catalog_cards as factory_catalog_cards
        from catalog_repository import CATALOG_SOURCE

        body = dedupe_catalog_cards(body)
        if CATALOG_SOURCE != "d1":
            from catalog_repository import gallery_catalog_cards, lo_catalog_cards
            body = gallery_catalog_cards(body, locale, route)
            body = lo_catalog_cards(body, locale, route)
        body = factory_catalog_cards(body, locale, route, routes_by_locale[locale])
        body = dedupe_catalog_cards(body)

        from catalog_crawlable_pagination import (
            upgrade_localized_catalog_navigation,
            upgrade_localized_cms,
        )

        if route == "/products/":
            body = upgrade_localized_cms(body)
        body = upgrade_localized_catalog_navigation(
            body,
            locale,
            live[locale].get("pathPrefix", locale),
            context.ui_translations.get(locale, {}),
            route,
        )

    from product_slug_fix import normalize_local_links

    body = normalize_local_links(body)

    if route.startswith("/products/") and route != "/products/":
        from collections import Counter

        from catalog_repository import SERIES
        from g_series_material_options import render_g_material_options
        from product_material_performance import inject as inject_materials
        from product_source_identity import source_product_identity
        from scripts.catalog_enrichment import source_body_enrichment

        model = route.removeprefix("/products/").strip("/")
        product = next((obj for obj in SERIES.values() if obj["slug"] == model), None)
        if product is None:
            raise ValueError("Missing material source for " + route)
        body = inject_materials(body, product, locale, route, routes_by_locale[locale])
        body = source_body_enrichment(body, locale, product)
        body = source_product_identity(
            body,
            product,
            locale,
            Counter(x["images"][0] for x in SERIES.values()),
            allow_unbaselined=(route, locale) in source_generated_routes,
        )
        body += render_g_material_options(route, locale, body)

    if route == "/":
        from media_quality_guard import upgrade_home_visual
        from home_intro_source_photo import reviewed_home_intro_photo
        from home_source_image_geometry import source_image_geometry

        body = upgrade_home_visual(body, locale)
        body = reviewed_home_intro_photo(body)
        prefix, count = re.subn(
            r'<script type="application/json" id="xuyi-home-banners">[^<]*</script>',
            lambda _: banner_tag(data, locale, routes_by_locale[locale]),
            prefix,
            count=1,
        )
        if count != 1:
            raise RuntimeError("English homepage must have exactly one banner configuration")
        slide = banner_slides(data, locale, routes_by_locale[locale])[0]
        heading = html.escape(slide["title"]) + " <span>" + html.escape(slide["highlight"]) + "</span>"
        body = re.sub(
            r'(<h1\b[^>]*\bid="hero-title"[^>]*>).*?(</h1>)',
            lambda match: match.group(1) + heading + match.group(2),
            body,
            count=1,
            flags=re.S,
        )
        body = re.sub(
            r'(<p\b[^>]*\bid="hero-description"[^>]*>).*?(</p>)',
            lambda match: match.group(1) + html.escape(slide["description"]) + match.group(2),
            body,
            count=1,
            flags=re.S,
        )
        body = re.sub(
            r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*>).*?(</a>)',
            lambda match: match.group(1) + html.escape(slide["cta"]) + match.group(2),
            body,
            count=1,
            flags=re.S,
        )
        body = re.sub(
            r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\balt=")[^"]+(")',
            lambda match: match.group(1) + html.escape(slide["alt"]) + match.group(2),
            body,
            count=1,
        )
        body = re.sub(
            r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\bsrc=")[^"]+(")',
            lambda match: match.group(1) + html.escape(slide["img"]) + match.group(2),
            body,
            count=1,
        )
        body = re.sub(
            r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*\bhref=")[^"]+(")',
            lambda match: match.group(1) + html.escape(slide["link"]) + match.group(2),
            body,
            count=1,
        )
        body = source_image_geometry(body, route, locale)

    return fields, prefix, body

