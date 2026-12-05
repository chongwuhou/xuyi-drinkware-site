"""Product listing and collection transforms for English routes."""

from site_route_shared import dedupe_catalog_cards


def render_catalog(main: str, route: str) -> str:
    if route != "/products/" and not route.startswith("/collections/"):
        return main
    main = dedupe_catalog_cards(main)
    from catalog_repository import CATALOG_SOURCE

    if CATALOG_SOURCE != "d1":
        from catalog_repository import gallery_catalog_cards, lo_catalog_cards

        main = gallery_catalog_cards(main, "en", route)
        main = lo_catalog_cards(main, "en", route)
    from factory_catalog_locales import _page_grid_bounds, catalog_cards

    if _page_grid_bounds(main) is not None:
        main = catalog_cards(main, "en", route)
    return main


