"""Shared rendered Blog HTML contract for reviewed batches."""
from __future__ import annotations

import html as html_lib
import json
import re
from pathlib import Path
from typing import Iterable

from urllib.parse import urlparse

_SECTION_RE = re.compile(
    r'<section\b[^>]*class=["\'][^"\']*\bblog-section\b[^"\']*["\'][^>]*>.*?</section>',
    re.IGNORECASE | re.DOTALL,
)
_RELATED_RE = re.compile(
    r'<section\b[^>]*class=["\'][^"\']*\bblog-related\b[^"\']*["\'][^>]*>.*?</section>',
    re.IGNORECASE | re.DOTALL,
)
_RELATED_ITEM_RE = re.compile(
    r'<article\b[^>]*class=["\'][^"\']*\bblog-related__item\b[^"\']*["\'][^>]*>.*?</article>',
    re.IGNORECASE | re.DOTALL,
)
_H2_RE = re.compile(r"<h2\b[^>]*>(.*?)</h2>", re.IGNORECASE | re.DOTALL)
_P_RE = re.compile(r"<p\b[^>]*>(.*?)</p>", re.IGNORECASE | re.DOTALL)
_HREF_RE = re.compile(r"<a\b[^>]*\bhref=[\"']([^\"']+)[\"']", re.IGNORECASE)
_SCRIPT_JSON_RE = re.compile(
    r"<script\b[^>]*type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>",
    re.IGNORECASE | re.DOTALL,
)
_DETAILS_RE = re.compile(r"<details\b[^>]*>(.*?)</details>", re.IGNORECASE | re.DOTALL)
_SUMMARY_RE = re.compile(r"<summary\b[^>]*>(.*?)</summary>", re.IGNORECASE | re.DOTALL)

_CANONICAL_SOURCE_CONTRACT = (
    Path(__file__).resolve().parents[1] / "contracts" / "blog-primary-reference-origins.json"
)
try:
    _CANONICAL_SOURCE_ORIGINS = tuple(
        str(item).rstrip("/") + "/"
        for item in json.loads(_CANONICAL_SOURCE_CONTRACT.read_text(encoding="utf-8")).get(
            "httpsOrigins", []
        )
        if str(item).startswith("https://")
    )
except (OSError, json.JSONDecodeError, TypeError):
    _CANONICAL_SOURCE_ORIGINS = ()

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


def _normalized_visible_text(value: str) -> str:
    return re.sub(r"[\s.!?。！？:：]+", " ", _visible_text(value)).strip().casefold()


def extract_faq_pairs(html: str) -> list[tuple[str, str]]:
    """Return visible Blog FAQ pairs in DOM order."""
    match = re.search(
        r'''<section\b[^>]*class=["'][^"']*\bblog-faq\b[^"']*["'][^>]*>(.*?)</section>''',
        html or "",
        re.IGNORECASE | re.DOTALL,
    )
    if not match:
        return []
    pairs = []
    for detail in _DETAILS_RE.findall(match.group(1)):
        question = _SUMMARY_RE.search(detail)
        answers = _P_RE.findall(detail)
        if question and answers:
            pairs.append((_visible_text(question.group(1)), _visible_text(" ".join(answers))))
    return pairs


def extract_checklist_items(html: str) -> list[str]:
    """Return visible buyer checklist items in DOM order."""
    match = re.search(
        r'''<section\b[^>]*class=["'][^"']*\bblog-checklist\b[^"']*["'][^>]*>(.*?)</section>''',
        html or "",
        re.IGNORECASE | re.DOTALL,
    )
    if not match:
        return []
    return [
        _visible_text(item)
        for item in re.findall(r"<li\b[^>]*>(.*?)</li>", match.group(1), re.IGNORECASE | re.DOTALL)
        if _visible_text(item)
    ]


def extract_schema_faq_pairs(html: str) -> list[tuple[str, str]]:
    """Return FAQPage Question/Answer pairs from JSON-LD."""
    for raw in _SCRIPT_JSON_RE.findall(html or ""):
        try:
            payload = json.loads(html_lib.unescape(raw))
        except json.JSONDecodeError:
            continue
        nodes = payload.get("@graph", []) if isinstance(payload, dict) else []
        if not nodes and isinstance(payload, dict):
            nodes = [payload]
        for node in nodes:
            if not isinstance(node, dict) or node.get("@type") != "FAQPage":
                continue
            entities = node.get("mainEntity") or []
            pairs = []
            for entity in entities:
                if not isinstance(entity, dict):
                    continue
                answer = entity.get("acceptedAnswer") or {}
                pairs.append(
                    (
                        _visible_text(str(entity.get("name") or "")),
                        _visible_text(str(answer.get("text") or "")),
                    )
                )
            return [pair for pair in pairs if pair[0] and pair[1]]
    return []


