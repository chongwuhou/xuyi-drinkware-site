"""Ordered source enrichments used by the English final document boundary.

Historical rule files remain available for audit and compatibility, but the
route renderer now has one explicit owner and one order for their application.
This is a source-stage transform; it never edits ``dist`` after a page write.
"""


def apply_route_enrichments(content, route, *, build_state, build_languages, series):
    if route.startswith("/products/") and route != "/products/":
        from product_seo_d1_source import apply_d1_product_seo

        content = apply_d1_product_seo(content, route.strip("/").split("/")[-1], "en", build_state, series)

    from document_rule_registry import apply_english_buyer_links, apply_english_rules
    content = apply_english_rules(content, route, "en")
    content = apply_english_buyer_links(content, route, "en")

    from responsive_image_render import promote_primary_blog_image

    if route.startswith("/blog/") and route != "/blog/":
        content = promote_primary_blog_image(content)

    from responsive_image_render import enhance_source_markup

    content = enhance_source_markup(content, include_legacy=True)
    from seo_structured_components import add_at_render

    content = add_at_render(content, route, "en", series)
    from scripts.contextual_share_metadata import apply_to_document as contextual_share_preview

    content, _ = contextual_share_preview(content, route, "en")
    from scripts.verified_trust_technical_seo import add_at_render as trust_technical_seo

    content = trust_technical_seo(content, route, "en")
    # Product hreflang is finalized only after the locale renderer has proved
    # which reviewed product routes were actually written. The source build
    # must not claim every configured language for an English-only product.
    return content


