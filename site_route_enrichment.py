"""Ordered source enrichments used by the English final document boundary.

Historical rule files remain available for audit and compatibility, but the
route renderer now has one explicit owner and one order for their application.
This is a source-stage transform; it never edits ``dist`` after a page write.
"""


def apply_route_enrichments(content, route, *, build_state, build_languages):
    if route.startswith("/products/") and route != "/products/":
        from product_seo_d1_source import apply_d1_product_seo

        content = apply_d1_product_seo(content, route.strip("/").split("/")[-1], "en", build_state)

    from scripts.enrichment_editorial_images import apply_to_document as editorial_images
    from scripts.enrichment_lowres_images import apply_to_document as lowres_images
    from scripts.enrichment_sports_category import apply_to_document as sports_category
    from scripts.enrichment_category_cards import apply_to_document as category_cards
    from scripts.enrichment_shaker_hd import apply_to_document as shaker_images
    from scripts.polish_priority_seo import apply_to_document as priority_seo
    from scripts.enrichment_buyer_seo import apply_to_document as curated_buyer_seo
    from scripts.buyer_journey_internal_links import apply_to_document as buyer_journey_links

    ordered_rules = (
        ("editorial-images", editorial_images),
        ("lowres-images", lowres_images),
        ("sports-category", sports_category),
        ("category-cards", category_cards),
        ("shaker-images", shaker_images),
        ("priority-seo", priority_seo),
        ("curated-buyer-seo", curated_buyer_seo),
    )
    for _rule_id, transform in ordered_rules:
        content = transform(content, route, "en")

    content, _ = buyer_journey_links(content, route, "en")

    from responsive_image_render import promote_primary_blog_image

    if route.startswith("/blog/") and route != "/blog/":
        content = promote_primary_blog_image(content)

    from responsive_image_render import enhance_source_markup

    content = enhance_source_markup(content, include_legacy=True)
    from seo_structured_components import add_at_render

    content = add_at_render(content, route, "en")
    from scripts.contextual_share_metadata import apply_to_document as contextual_share_preview

    content, _ = contextual_share_preview(content, route, "en")
    from scripts.verified_trust_technical_seo import add_at_render as trust_technical_seo

    content = trust_technical_seo(content, route, "en")
    # Product hreflang is finalized only after the locale renderer has proved
    # which reviewed product routes were actually written.  The source build
    # must not claim every configured language for an English-only product.
    return content
