"""Ordered registry for reviewed document enrichments.

Rules remain small, source-reviewed transforms. Their historical filenames are
not part of the route pipeline contract; this registry is the only formal
renderer entry for the shared visual and buyer-SEO rule chain.
"""


def apply_english_rules(content, route, locale="en"):
    from scripts.enrichment_editorial_images import apply_to_document as editorial_images
    from scripts.enrichment_lowres_images import apply_to_document as lowres_images
    from scripts.enrichment_sports_category import apply_to_document as sports_category
    from scripts.enrichment_category_cards import apply_to_document as category_cards
    from scripts.enrichment_shaker_hd import apply_to_document as shaker_images
    from scripts.polish_priority_seo import apply_to_document as priority_seo
    from scripts.enrichment_buyer_seo import apply_to_document as buyer_seo

    for transform in (editorial_images, lowres_images, sports_category, category_cards, shaker_images, priority_seo, buyer_seo):
        content = transform(content, route, locale)
    return content


def apply_localized_visual_rules(content, route, locale):
    from scripts.enrichment_editorial_images import apply_to_document as editorial_images
    from scripts.enrichment_lowres_images import apply_to_document as lowres_images
    from scripts.enrichment_sports_category import apply_to_document as sports_category
    from scripts.enrichment_category_cards import apply_to_document as category_cards
    from scripts.enrichment_shaker_hd import apply_to_document as shaker_images

    for transform in (editorial_images, lowres_images, sports_category, category_cards, shaker_images):
        content = transform(content, route, locale)
    return content


def apply_localized_buyer_rules(content, route, locale):
    from scripts.polish_priority_seo import apply_to_document as priority_seo
    from scripts.enrichment_buyer_seo import apply_to_document as buyer_seo
    from scripts.buyer_journey_internal_links import apply_to_document as buyer_links

    content = priority_seo(content, route, locale)
    content = buyer_seo(content, route, locale)
    return buyer_links(content, route, locale)


def apply_english_buyer_links(content, route, locale="en"):
    from scripts.buyer_journey_internal_links import apply_to_document as buyer_links

    return buyer_links(content, route, locale)[0]


__all__ = ["apply_english_rules", "apply_localized_visual_rules", "apply_localized_buyer_rules", "apply_english_buyer_links"]

