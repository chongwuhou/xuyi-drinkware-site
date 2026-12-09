"""Homepage-only English route transforms."""


def render_home(main: str, route: str) -> str:
    if route != "/":
        return main
    from media_quality_guard import upgrade_home_visual
    from home_bpa_source import add_home_bpa_note
    from home_intro_source_photo import reviewed_home_intro_photo
    from home_source_image_geometry import source_image_geometry
    from home_variant_badges import repair_home_badges, repair_legacy_home_photo_labels

    main = repair_home_badges(main, "en")
    main = repair_legacy_home_photo_labels(main)

    main = upgrade_home_visual(main, "en")
    main = add_home_bpa_note(main, "en")
    main = reviewed_home_intro_photo(main)
    return source_image_geometry(main, route, "en")


def restore_customer_logos(main: str) -> str:
    if 'id="customer-brands"' in main:
        return main
    from home_enhancements import customer_logo_section

    logos = customer_logo_section()
    if not logos:
        raise ValueError("XUYI homepage customer-logo section has no complete assets")
    marker = '<section class="news-section"'
    if marker not in main:
        raise ValueError("XUYI homepage missing the news section insertion point")
    return main.replace(marker, logos + marker, 1)


