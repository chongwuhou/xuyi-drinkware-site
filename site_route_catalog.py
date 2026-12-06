"""Product listing and collection transforms for English routes."""

from site_route_shared import dedupe_catalog_cards


def render_catalog(main: str, route: str, *, catalog=None) -> str:
    if route != "/products/" and not route.startswith("/collections/"):
        return main
    main = dedupe_catalog_cards(main)
    if catalog is None:
        from catalog_repository import compatibility_catalog
        catalog = compatibility_catalog()

    if catalog.CATALOG_SOURCE != "d1":
        main = catalog.gallery_catalog_cards(main, "en", route)
        main = catalog.lo_catalog_cards(main, "en", route)
    from factory_catalog_locales import _page_grid_bounds, catalog_cards

    if _page_grid_bounds(main) is not None:
        main = catalog_cards(main, "en", route)
    return main



