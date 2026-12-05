"""Finalize a localized release after all locale pages have been rendered."""

import html
import json
import re
from pathlib import Path

from product_image_sitemap import xml_image_for_product
from sitemap_modification import fallback_lastmods, review_change_dates, source_lastmod


def _apply_product_alternates(markup, route, locale, languages, available_locales):
    """Apply only the product locales whose pages passed the render gate."""

    from scripts.product_hreflang import apply_to_document

    return apply_to_document(
        markup,
        route,
        locale,
        languages,
        available_locales,
    )


def finalize_locale_release(dist, origin, ready, live, translated, created):
    """Add only real alternates, sitemap URLs and the output locale manifest."""

    dist = Path(dist)
    alternates = {}
    for route, locale in translated:
        prefix = live[locale]["pathPrefix"]
        destination = dist / prefix / route.lstrip("/") / "index.html"
        if destination.is_file():
            alternates.setdefault(route, []).append((locale, "/" + prefix + route))

    for route, aliases in alternates.items():
        if route.startswith("/products/"):
            available = {"en", *(locale for locale, _ in aliases)}
            links = [
                (dist / route.lstrip("/") / "index.html", route, "en"),
                *[
                    (dist / url.lstrip("/") / "index.html", url, locale)
                    for locale, url in aliases
                ],
            ]
            for link, url, locale in links:
                if not link.is_file():
                    raise RuntimeError("Product alternate destination missing: " + url)
                content = link.read_text(encoding="utf-8")
                content = _apply_product_alternates(
                    content, url, locale, ready, available
                )
                link.write_text(content, encoding="utf-8")
            continue
        source = dist / route.lstrip("/") / "index.html" if route != "/" else dist / "index.html"
        for link in [source] + [dist / url.lstrip("/") / "index.html" for _, url in aliases]:
            content = link.read_text(encoding="utf-8")
            tags = ['<link rel="alternate" hreflang="en" href="' + origin + route + '">']
            tags.extend(
                '<link rel="alternate" hreflang="' + locale + '" href="' + origin + url + '">'
                for locale, url in sorted(aliases)
            )
            tags.append('<link rel="alternate" hreflang="x-default" href="' + origin + route + '">')
            link.write_text(content.replace("</head>", "".join(tags) + "</head>", 1), encoding="utf-8")

    english_xml = (dist / "sitemap.xml").read_text(encoding="utf-8")
    published_prefixes = {"/" + entry["pathPrefix"] + "/" for entry in ready if entry["pathPrefix"]}
    english_urls = [
        route for route in re.findall(r"<loc>" + re.escape(origin) + r"(/[^<]*)</loc>", english_xml)
        if not any(route.startswith(prefix) for prefix in published_prefixes)
    ]
    fallback = fallback_lastmods(english_urls + list(alternates))
    for route in english_urls:
        if route in alternates:
            continue
        source = dist / route.lstrip("/") / "index.html" if route != "/" else dist / "index.html"
        if not source.is_file():
            raise RuntimeError("English sitemap URL has no page: " + route)
        content = source.read_text(encoding="utf-8")
        tags = (
            '<link rel="alternate" hreflang="en" href="' + origin + route + '">'
            '<link rel="alternate" hreflang="x-default" href="' + origin + route + '">'
        )
        if "<link rel=\"alternate\" hreflang=" in content:
            if content.count(tags) == 1:
                continue
            raise RuntimeError("Stale alternates on English-only route: " + route)
        source.write_text(content.replace("</head>", tags + "</head>", 1), encoding="utf-8")

    sitemap = dist / "sitemap.xml"
    if alternates and sitemap.is_file():
        xml = sitemap.read_text(encoding="utf-8")
        added = []
        from build_context import BUILD_STATE
        from catalog_repository import SERIES

        reviewed_date_changes = review_change_dates(SERIES, BUILD_STATE.get("productReviews", []))
        for route, aliases in sorted(alternates.items()):
            for locale, url in sorted(aliases):
                absolute = origin + url
                if "<loc>" + html.escape(absolute) + "</loc>" in xml:
                    continue
                modified = source_lastmod(
                    url,
                    locale,
                    translated.get((route, locale), {}),
                    review_dates=reviewed_date_changes,
                )
                modified = modified or fallback.get(re.sub(r"^/(?:es|pt|ru|tr)(?=/)","",url))
                owner_body = translated.get((route, locale), {}).get("mainHtml")
                image_xml = xml_image_for_product(route, SERIES, owner_body, origin)
                added.append(
                    " <url><loc>" + html.escape(absolute) + "</loc>"
                    + ("<lastmod>" + modified + "</lastmod>" if modified else "")
                    + image_xml
                    + "</url>"
                )
        if added:
            if "</urlset>" not in xml:
                raise RuntimeError("Invalid XUYI sitemap: no urlset closing tag")
            sitemap.write_text(xml.replace("</urlset>", "\n".join(added) + "\n</urlset>", 1), encoding="utf-8")

    manifest = {
        "schemaVersion": 1,
        "site": "xuyi-drinkware-site",
        "sourceLocale": "en",
        "defaultLocale": "en",
        "origin": origin,
        "locales": ready,
        "routes": {
            language["code"]: sorted(
                "/" + file.relative_to(dist / (language["pathPrefix"] or ".")).as_posix().removesuffix("index.html")
                for file in (dist / (language["pathPrefix"] or ".")).rglob("index.html")
                if (
                    language["code"] != "en"
                    or file.relative_to(dist).parts[0]
                    not in {entry["pathPrefix"] for entry in ready if entry["code"] != "en"} | {"admin"}
                )
            )
            for language in ready
        },
    }
    (dist / "locale-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("XUYI_REVIEWED_LOCALIZED_PAGES", created, "LANGUAGES", sorted(live), "ALTERNATE_SETS", len(alternates))

