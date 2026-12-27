"""Shared rendered Blog HTML contract for reviewed batches."""
from __future__ import annotations

import html as html_lib
import re
from typing import Iterable

_SECTION_RE = re.compile(
    r'<section\b[^>]*class=["\'][^"\']*\bblog-section\b[^"\']*["\'][^>]*>.*?</section>',
    re.IGNORECASE | re.DOTALL,
)
_RELATED_RE = re.compile(
    r'<section\b[^>]*class=["\'][^"\']*\bblog-related\b[^"\']*["\'][^>]*>.*?</section>',
    re.IGNORECASE | re.DOTALL,
)
_H2_RE = re.compile(r"<h2\b[^>]*>(.*?)</h2>", re.IGNORECASE | re.DOTALL)
_P_RE = re.compile(r"<p\b[^>]*>(.*?)</p>", re.IGNORECASE | re.DOTALL)
_HREF_RE = re.compile(r"<a\b[^>]*\bhref=[\"']([^\"']+)[\"']", re.IGNORECASE)

# These are source-locale fallbacks.  A reviewed non-English batch must supply
# its own UI copy instead of letting a missing locale value leak into HTML.
_ENGLISH_DEFAULT_UI_TEXT = (
    "Buyer decision criteria, not XUYI certification, published MOQ or guaranteed delivery times. Verify the exact model and market requirements.",
    "Need a quote for a specific model?",
    "Send the model, expected order quantity, customization and destination market so the sourcing team can review the confirmed scope.",
    "Request a Plastic Bottle Quote →",
)


def _visible_text(value: str) -> str:
    value = re.sub(
        r'<span\b[^>]*class=["\'][^"\']*\bblog-editorial__product-note\b[^"\']*["\'][^>]*>.*?</span>',
        "",
        value or "",
        flags=re.IGNORECASE | re.DOTALL,
    )
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html_lib.unescape(value)).strip()


def validate_blog_html_contract(
    html: str,
    *,
    slug: str,
    locale: str,
    locale_prefix: str,
    expected_related_slugs: Iterable[str],
) -> dict[str, int]:
    """Reject empty visible sections, wrong related hrefs, and English UI leakage."""
    sections = _SECTION_RE.findall(html or "")
    if len(sections) != 7:
        raise ValueError(f"{slug} {locale} must render exactly 7 blog sections")
    for index, section in enumerate(sections, 1):
        heading = _H2_RE.search(section)
        paragraphs = _P_RE.findall(section)
        if not heading or not _visible_text(heading.group(1)):
            raise ValueError(f"{slug} {locale} section {index} has an empty H2")
        if not any(_visible_text(paragraph) for paragraph in paragraphs):
            raise ValueError(f"{slug} {locale} section {index} has an empty main paragraph")

    related = _RELATED_RE.search(html or "")
    hrefs = [
        href for href in (_HREF_RE.findall(related.group(0)) if related else [])
        if "/blog/" in href
    ]
    expected_prefix = (locale_prefix or "").rstrip("/")
    expected = [
        expected_prefix + "/blog/" + str(related_slug).strip("/") + "/"
        for related_slug in expected_related_slugs
    ]
    if len(hrefs) != 3 or len(set(hrefs)) != 3 or hrefs != expected:
        raise ValueError(
            f"{slug} {locale} related href contract failed: expected {expected}, got {hrefs}"
        )
    if locale != "en":
        leaked = [text for text in _ENGLISH_DEFAULT_UI_TEXT if text in (html or "")]
        if leaked:
            raise ValueError(
                f"{slug} {locale} contains English default UI text: {leaked[0]}"
            )
        if "Practical next step:" in (html or ""):
            raise ValueError(f"{slug} {locale} contains English practical-step UI text")
    return {"sections": len(sections), "related": len(hrefs)}

