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
    load_reviewed_snapshot,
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

def main():

    data=load_reviewed_snapshot()
    if data is None:return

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

    from site_renderer import SERIES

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
    from site_renderer import SERIES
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

    created=0

    for (route,loc),fields in translated.items():

        original_owner_body=fields.get("mainHtml")

        # Apply known photo corrections before localized CMS HTML rendering.

        # Only unchanged legacy covers are affected; admin edits take priority.

        if route.startswith("/blog/"):

            from blog_media_source import blog_cover_from_cms_source

            fields={**fields,"mainHtml":blog_cover_from_cms_source(fields["mainHtml"],route,loc)}

        # Blog list: normalize only the reviewed legacy secondary title.

        # This changes the source render, never dist or the CMS record.

        if route=="/blog/":

            from blog_listing_layout import single_blog_index_heading

            fields={**fields,"mainHtml":single_blog_index_heading(fields["mainHtml"],loc)}
            fallback_cards={
                slug:_localized_blog_card(
                    slug,loc,translated.get(("/blog/"+slug+"/",loc),{}),blog_sources.get(slug,{})
                )
                for slug in blog_order
            }
            fields={**fields,"mainHtml":sort_localized_blog_index(fields["mainHtml"],blog_order,fallback_cards)}

        # Correct a reviewed Turkish bottle-cap false friend in D1 source

        # fields *before* constructing HTML, SEO, OG and JSON-LD. Owner-edited

        # D1 text takes precedence; do not patch rendered dist files.

        from turkish_bottle_cap_source import reviewed_turkish_bottle_caps

        fields=reviewed_turkish_bottle_caps(route,loc,fields)

        from spanish_reviewed_copy import reviewed_spanish_copy

        fields=reviewed_spanish_copy(route,loc,fields)

        if route.startswith("/blog/"):

            from blog_editorial_inline import reviewed_localized_article

            fields={**fields,"mainHtml":reviewed_localized_article(fields["mainHtml"],route,loc,source_original=original_owner_body)}

        from blog_meta_description_overrides import apply as apply_blog_meta_description_override
        fields=apply_blog_meta_description_override(fields,route,loc,translated)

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

            from site_renderer import SERIES, PRODUCT_OVERRIDES

            from sku_unique_openings import editor_intro

            current_product=next((v for v in SERIES.values() if v["slug"]==route.split("/")[2]),None)

            if current_product is not None:

                body=editor_intro(body,current_product,loc)

                from sku_factual_sections import apply as verified_sku_sections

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

            from site_renderer import SERIES

            model=route.removeprefix("/products/").strip("/")

            product=next((obj for obj in SERIES.values() if obj["slug"]==model),None)

            if product is None:raise ValueError("Missing material source for "+route)

            body=inject_materials(body,product,loc,route,routes_by_locale[loc])
            from scripts.source_catalog_capacity_oz import source_body_enrichment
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

        text=translate_chrome(prefix,loc,ui)+'<main id="main-content">'+body+'</main>'+translate_chrome(suffix,loc,ui)

        text=localize_verified_links(text,loc,live[loc].get("pathPrefix",loc),routes_by_locale[loc])
        text=dedupe_catalog_cards(text)
        from site_renderer import SERIES
        from scripts.source_catalog_capacity_oz import enrich_catalog_body
        text=enrich_catalog_body(text,loc,SERIES)

        text=text.replace('<html lang="en">','<html lang="'+loc+'">',1)

        text=re.sub(r'<title>[^<]*</title>','<title>'+html.escape(fields["title"])+'</title>',text,count=1)

        text=swap_meta(text,"description",fields["description"])

        for property_name,value in (("og:title",fields["title"]),("og:description",fields["description"])):

            tag='<meta property="'+property_name+'" content="'+html.escape(value,quote=True)+'">'

            current=r'<meta property="'+property_name+'" content="[^"]*">'

            if re.search(current,text):text=re.sub(current,lambda _:tag,text,count=1)

            else:text=text.replace("</head>",tag+"</head>",1)

        localized="/"+live[loc]["pathPrefix"]+(route if route!="/" else "/")

        localized=re.sub("/+","/",localized)

        canonical=ORIGIN+localized

        text=re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="'+canonical+'">',text,count=1)

        text=re.sub(r'<meta property="og:url" content="[^"]*">','<meta property="og:url" content="'+canonical+'">',text,count=1)

        text=localize_structured_data(text,loc,route,localized,fields,routes_by_locale[loc],live[loc]["pathPrefix"])

        # Reflect the final D1/CMS localized Blog cover into OG/BlogPosting

        # at the source render boundary, never after dist is generated.

        if route.startswith("/blog/") and route!="/blog/":

            from blog_media_source import article_social_image_from_cms_source

            text=article_social_image_from_cms_source(text,route)

        text=polish_product_head(text,loc,route)

        text=correct_reviewed_drinkware_terms(text,loc)

        text=polish_image_alt(text,loc)

        text=apply_media_alts(text,data,loc)

        if route.startswith('/products/') and route!='/products/':

            from source_catalog_capacity_oz import pre_render_verified_meta

            from site_renderer import SERIES

            model=route.removeprefix('/products/').strip('/')

            source_row=next((v for v in SERIES.values() if v['slug']==model),None)

            if source_row:text=pre_render_verified_meta(text,loc,source_row,data)

        # Build visible FAQs and product card listings from the approved

        # translated D1 body during rendering; never patch generated pages.

        # Product/FAQ/WebPage and trust metadata are finalized after D1 SEO overrides.

        from search_intent_roles import render_search_intent

        text=render_search_intent(text,route,loc)

        # Enhance the D1-approved HTML at the locale source-render stage.

        from responsive_image_render import enhance_source_markup

        text=enhance_source_markup(text)

        # Source-render public, SKU-matched customer reviews from D1.

        if route.startswith("/products/") and route!="/products/":

            from site_renderer import SERIES

            from product_reviews_source import at_product_source

            sku=route.removeprefix("/products/").strip("/")

            product=next((v for v in SERIES.values() if v["slug"]==sku),None)

            if product:text=at_product_source(text,product["model"],loc,data)

            # D1 product SEO outranks every older localized/static fallback.

            if product:

                from product_seo_d1_source import apply_d1_product_seo
                text=apply_d1_product_seo(text,product["slug"],loc,data)
        from scripts.reviewed_editorial_images import apply_to_document as apply_reviewed_editorial_images
        text=apply_reviewed_editorial_images(text,localized,loc)
        from scripts.reviewed_lowres_editorial_round2 import apply_to_document as apply_reviewed_lowres_images
        text=apply_reviewed_lowres_images(text,localized,loc)
        from scripts.repair_mismatched_sports_category import apply_to_document as repair_sports_category_image
        text=repair_sports_category_image(text,localized,loc)
        from scripts.repair_remaining_category_cards import apply_to_document as repair_remaining_category_images
        text=repair_remaining_category_images(text,localized,loc)
        from scripts.apply_gpt_reviewed_shaker_hd import apply_to_document as apply_approved_product_images
        text=apply_approved_product_images(text,localized,loc)
        from responsive_image_render import promote_primary_blog_image
        if route.startswith('/blog/') and route!='/blog/':text=promote_primary_blog_image(text)
        text=enhance_source_markup(text, include_legacy=True)
        from scripts.polish_priority_seo import apply_to_document as apply_priority_seo
        text=apply_priority_seo(text,localized,loc)
        from scripts.curated_buyer_seo_round2 import apply_to_document as apply_curated_buyer_seo
        text=apply_curated_buyer_seo(text,localized,loc)
        from scripts.buyer_journey_internal_links import apply_to_document as apply_buyer_journey_links
        text,_=apply_buyer_journey_links(text,localized,loc)
        from seo_structured_components import add_at_render
        text=add_at_render(text,localized,loc)
        from scripts.contextual_share_metadata import apply_to_document as apply_contextual_share_preview
        text,_=apply_contextual_share_preview(text,localized,loc)
        from scripts.verified_trust_technical_seo import add_at_render as add_trust_technical_seo
        text=add_trust_technical_seo(text,localized,loc)
        from scripts.product_hreflang import apply_to_document as apply_product_hreflang
        text=apply_product_hreflang(text,localized,loc,languages)
        # Re-apply at the final document boundary so later SEO/enrichment
        # helpers cannot reintroduce a different localized card sequence.
        if route=="/blog/":
            text=sort_localized_blog_index(text,blog_order)
        dest=DIST/localized.lstrip("/")/"index.html";dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(text,encoding="utf-8")

        if route.startswith("/products/") and route!="/products/":
            # The localized image sitemap must use the final rendered D1-selected hero.
            translated[(route,loc)]={**fields,"mainHtml":body}
        created+=1

    finalize_locale_release(DIST, ORIGIN, ready, live, translated, created)

if __name__=="__main__":main()


