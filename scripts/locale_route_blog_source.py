"""D1 Blog source preparation for localized routes.

This module is the only locale source stage that knows Blog cover selection,
index ordering and related-card repair. It returns in-memory fields only.
"""

from __future__ import annotations

from locale_content_stages import (
    _localized_blog_card,
    repair_blog_related_routes,
    sort_localized_blog_index,
)


def prepare_blog_source_fields(
    route: str,
    locale: str,
    fields: dict,
    translated: dict,
    blog_order: list[str],
    blog_sources: dict,
) -> dict:
    """Prepare D1-backed Blog fields before the route body stage."""

    if not route.startswith("/blog/"):
        return fields

    from blog_media_source import blog_cover_from_cms_source

    slug = route.strip("/").split("/")[-1]
    fields = {
        **fields,
        "mainHtml": blog_cover_from_cms_source(
            fields["mainHtml"],
            route,
            locale,
            post=blog_sources.get(slug),
            posts=blog_sources,
        ),
    }

    if route == "/blog/":
        from blog_listing_layout import single_blog_index_heading

        fields = {
            **fields,
            "mainHtml": single_blog_index_heading(fields["mainHtml"], locale),
        }
        fallback_cards = {
            slug: _localized_blog_card(
                slug,
                locale,
                translated.get(("/blog/" + slug + "/", locale), {}),
                blog_sources.get(slug, {}),
            )
            for slug in blog_order
        }
        fields = {
            **fields,
            "mainHtml": sort_localized_blog_index(
                fields["mainHtml"], blog_order, fallback_cards
            ),
        }

    return fields

