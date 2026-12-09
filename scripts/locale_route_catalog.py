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

    from factory_catalog_locales import catalog_cards as factory_catalog_cards

    body = dedupe_catalog_cards(body)
    if context.catalog.CATALOG_SOURCE != "d1":
        # Offline migration/test-only branch. Production D1 builds fail closed.
        body = context.catalog.gallery_catalog_cards(body, locale, route)
        body = context.catalog.lo_catalog_cards(body, locale, route)
    body = factory_catalog_cards(
        body, locale, route, routes_by_locale[locale],
        series=context.catalog.SERIES, catalog=context.catalog,
    )
    if route == "/collections/plastic-shaker-bottles/":
        from shaker_category_editorial import localize_source_guides, replace_links_block

        body = localize_source_guides(body, locale)
        body = replace_links_block(body, locale, context.catalog)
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


