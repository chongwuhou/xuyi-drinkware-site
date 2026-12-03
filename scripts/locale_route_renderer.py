#!/usr/bin/env python3

"""Render one complete localized route set from the D1 snapshot.

This module owns per-route transformations and source-stage HTML writing.
Snapshot collection and release finalization stay in locale_release_pipeline.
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
from lo_catalog import catalog_cards
from gallery_catalog import catalog_cards as gallery_catalog_cards
from scripts.locale_route_document import render_document


def render_localized_routes(data, languages, ready, live, translated, blog_order,
                           blog_sources, source_generated_routes, routes_by_locale):
    created=0

    for (route,loc),fields in translated.items():

        from scripts.locale_route_source import prepare_fields

        fields, original_owner_body = prepare_fields(
            route, loc, fields, translated, blog_order, blog_sources
        )

        original=(DIST/route.lstrip("/")/"index.html" if route!="/" else DIST/"index.html").read_text(encoding="utf-8")

        if '<main id="main-content">' not in original:continue

        prefix,remainder=original.split('<main id="main-content">',1)

        _,suffix=remainder.split('</main>',1)

        ui=live[loc].get("uiText",{})

        # A small JSON bundle provides translations for the shared JavaScript

        # carousel, catalog filters, FAQ search and inquiry status messages.

        # This also prevents the homepage hero reverting to English on rotation.

        runtime=RUNTIME_UI_TRANSLATIONS.get(loc,{})

        encoded=json.dumps(runtime,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")

        prefix=prefix.replace("</head>",'<script type="application/json" id="xuyi-runtime-ui">'+encoded+"</script></head>",1)

        if route=="/about/":

            from about_company_page import source as about_source,apply_body,metadata_unchanged,baseline_body

            fields={**fields}

            owner_body_is_baseline=baseline_body(fields['mainHtml'],loc)

            fields['mainHtml']=apply_body(fields['mainHtml'],loc)

            if owner_body_is_baseline and metadata_unchanged(fields.get('title',''),fields.get('description',''),loc):

                fields['title']=about_source(loc)['title']

                fields['description']=about_source(loc)['description']

        # 2506 source capacity is unverified. Shorten only known factory

        # default title; D1 owner-rewritten titles retain absolute priority.

        if route=="/products/2506/":

            source_titles=json.loads((ROOT/"data/product-2506-short-titles.json").read_text(encoding="utf8"))["locales"]

            previous=source_titles.get(loc)

            if previous and fields["title"]==previous["original"]:

                fields={**fields,"title":previous["revised"]}

        body=(localized_contact_body(original,fields["mainHtml"],loc) if route=="/contact/" else fields["mainHtml"])

        if route=="/":

            from home_bpa_source import add_home_bpa_note

            body=add_home_bpa_note(body,loc)

        if route=="/why-us/":

            from why_us_source import augment as why_us_buyer_evidence

            body=why_us_buyer_evidence(body,loc)

        if route.startswith("/products/") and route!="/products/":

            from catalog_view_model import SERIES
            from site_context import PRODUCT_OVERRIDES

            from product_editorial_openings import editor_intro

            current_product=next((v for v in SERIES.values() if v["slug"]==route.split("/")[2]),None)

            if current_product is not None:

                body=editor_intro(body,current_product,loc)

                from product_factual_sections import apply as verified_sku_sections

                body=verified_sku_sections(body,current_product,loc)
                # A D1 owner-selected SKU main photo is global across locales.
                # Older translated HTML may retain a previous catalog photo;
                # sync only the hero to the same reviewed source as Product.image.
                override=PRODUCT_OVERRIDES.get(str(current_product.get("model")),{})
                selected=override.get("image") if isinstance(override,dict) else None
                if isinstance(selected,str):
                    from product_image_sitemap import image_path
                    selected=image_path(selected,ORIGIN)
                    if selected:
                        pattern=r'(<img\b(?=[^>]*\bid="main-photo")[^>]*\bsrc=")[^"]+(")'
                        body,count=re.subn(pattern,lambda match:match.group(1)+selected+match.group(2),body,count=1,flags=re.I)
                        if count!=1:
                            raise RuntimeError("D1-selected main photo missing from localized product body: "+loc+" "+route)
        # Translated D1 body takes precedence; add common scenario-specific

        # buyer guidance inside the locale renderer before final HTML write.

        if route.startswith(("/applications/","/features/")):

            from curated_application_feature_answers import render_buyer_evidence

            body+=render_buyer_evidence(route,loc,body)

        if route.startswith("/blog/"):

            body=localize_blog_timeline(body,original,loc,route)
            body=localize_blog_byline(body,loc,route)
            body=dedupe_localized_blog_sections(body,route)
            if route != "/blog/":
                body=ensure_blog_image_geometry(body)

            # Do not append the legacy heuristic GEO block. Localized Blog
            # evidence must come from the translated D1/source-reviewed body.

        if route=="/products/" or route.startswith("/collections/"):

            body=dedupe_catalog_cards(body)

            body=gallery_catalog_cards(body,loc,route)

            body=catalog_cards(body,loc,route)

            body=factory_catalog_cards(body,loc,route,routes_by_locale[loc])

            body=dedupe_catalog_cards(body)

        if route=="/products/" or route.startswith("/collections/"):

            from catalog_crawlable_pagination import upgrade_localized_cms,upgrade_localized_catalog_navigation

            if route=="/products/":

                body=upgrade_localized_cms(body)

            body=upgrade_localized_catalog_navigation(

                body,loc,live[loc].get("pathPrefix",loc),

                UI_TRANSLATIONS.get(loc,{}),route

            )

        # Canonicalize only known broken transparent-variant hyperlinks.

        # Preserves owner-edited text, images, SEO and approved custom links.

        from product_slug_fix import normalize_local_links

        body=normalize_local_links(body)

        if route.startswith("/products/") and route!="/products/":

            # D1 translated bodies replace the English product HTML. Re-add

            # the same reviewed presentation module in this locale, without

            # touching the existing translated descriptions or SKU data.

            from catalog_view_model import SERIES

            model=route.removeprefix("/products/").strip("/")

            product=next((obj for obj in SERIES.values() if obj["slug"]==model),None)

            if product is None:raise ValueError("Missing material source for "+route)

            body=inject_materials(body,product,loc,route,routes_by_locale[loc])
            from scripts.catalog_enrichment import source_body_enrichment
            body=source_body_enrichment(body,loc,product)

            from collections import Counter

            from product_source_identity import source_product_identity

            body=source_product_identity(body,product,loc,Counter(x["images"][0] for x in SERIES.values()),allow_unbaselined=(route,loc) in source_generated_routes)

            from g_series_material_options import render_g_material_options

            body+=render_g_material_options(route,loc,body)

            # The D1-authored product introduction belongs immediately after H1; do not relocate it.

        # The homepage body is a D1-approved translation of previous English

        # markup. Refresh ONLY the immutable generic hero image asset; leave

        # all user-translated text and model photos unchanged.

        if route=="/":

            from media_quality_guard import upgrade_home_visual

            body=upgrade_home_visual(body,loc)

            from home_intro_source_photo import reviewed_home_intro_photo

            body=reviewed_home_intro_photo(body)

            prefix,count=re.subn(r'<script type="application/json" id="xuyi-home-banners">[^<]*</script>',

              lambda _:banner_tag(data,loc,routes_by_locale[loc]),prefix,count=1)

            if count!=1:raise RuntimeError("English homepage must have exactly one banner configuration")

            slide=banner_slides(data,loc,routes_by_locale[loc])[0]

            heading=html.escape(slide["title"])+" <span>"+html.escape(slide["highlight"])+"</span>"

            body=re.sub(r'(<h1\b[^>]*\bid="hero-title"[^>]*>).*?(</h1>)',

              lambda m:m.group(1)+heading+m.group(2),body,count=1,flags=re.S)

            body=re.sub(r'(<p\b[^>]*\bid="hero-description"[^>]*>).*?(</p>)',

              lambda m:m.group(1)+html.escape(slide["description"])+m.group(2),body,count=1,flags=re.S)

            body=re.sub(r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*>).*?(</a>)',

              lambda m:m.group(1)+html.escape(slide["cta"])+m.group(2),body,count=1,flags=re.S)

            body=re.sub(r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\balt=")[^"]+(")',

              lambda m:m.group(1)+html.escape(slide["alt"])+m.group(2),body,count=1)

            body=re.sub(r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\bsrc=")[^"]+(")',

              lambda m:m.group(1)+html.escape(slide["img"])+m.group(2),body,count=1)

            body=re.sub(r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*\bhref=")[^"]+(")',

              lambda m:m.group(1)+html.escape(slide["link"])+m.group(2),body,count=1)

        if route=="/":

            # Selected the final hero slide; now reserve its image geometry.

            from home_source_image_geometry import source_image_geometry

            body=source_image_geometry(body,route,loc)

        localized=re.sub("/+","/","/"+live[loc]["pathPrefix"]+(route if route!="/" else "/"))
        text=render_document(
            prefix=prefix,
            suffix=suffix,
            body=body,
            fields=fields,
            route=route,
            locale=loc,
            languages=languages,
            data=data,
            live=live,
            ui=ui,
            routes_by_locale=routes_by_locale,
            blog_sources=blog_sources,
            blog_order=blog_order,
        )
        dest=DIST/localized.lstrip("/")/"index.html";dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(text,encoding="utf-8")

        if route.startswith("/products/") and route!="/products/":
            # The localized image sitemap must use the final rendered D1-selected hero.
            translated[(route,loc)]={**fields,"mainHtml":body}
        created+=1

    return translated, created

