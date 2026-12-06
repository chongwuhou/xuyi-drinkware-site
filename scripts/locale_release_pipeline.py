#!/usr/bin/env python3

"""Only publish complete reviewed translations in XUYI D1.

Keeps canonical/hreflang accurate: no English-body fake translated pages.

Uses precisely the same header, footer, side rail and assets as the English UI.

No additional language is published solely by being enabled in settings.

"""

import html

import json

import os

from pathlib import Path

import re

from urllib.parse import urlsplit

import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))

from home_banner_config import tag as banner_tag,for_locale as banner_slides

from locale_registry import approved_locales,local_url
from locale_build_context import (
    DIST,
    GALLERY_FALLBACK_TITLES,
    LOCALIZED_DATE_LABELS,
    ORIGIN,
    ROOT,
    RUNTIME_UI_TRANSLATIONS,
    UI_TRANSLATIONS,
    live_locales,
)
from locale_build_context import LocaleRenderContext
from locale_route_contract import LocaleRouteInputs
from locale_release_finalize import finalize_locale_release

# Active stage owners. render_locales.py remains the orchestration boundary.
from locale_content_stages import (
    BLOG_BYLINES,
    _localized_blog_card,
    normalize_drinkware_terms,
    dedupe_catalog_cards,
    dedupe_localized_blog_sections,
    localize_blog_byline,
    localize_blog_timeline,
    relocate_product_intro,
    sort_localized_blog_index,
)
from locale_media_stages import ensure_blog_image_geometry
from locale_metadata_stages import (
    CONTACT_FORM_TRANSLATIONS,
    localized_contact_body,
    localize_structured_data,
    localize_verified_links,
    swap_meta,
    translate_chrome,
    valid_route,
)
from locale_translation_sources import (
    add_generated_product_translations,
    collect_d1_page_translations,
)
# Backward-compatible test/import name; the actual labels remain owned by the
# D1-configured locale build context rather than a renderer-local dictionary.
BLOG_DATE_LABELS = LOCALIZED_DATE_LABELS

from product_locale_seo import polish_product_head

from media_alt_render import apply_media_alts

from image_alt_quality import polish_image_alt

from product_editorial_registry import inject_materials

from factory_catalog_locales import catalog_cards as factory_catalog_cards

def render_locales(data):

    context = LocaleRenderContext.from_snapshot(data)

    # Preserve D1-reviewed UI copy while getting the supported code and URL
    # prefix solely from the registry; no fixed language count is used here.
    languages=(data.get("languages") or {}).get("languages",[])
    ready=approved_locales(data)
    live=live_locales(data)

    translated={}
    blog_order=[str(row.get("slug")) for row in data.get("blogPosts",[])
                if isinstance(row,dict) and row.get("status")=="published"
                and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",str(row.get("slug","")))]
    if len(blog_order)!=len(set(blog_order)):
        raise RuntimeError("D1 Blog snapshot contains duplicate published slugs")
    blog_sources={str(row.get("slug")):row for row in data.get("blogPosts",[])
                  if isinstance(row,dict) and isinstance(row.get("slug"),str)}
    source_generated_routes=set()

    translated = collect_d1_page_translations(data, live, translated, DIST)
    translated, source_generated_routes = add_generated_product_translations(
        data, live, translated, source_generated_routes, DIST, catalog=context.catalog
    )
    # D1-published catalogs are fixed HTML snapshots; add only the eight

    # source-verified LO cards to their native-language grids, without

    # replacing the approved surrounding content.

    for loc in live:

        if ("/",loc) not in translated:

            raise RuntimeError("Refusing to publish "+loc+" without a reviewed localized homepage")

    routes_by_locale = {locale: {route for route, lang in translated if lang == locale}

                        for locale in live}

    from locale_route_renderer import render_localized_routes
    inputs = LocaleRouteInputs(
        data=data,
        languages=languages,
        ready=ready,
        live=live,
        translated=translated,
        blog_order=blog_order,
        blog_sources=blog_sources,
        source_generated_routes=source_generated_routes,
        routes_by_locale=routes_by_locale,
    )
    translated, created = render_localized_routes(inputs, context=context)

    finalize_locale_release(\n        DIST,\n        ORIGIN,\n        ready,\n        live,\n        translated,\n        created,\n        build_state=context.state,\n        series=context.catalog.SERIES,\n    )







