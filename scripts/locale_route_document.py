"""Finalize one localized HTML document.

The route renderer prepares source-owned body content; this module owns the
separate document boundary: localized chrome, metadata, structured data,
responsive media, buyer links and the final write-ready HTML.  Keeping that
boundary here prevents the route loop from becoming a second page builder.
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

from locale_build_context import LocaleRenderContext
from locale_content_stages import correct_reviewed_drinkware_terms, dedupe_catalog_cards, sort_localized_blog_index
from locale_metadata_stages import localize_structured_data, localize_verified_links, swap_meta, translate_chrome
from product_locale_seo import polish_product_head
from image_alt_quality import polish_image_alt
from media_alt_render import apply_media_alts


def render_document(
    *,
    prefix: str,
    suffix: str,
    body: str,
    fields: dict,
    route: str,
    locale: str,
    languages: list,
    data: dict,
    live: dict,
    ui: dict,
    routes_by_locale: dict,
    blog_sources: dict,
    blog_order: list[str],
    context: LocaleRenderContext | None = None,
) -> str:
    """Return the final localized document without mutating the source fields."""

    context = context or LocaleRenderContext.from_snapshot(data)
    runtime = context.runtime_ui_translations.get(locale, {})
    encoded = json.dumps(runtime, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    prefix = prefix.replace(
        "</head>",
        '<script type="application/json" id="xuyi-runtime-ui">' + encoded + "</script></head>",
        1,
    )

    text = translate_chrome(prefix, locale, ui) + '<main id="main-content">' + body + "</main>" + translate_chrome(suffix, locale, ui)
    text = localize_verified_links(text, locale, live[locale].get("pathPrefix", locale), routes_by_locale[locale])
    text = dedupe_catalog_cards(text)
    from scripts.catalog_enrichment import enrich_catalog_body
    from catalog_repository import SERIES
    text = enrich_catalog_body(text, locale, SERIES)
    text = text.replace('<html lang="en">', '<html lang="' + locale + '">', 1)
    text = re.sub(r"<title>[^<]*</title>", "<title>" + html.escape(fields["title"]) + "</title>", text, count=1)
    text = swap_meta(text, "description", fields["description"])

    for property_name, value in (("og:title", fields["title"]), ("og:description", fields["description"])):
        tag = '<meta property="' + property_name + '" content="' + html.escape(value, quote=True) + '">'
        current = r'<meta property="' + property_name + r'" content="[^"]*">'
        if re.search(current, text):
            text = re.sub(current, lambda _: tag, text, count=1)
        else:
            text = text.replace("</head>", tag + "</head>", 1)

    localized = re.sub(r"/+", "/", "/" + live[locale]["pathPrefix"] + (route if route != "/" else "/"))
    canonical = context.origin + localized
    text = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="' + canonical + '">', text, count=1)
    text = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="' + canonical + '">', text, count=1)
    text = localize_structured_data(text, locale, route, localized, fields, routes_by_locale[locale], live[locale]["pathPrefix"])

    if route.startswith("/blog/") and route != "/blog/":
        from blog_media_source import article_social_image_from_cms_source
        text = article_social_image_from_cms_source(text, route, post=blog_sources.get(route.strip("/").split("/")[-1]))

    text = polish_product_head(text, locale, route)
    text = correct_reviewed_drinkware_terms(text, locale)
    text = polish_image_alt(text, locale)
    text = apply_media_alts(text, data, locale)

    if route.startswith("/products/") and route != "/products/":
        from scripts.catalog_seo import pre_render_verified_meta
        model = route.removeprefix("/products/").strip("/")
        source_row = next((value for value in SERIES.values() if value["slug"] == model), None)
        if source_row:
            text = pre_render_verified_meta(text, locale, source_row, data)

    from search_intent_roles import render_search_intent
    text = render_search_intent(text, route, locale)
    from responsive_image_render import enhance_source_markup
    text = enhance_source_markup(text)

    if route.startswith("/products/") and route != "/products/":
        from product_reviews_source import at_product_source
        sku = route.removeprefix("/products/").strip("/")
        product = next((value for value in SERIES.values() if value["slug"] == sku), None)
        if product:
            text = at_product_source(text, product["model"], locale, data)
            from product_seo_d1_source import apply_d1_product_seo
            text = apply_d1_product_seo(text, product["slug"], locale, data)

    from scripts.enrichment_editorial_images import apply_to_document as apply_editorial_images
    from scripts.enrichment_lowres_images import apply_to_document as apply_lowres_images
    from scripts.enrichment_sports_category import apply_to_document as apply_sports_category_image
    from scripts.enrichment_category_cards import apply_to_document as apply_category_images
    from scripts.enrichment_shaker_hd import apply_to_document as apply_product_images
    text = apply_editorial_images(text, localized, locale)
    text = apply_lowres_images(text, localized, locale)
    text = apply_sports_category_image(text, localized, locale)
    text = apply_category_images(text, localized, locale)
    text = apply_product_images(text, localized, locale)
    if route.startswith("/blog/") and route != "/blog/":
        from responsive_image_render import promote_primary_blog_image
        text = promote_primary_blog_image(text)
    text = enhance_source_markup(text, include_legacy=True)

    from scripts.polish_priority_seo import apply_to_document as apply_priority_seo
    from scripts.enrichment_buyer_seo import apply_to_document as apply_curated_buyer_seo
    from scripts.buyer_journey_internal_links import apply_to_document as apply_buyer_journey_links
    text = apply_priority_seo(text, localized, locale)
    text = apply_curated_buyer_seo(text, localized, locale)
    text, _ = apply_buyer_journey_links(text, localized, locale)

    from seo_structured_components import add_at_render
    from scripts.contextual_share_metadata import apply_to_document as apply_contextual_share_preview
    from scripts.verified_trust_technical_seo import add_at_render as add_trust_technical_seo
    from scripts.product_hreflang import apply_to_document as apply_product_hreflang
    text = add_at_render(text, localized, locale)
    text, _ = apply_contextual_share_preview(text, localized, locale)
    text = add_trust_technical_seo(text, localized, locale)
    available_product_locales = None
    if route.startswith("/products/"):
        available_product_locales = {
            code for code, routes in routes_by_locale.items() if route in routes
        } | {"en"}
    text = apply_product_hreflang(
        text, localized, locale, languages, available_product_locales
    )
    if route == "/blog/":
        text = sort_localized_blog_index(text, blog_order)
    return text

