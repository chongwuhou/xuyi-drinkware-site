"""Small, non-domain-specific localized page transforms."""

from __future__ import annotations

from locale_metadata_stages import localized_contact_body


def prepare_special_route_body(body: str, *, route: str, locale: str, original: str) -> str:
    """Apply page-level source enrichments outside Blog/catalog/product."""

    if route == "/contact/":
        body = localized_contact_body(original, body, locale)
    if route == "/":
        from home_bpa_source import add_home_bpa_note

        body = add_home_bpa_note(body, locale)
    if route == "/why-us/":
        from why_us_source import augment as why_us_buyer_evidence

        body = why_us_buyer_evidence(body, locale)
    if route.startswith("/applications/") or route.startswith("/features/"):
        from curated_application_feature_answers import render_buyer_evidence

        body += render_buyer_evidence(route, locale, body)
    return body

