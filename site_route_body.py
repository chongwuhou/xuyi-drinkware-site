"""Dispatch English route bodies to five substantive route-family owners."""

from build_context import BuildContext
from site_route_shared import append_global_editorial, apply_body_override, dedupe_catalog_cards, split_main


def render_route_body(*, content, route, body_overrides, page_overrides, series, context: BuildContext, catalog=None):
    parts = split_main(content)
    if not parts:
        return content
    start, marker, main, end = parts
    main = apply_body_override(main, route, body_overrides)

    if route == "/":
        from site_route_home import render_home, restore_customer_logos

        main = render_home(main, route)
        main = restore_customer_logos(main)
    elif route == "/blog/" or route.startswith("/blog/"):
        from site_route_blog import render_blog

        main = render_blog(main, route, context=context)
    elif route == "/products/" or route.startswith("/collections/"):
        from site_route_catalog import render_catalog

        main = render_catalog(main, route, catalog=catalog)
    elif route.startswith("/products/"):
        from site_route_product import render_product

        main = render_product(main, route, body_overrides=body_overrides, series=series)
    else:
        from site_route_static import render_static

        main = render_static(main, route, body_overrides=body_overrides)

    main = append_global_editorial(main, route, catalog)
    from scripts.catalog_enrichment import enrich_catalog_body, source_body_enrichment

    main = enrich_catalog_body(main, "en", series)
    if route.startswith("/products/") and route != "/products/":
        product = next(
            (obj for obj in series.values() if obj.get("slug") == route.strip("/").split("/")[-1]),
            None,
        )
        if product:
            main = source_body_enrichment(main, "en", product)

    family = (
        "home"
        if route == "/"
        else "listing"
        if route == "/products/" or route.startswith("/collections/")
        else "content"
        if route.startswith(("/products/", "/blog/"))
        else "static"
    )
    from site_template_render import render_template

    return start + marker + render_template(family, CONTENT=main) + "</main>" + end


