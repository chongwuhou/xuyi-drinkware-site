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
from locale_release_finalize import finalize_locale_release

# Active stage owners. render_locales.py remains the orchestration boundary.
from locale_content_stages import (
    BLOG_BYLINES,
    _localized_blog_card,
    correct_reviewed_drinkware_terms,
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
# Backward-compatible test/import name; the actual labels remain owned by the
# D1-configured locale build context rather than a renderer-local dictionary.
BLOG_DATE_LABELS = LOCALIZED_DATE_LABELS

from product_locale_seo import polish_product_head

from media_alt_render import apply_media_alts

from image_alt_quality import polish_image_alt

from product_material_performance import inject as inject_materials

from factory_catalog_locales import catalog_cards as factory_catalog_cards

def render_locales(data):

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

    for item in data.get("translations",[]):

        rid=item.get("resourceId","")

        if not rid.startswith("page:"):continue

        from product_slug_fix import route as canonical_product_route

        route=canonical_product_route(rid[5:]);loc=item.get("locale");fields=item.get("content") or {}

        if not valid_route(route) or loc not in live:continue

        if not all(isinstance(fields.get(k),str) and fields[k].strip() for k in ("title","description","mainHtml")):continue

        body=fields["mainHtml"]

        if len(body)<120 or re.search(r"<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:",body,re.I):continue

        src=DIST/route.lstrip("/")/"index.html"

        if route=="/":src=DIST/"index.html"

        if src.is_file():

            # A newer D1 edit stored under the clean route wins over the

            # old imported Chinese-variant URL record, independent of order.

            direct=(rid[5:]==route)

            if direct or (route,loc) not in translated:

                translated[(route,loc)]=fields

    # Reviewed source-photo LO additions have their own five-language native

    # content and SEO copy. Existing D1 translations always win, and no older

    # page translation is changed or auto-translated.

    from lo_catalog import LO_PRODUCTS,detail as lo_detail

    from catalog_view_model import SERIES

    for row in LO_PRODUCTS:

        model=row["model"]

        route="/products/"+row["slug"]+"/"

        src=DIST/route.lstrip("/")/"index.html"

        # Partial isolated translation fixtures contain only selected source

        # routes. Production builds always include all LO pages.

        if not src.is_file():continue

        for loc in live:

            if (route,loc) not in translated:

                copy=row["locales"][loc]

                translated[(route,loc)]={

                    "title":copy["seoTitle"],"description":copy["seoDescription"],

                    "mainHtml":lo_detail(SERIES[model],loc)}

    # G-series numbers ARE factory model IDs. Do not invent their currently

    # unprovided per-SKU capacity, material, packaging or test specifications.

    from gallery_catalog import GALLERY,detail as gallery_detail,LABELS as gallery_labels

    for row in GALLERY:

        route="/products/"+row["slug"]+"/"

        src=DIST/route.lstrip("/")/"index.html"

        if not src.is_file():continue

        for loc in live:

            if (route,loc) not in translated:

                name=row["locales"][loc]

                translated[(route,loc)]={

                    "title":(name+" | "+row["model"]+" | XUYI") if len(name+" | "+row["model"]+" | XUYI")<=60 else (GALLERY_FALLBACK_TITLES[loc]+" "+row["model"]+" | XUYI"),

                    "description":name+". "+gallery_labels[loc][2],

                    "mainHtml":gallery_detail(SERIES[row["model"]],loc)}

    # New factory models have reviewed English source data but no D1 locale
    # entries yet. Generate model-specific native pages only where D1 is absent.
    from factory_product_locales import SOURCE_DOCUMENTS as FACTORY_SOURCE_DOCUMENTS, translation_for as factory_translation_for
    from catalog_view_model import SERIES
    for product in SERIES.values():
        if product.get("manualNew") is not True or product.get("sourceDocument") not in FACTORY_SOURCE_DOCUMENTS:
            continue
        route="/products/"+str(product.get("slug") or product.get("model"))+"/"
        src=DIST/route.lstrip("/")/"index.html"
        if not src.is_file():
            continue
        for loc in live:
            if (route,loc) not in translated:
                translated[(route,loc)]=factory_translation_for(product,loc,SERIES)
                source_generated_routes.add((route,loc))

    # D1-published catalogs are fixed HTML snapshots; add only the eight

    # source-verified LO cards to their native-language grids, without

    # replacing the approved surrounding content.

    from lo_catalog import catalog_cards

    from gallery_catalog import catalog_cards as gallery_catalog_cards

    for loc in live:

        if ("/",loc) not in translated:

            raise RuntimeError("Refusing to publish "+loc+" without a reviewed localized homepage")

    routes_by_locale = {locale: {route for route, lang in translated if lang == locale}

                        for locale in live}

    from locale_route_renderer import render_localized_routes
    translated, created = render_localized_routes(
        data, languages, ready, live, translated, blog_order, blog_sources,
        source_generated_routes, routes_by_locale
    )

    finalize_locale_release(DIST, ORIGIN, ready, live, translated, created)