def _source_url_is_allowed(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.query or parsed.fragment:
        return False
    normalized = url.rstrip("/") + "/"
    return any(normalized.startswith(origin) for origin in _CANONICAL_SOURCE_ORIGINS)


def validate_blog_html_contract(
    html: str,
    *,
    slug: str,
    locale: str,
    locale_prefix: str,
    expected_related_slugs: Iterable[str],
    expected_primary_source_urls: Iterable[str] | None = None,
    expected_faq_pairs: Iterable[tuple[str, str]] | None = None,
    require_faq_schema: bool = True,
) -> dict[str, int]:
    """Reject empty sections, link/UI leakage, and reviewed source drift.

    New reviewed batches must pass the D1-reviewed primary-source URL set.
    Keeping this argument optional lets older unit fixtures migrate without
    weakening the publishing and live-verification call sites.
    """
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

    evidence_match = re.search(
        r'<section\b[^>]*class=["\'][^"\']*\bblog-evidence\b[^"\']*["\'][^>]*>.*?</section>',
        html or "",
        re.IGNORECASE | re.DOTALL,
    )
    if evidence_match:
        evidence_html = evidence_match.group(0)
        heading = _H2_RE.search(evidence_html)
        paragraphs = _P_RE.findall(evidence_html)
        if heading and paragraphs:
            heading_text = _normalized_visible_text(heading.group(1))
            insight_text = _normalized_visible_text(paragraphs[0])
            if heading_text and heading_text == insight_text:
                raise ValueError(
                    f"{slug} {locale} source heading repeats the first evidence conclusion"
                )
            eyebrow = re.search(
                r'<span\b[^>]*class=["\'][^"\']*\beyebrow\b[^"\']*["\'][^>]*>(.*?)</span>',
                evidence_html,
                re.IGNORECASE | re.DOTALL,
            )
            if eyebrow and heading_text == _normalized_visible_text(eyebrow.group(1)):
                raise ValueError(
                    f"{slug} {locale} source eyebrow repeats the H2"
                )

    related = _RELATED_RE.search(html or "")
    hrefs = []
    if related:
        related_items = _RELATED_ITEM_RE.findall(related.group(0))
        if related_items:
            # The full page also contains a "view all" /blog/ link.  Only
            # card links are reviewed related guides; do not count navigation.
            for item in related_items:
                item_hrefs = [href for href in _HREF_RE.findall(item) if "/blog/" in href]
                if len(item_hrefs) != 1:
                    raise ValueError(f"{slug} {locale} related card must contain exactly one Blog href")
                hrefs.append(item_hrefs[0])
        else:
            # Keep compatibility with the small legacy fixtures that model
            # related links as bare articles without the production class.
            hrefs = [href for href in _HREF_RE.findall(related.group(0)) if "/blog/" in href]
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
    if expected_primary_source_urls is not None:
        expected_sources = [str(url).strip() for url in expected_primary_source_urls if str(url).strip()]
        if len(expected_sources) != 3 or len(set(expected_sources)) != 3:
            raise ValueError(f"{slug} {locale} must provide exactly 3 unique reviewed source URLs")
        source_match = re.search(
            r'<section\b[^>]*id=["\']primary-sources["\'][^>]*>.*?</section>',
            html or "",
            re.IGNORECASE | re.DOTALL,
        )
        if not source_match:
            raise ValueError(f"{slug} {locale} primary-sources section is missing")
        source_urls = [
            href for href in _HREF_RE.findall(source_match.group(0))
            if href.startswith(("http://", "https://"))
        ]
        if source_urls != expected_sources:
            raise ValueError(
                f"{slug} {locale} primary source URLs differ from reviewed D1 evidence: "
                f"expected {expected_sources}, got {source_urls}"
            )
        if any(not _source_url_is_allowed(url) for url in source_urls):
            raise ValueError(
                f"{slug} {locale} primary source is outside the canonical allowlist"
            )
        visible_faq = extract_faq_pairs(html)
        if len(visible_faq) != 4:
            raise ValueError(f"{slug} {locale} visible FAQ contract failed")
        if expected_faq_pairs is not None:
            expected_faq = [
                (str(question).strip(), str(answer).strip())
                for question, answer in expected_faq_pairs
            ]
            if visible_faq != expected_faq:
                raise ValueError(f"{slug} {locale} visible FAQ differs from reviewed D1 FAQ")
        if require_faq_schema:
            schema_faq = extract_schema_faq_pairs(html)
            if len(schema_faq) != 4 or visible_faq != schema_faq:
                raise ValueError(f"{slug} {locale} visible FAQ and FAQPage JSON-LD differ")
        faq_match = re.search(
            r'<section\b[^>]*class=["\'][^"\']*\bblog-faq\b[^"\']*["\'][^>]*>.*?</section>',
            html or "",
            re.IGNORECASE | re.DOTALL,
        )
        faq_details = len(re.findall(r'<details\b', faq_match.group(0), re.IGNORECASE)) if faq_match else 0
        schema_questions = len(re.findall(r'["\']@type["\']\s*:\s*["\']Question["\']', html or "", re.IGNORECASE))
        if faq_details != 4 or (require_faq_schema and schema_questions != 4):
            raise ValueError(f"{slug} {locale} FAQ visible/schema contract failed")
        checklist_match = re.search(
            r'<section\b[^>]*class=["\'][^"\']*\bblog-checklist\b[^"\']*["\'][^>]*>.*?</section>',
            html or "",
            re.IGNORECASE | re.DOTALL,
        )
        checklist_items = len(re.findall(r'<li\b', checklist_match.group(0), re.IGNORECASE)) if checklist_match else 0
        if checklist_items != 10:
            raise ValueError(f"{slug} {locale} checklist contract failed")

    return {"sections": len(sections), "related": len(hrefs)}


