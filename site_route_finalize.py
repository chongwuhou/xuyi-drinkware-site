"""Final document boundary for the English route renderer.

This module owns metadata, structured data, media, hreflang and final source
transforms after a route body has been assembled. It deliberately does not
load D1 state or write files; the route orchestrator supplies an explicit
snapshot and keeps artifact I/O at the outer boundary.
"""

import html
import json
import re

from home_banner_config import tag as banner_tag, for_locale as banner_slides
from locale_registry import approved_locales
from site_template_render import e


def finalize_route(content, route, *, series, build_state, build_languages, site_origin):
    if 'rel="canonical"' not in content:
        canonical = site_origin + route
        content = content.replace(
            '</head>',
            '<link rel="canonical" href="' + e(canonical) + '"><meta property="og:url" content="' + e(canonical) + '"></head>',
            1,
        )

    for name, value in (
        ("og:title", re.search(r"<title>([^<]*)</title>", content, re.S)),
        ("og:description", re.search(r'<meta name="description" content="([^"]*)"', content)),
    ):
        if not value:
            continue
        tag = '<meta property="' + name + '" content="' + value.group(1) + '">'
        if re.search(r'<meta property="' + name + r'" content="[^"]*">', content):
            content = re.sub(
                r'<meta property="' + name + r'" content="[^"]*">',
                lambda _: tag,
                content,
                count=1,
            )
        else:
            content = content.replace("</head>", tag + "</head>", 1)

    if route == "/":
        page_title = re.search(r"<title>([^<]*)</title>", content, re.S)
        page_desc = re.search(r'<meta name="description" content="([^"]*)"', content)
        graph = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "Organization",
                    "@id": site_origin + "/#organization",
                    "name": "XUYI Bottles",
                    "legalName": "台州市旭一家居用品有限公司",
                    "url": site_origin + "/",
                    "address": {
                        "@type": "PostalAddress",
                        "addressLocality": "Taizhou",
                        "addressRegion": "Zhejiang",
                        "addressCountry": "CN",
                    },
                },
                {
                    "@type": "WebSite",
                    "@id": site_origin + "/#website",
                    "url": site_origin + "/",
                    "name": "XUYI Bottles",
                    "publisher": {"@id": site_origin + "/#organization"},
                    "inLanguage": [lang["code"] for lang in approved_locales(build_state)],
                },
                {
                    "@type": "WebPage",
                    "@id": site_origin + "/#webpage",
                    "url": site_origin + "/",
                    "name": html.unescape(page_title.group(1)) if page_title else "XUYI Bottles",
                    "description": html.unescape(page_desc.group(1)) if page_desc else "",
                    "inLanguage": "en",
                    "isPartOf": {"@id": site_origin + "/#website"},
                },
            ],
        }
        from organization_source_schema import enrich_organization

        graph["@graph"] = [enrich_organization(node) for node in graph["@graph"]]
        schema = '<script type="application/ld+json">' + json.dumps(
            graph, ensure_ascii=False, separators=(",", ":")
        ).replace("<", r"\u003c") + "</script>"
        content = content.replace("</head>", schema + "</head>", 1)

        content = content.replace("</head>", banner_tag(build_state) + "</head>", 1)
        slide = banner_slides(build_state)[0]
        heading = e(slide["title"]) + " <span>" + e(slide["highlight"]) + "</span>"
        content = re.sub(
            r'(<h1\b[^>]*\bid="hero-title"[^>]*>).*?(</h1>)',
            lambda m: m.group(1) + heading + m.group(2),
            content,
            count=1,
            flags=re.S,
        )
        content = re.sub(
            r'(<p\b[^>]*\bid="hero-description"[^>]*>).*?(</p>)',
            lambda m: m.group(1) + e(slide["description"]) + m.group(2),
            content,
            count=1,
            flags=re.S,
        )
        content = re.sub(
            r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*>).*?(</a>)',
            lambda m: m.group(1) + e(slide["cta"]) + m.group(2),
            content,
            count=1,
            flags=re.S,
        )
        content = re.sub(
            r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\balt=")[^"]+(")',
            lambda m: m.group(1) + e(slide["alt"]) + m.group(2),
            content,
            count=1,
        )
        content = re.sub(
            r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\bsrc=")[^"]+(")',
            lambda m: m.group(1) + e(slide["img"]) + m.group(2),
            content,
            count=1,
        )
        content = re.sub(
            r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*\bhref=")[^"]+(")',
            lambda m: m.group(1) + e(slide["link"]) + m.group(2),
            content,
            count=1,
        )

    from product_locale_seo import polish_product_head

    content = polish_product_head(content, "en", route)
    from image_alt_quality import polish_image_alt

    content = polish_image_alt(content, "en")
    from media_alt_render import apply_media_alts

    content = apply_media_alts(content, build_state, "en")

    if route.startswith("/products/") and route != "/products/":
        from scripts.catalog_seo import pre_render_verified_meta

        row = next((v for v in series.values() if v["slug"] == route.strip("/").split("/")[-1]), None)
        if row:
            content = pre_render_verified_meta(content, "en", row, build_state)
            from product_reviews_source import at_product_source

            content = at_product_source(content, row["model"], "en", build_state)

        from product_share_source import add_social_head

        product = next((x for x in series.values() if x["slug"] == route.split("/")[2]), None)
        if product:
            content = add_social_head(content, product)

    from search_intent_roles import render_search_intent

    content = render_search_intent(content, route, "en")
    from product_share_source import add_kids_collection_preview

    content = add_kids_collection_preview(content, route)
    from responsive_image_render import enhance_source_markup

    content = enhance_source_markup(content)

    from site_route_enrichment import apply_route_enrichments

    return apply_route_enrichments(
        content,
        route,
        build_state=build_state,
        build_languages=build_languages,
        series=series,
    )

