"""Small, non-domain-specific localized page transforms."""

from __future__ import annotations

import os

from locale_metadata_stages import localized_contact_body


def prepare_special_route_body(body: str, *, route: str, locale: str, original: str) -> str:
    """Apply page-level source enrichments outside Blog/catalog/product."""

    # Bootstrap only: the old Pages revision may expose a localized About
    # body without the reviewed structural wrapper. Render the reviewed source
    # for this one build so the new migration endpoint can be deployed and
    # conditionally repair D1. This flag is never set for normal builds, and a
    # valid owner-edited body is left untouched.
    if (
        route == "/about/"
        and locale != "en"
        and os.environ.get("XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING") == "true"
        and body.count('id="xuyi-about-company"') != 1
    ):
        from about_company_page import render as render_about

        body = render_about(locale)

    if route == "/contact/":
        body = localized_contact_body(original, body, locale)
    if route == "/":
        from home_bpa_source import add_home_bpa_note

        if (
            locale != "en"
            and os.environ.get("XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING") == "true"
        ):
            from home_bpa_source import dedupe_home_bpa_note

            body = dedupe_home_bpa_note(body)

        body = add_home_bpa_note(body, locale)
    if route == "/why-us/":
        from why_us_source import augment as why_us_buyer_evidence

        body = why_us_buyer_evidence(body, locale)
    if route.startswith("/applications/") or route.startswith("/features/"):
        from curated_application_feature_answers import render_buyer_evidence

        body += render_buyer_evidence(route, locale, body)
    return body


