"""Homepage-only localized body and banner transforms."""

from __future__ import annotations

import html
import re

from home_banner_config import for_locale as banner_slides
from home_banner_config import tag as banner_tag


def apply_home_route(
    body: str,
    prefix: str,
    *,
    data: dict,
    locale: str,
    routes_by_locale: dict,
    context,
) -> tuple[str, str]:
    """Apply the reviewed homepage visual, banner and geometry contract."""

    from home_intro_source_photo import reviewed_home_intro_photo
    from home_source_image_geometry import source_image_geometry
    from home_variant_badges import repair_home_badges, repair_localized_home_photo_labels

    body = repair_home_badges(body, locale)
    body = repair_localized_home_photo_labels(body, locale)
    from media_quality_guard import upgrade_home_visual

    body = upgrade_home_visual(body, locale)
    body = reviewed_home_intro_photo(body)
    prefix, count = re.subn(
        r'<script type="application/json" id="xuyi-home-banners">[^<]*</script>',
        lambda _: banner_tag(data, locale, routes_by_locale[locale]),
        prefix,
        count=1,
    )
    if count != 1:
        raise RuntimeError("Localized homepage must have exactly one banner configuration")
    slide = banner_slides(data, locale, routes_by_locale[locale])[0]
    heading = html.escape(slide["title"]) + " <span>" + html.escape(slide["highlight"]) + "</span>"
    body = re.sub(
        r'(<h1\b[^>]*\bid="hero-title"[^>]*>).*?(</h1>)',
        lambda match: match.group(1) + heading + match.group(2),
        body,
        count=1,
        flags=re.S,
    )
    body = re.sub(
        r'(<p\b[^>]*\bid="hero-description"[^>]*>).*?(</p>)',
        lambda match: match.group(1) + html.escape(slide["description"]) + match.group(2),
        body,
        count=1,
        flags=re.S,
    )
    body = re.sub(
        r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*>).*?(</a>)',
        lambda match: match.group(1) + html.escape(slide["cta"]) + match.group(2),
        body,
        count=1,
        flags=re.S,
    )
    body = re.sub(
        r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\balt=")[^"]+(")',
        lambda match: match.group(1) + html.escape(slide["alt"]) + match.group(2),
        body,
        count=1,
    )
    body = re.sub(
        r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\bsrc=")[^"]+(")',
        lambda match: match.group(1) + html.escape(slide["img"]) + match.group(2),
        body,
        count=1,
    )
    body = re.sub(
        r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*\bhref=")[^"]+(")',
        lambda match: match.group(1) + html.escape(slide["link"]) + match.group(2),
        body,
        count=1,
    )
    return source_image_geometry(body, "/", locale), prefix

