#!/usr/bin/env python3

"""Write localized D1 routes.

This is deliberately a small orchestration boundary. Source/body rules live
in ``locale_route_body.py``; final metadata, schema, media and hreflang rules
live in ``locale_route_document.py``. The loop owns only snapshot iteration,
template splitting and the write-back contract.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from locale_build_context import LOCALIZED_DATE_LABELS, LocaleRenderContext
from locale_route_body import prepare_localized_route
from scripts.locale_route_document import render_document

# Compatibility import surface for existing maintenance tools.
BLOG_DATE_LABELS = LOCALIZED_DATE_LABELS


def render_localized_routes(
    data,
    languages,
    ready,
    live,
    translated,
    blog_order,
    blog_sources,
    source_generated_routes,
    routes_by_locale,
    *,
    context=None,
):
    """Render every approved D1 translation without creating new data."""

    context = context or LocaleRenderContext.from_snapshot(data)
    created = 0

    for (route, locale), fields in translated.items():
        original_path = (
            context.dist / route.lstrip("/") / "index.html"
            if route != "/"
            else context.dist / "index.html"
        )
        original = original_path.read_text(encoding="utf-8")
        if '<main id="main-content">' not in original:
            continue
        prefix, remainder = original.split('<main id="main-content">', 1)
        _, suffix = remainder.split("</main>", 1)

        fields, prefix, body = prepare_localized_route(
            data=data,
            route=route,
            locale=locale,
            fields=fields,
            translated=translated,
            blog_order=blog_order,
            blog_sources=blog_sources,
            source_generated_routes=source_generated_routes,
            routes_by_locale=routes_by_locale,
            live=live,
            languages=languages,
            original=original,
            prefix=prefix,
            context=context,
        )

        text = render_document(
            prefix=prefix,
            suffix=suffix,
            body=body,
            fields=fields,
            route=route,
            locale=locale,
            languages=languages,
            data=data,
            live=live,
            ui=live[locale].get("uiText", {}),
            routes_by_locale=routes_by_locale,
            blog_sources=blog_sources,
            blog_order=blog_order,
            context=context,
        )
        localized = "/".join(
            [part for part in (live[locale]["pathPrefix"], route.strip("/")) if part]
        )
        localized = "/" + localized + "/"
        if route == "/":
            localized = "/" + live[locale]["pathPrefix"] + "/" if live[locale]["pathPrefix"] else "/"
        destination = context.dist / localized.lstrip("/") / "index.html"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")

        if route.startswith("/products/") and route != "/products/":
            translated[(route, locale)] = {**fields, "mainHtml": body}
        created += 1

    return translated, created
