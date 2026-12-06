"""Source collection stages for the localized static release.

These helpers only prepare in-memory translations. They do not write D1 or
dist, and they never replace an existing reviewed translation.
"""

from __future__ import annotations

import re

from locale_build_context import GALLERY_FALLBACK_TITLES
from locale_metadata_stages import valid_route


def collect_d1_page_translations(data, live, translated, dist):
    for item in data.get("translations",[]):

        rid=item.get("resourceId","")

        if not rid.startswith("page:"):continue

        from product_slug_fix import route as canonical_product_route

        route=canonical_product_route(rid[5:]);loc=item.get("locale");fields=item.get("content") or {}

        if not valid_route(route) or loc not in live:continue

        if not all(isinstance(fields.get(k),str) and fields[k].strip() for k in ("title","description","mainHtml")):continue

        body=fields["mainHtml"]

        if len(body)<120 or re.search(r"<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:",body,re.I):continue

        src=dist/route.lstrip("/")/"index.html"

        if route=="/":src=dist/"index.html"

        if src.is_file():

            # A newer D1 edit stored under the clean route wins over the

            # old imported Chinese-variant URL record, independent of order.

            direct=(rid[5:]==route)

            if direct or (route,loc) not in translated:

                translated[(route,loc)]=fields


    return translated


def add_generated_product_translations(data, live, translated, source_generated_routes, dist, catalog=None):
    # Reviewed source-photo LO additions have their own five-language native

    # content and SEO copy. Existing D1 translations always win, and no older

    # page translation is changed or auto-translated.

    if catalog is None:
        from catalog_repository import compatibility_catalog
        catalog = compatibility_catalog()
    LO_PRODUCTS, lo_detail = catalog.LO_PRODUCTS, catalog.lo_detail
    SERIES = catalog.SERIES

    for row in LO_PRODUCTS:

        model=row["model"]

        route="/products/"+row["slug"]+"/"

        src=dist/route.lstrip("/")/"index.html"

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

    GALLERY, gallery_detail, gallery_labels = catalog.GALLERY, catalog.gallery_detail, catalog.gallery_labels

    for row in GALLERY:

        route="/products/"+row["slug"]+"/"

        src=dist/route.lstrip("/")/"index.html"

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
    for product in SERIES.values():
        if product.get("manualNew") is not True or product.get("sourceDocument") not in FACTORY_SOURCE_DOCUMENTS:
            continue
        route="/products/"+str(product.get("slug") or product.get("model"))+"/"
        src=dist/route.lstrip("/")/"index.html"
        if not src.is_file():
            continue
        for loc in live:
            if (route,loc) not in translated:
                translated[(route,loc)]=factory_translation_for(product,loc,SERIES,catalog=catalog)
                source_generated_routes.add((route,loc))


    return translated, source_generated_routes


