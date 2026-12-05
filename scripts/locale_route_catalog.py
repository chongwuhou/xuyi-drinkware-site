"""Catalog/listing transforms for localized routes."""

from __future__ import annotations

from locale_content_stages import dedupe_catalog_cards


def prepare_catalog_route_body(
    body: str,
    *,
    route: str,
    locale: str,
    live: dict,
    routes_by_locale: dict,
    context,
) -> str:
    """Apply collection cards and crawlable pagination to a catalog route."""

    if route != "/products/" and not route.startswith("/collections/"):
        return body

    from catalog_repository import CATALOG_SOURCE
    from factory_catalog_locales import catalog_cards as factory_catalog_cards

    body = dedupe_catalog_cards(body)
    if CATALOG_SOURCE != "d1":
        # Offline migration/test-only branch. Production D1 builds fail closed.
        from catalog_repository import gallery_catalog_cards, lo_catalog_cards

        body = gallery_catalog_cards(body, locale, route)
        body = lo_catalog_cards(body, locale, route)
    body = factory_catalog_cards(body, locale, route, routes_by_locale[locale])
    body = dedupe_catalog_cards(body)

    from catalog_crawlable_pagination import (
        upgrade_localized_catalog_navigation,
        upgrade_localized_cms,
    )

    if route == "/products/":
        body = upgrade_localized_cms(body)
    return upgrade_localized_catalog_navigation(
        body,
        locale,
        live[locale].get("pathPrefix", locale),
        context.ui_translations.get(locale, {}),
        route,
    )

