"""Model-detail transforms for English product routes."""

import collections


def render_product(main: str, route: str, *, body_overrides: dict[str, str], series, catalog=None) -> str:
    if not route.startswith("/products/") or route == "/products/":
        return main
    product = next((obj for obj in series.values() if "/products/" + obj["slug"] + "/" == route), None)
    if product is None:
        raise ValueError("No material source for product route: " + route)
    from product_editorial_registry import inject_materials

    if not body_overrides.get(route):
        from product_editorial_registry import verified_sku_sections

        main = verified_sku_sections(main, product, "en", series)
    main = inject_materials(main, product, "en", route, catalog=catalog)
    from product_source_identity import source_product_identity

    if not body_overrides.get(route):
        main = source_product_identity(
            main,
            product,
            "en",
            collections.Counter(x["images"][0] for x in series.values()),
            allow_unbaselined=bool(product.get("sourceDocument") and product.get("manualNew")),
        )
    from product_editorial_registry import editor_intro
    from g_series_material_options import render_g_material_options

    main = editor_intro(main, product, "en")
    return main + render_g_material_options(route, "en", main)



