#!/usr/bin/env python3
"""Regression tests for the shared rendered Blog HTML contract."""
# This file is intentionally under scripts/ so the standard release gate runs it.
from __future__ import annotations

import sys
from pathlib import Path

from blog_html_contract import validate_blog_html_contract, validate_localized_blocks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blog_batch_render import evidence_heading
from locale_content_stages import dedupe_blog_evidence_heading


def page(*, empty_index: int | None = None, related=None, english_step=False, english_defaults=False) -> str:
    parts = []
    for index in range(7):
        heading = "" if empty_index == index else f"Section {index}"
        paragraph = "" if empty_index == index else f"Buyer evidence and action for section {index}."
        parts.append(
            f'<section class="blog-section" id="article-section-{index}">'
            f"<h2>{heading}</h2><p>{paragraph}</p></section>"
        )
    links = "".join(
        f'<article class="blog-related__item"><a href="/es/blog/{slug}/">Guide</a></article>'
        for slug in (related or [])
    ) + '<p class="blog-related__all"><a href="/es/blog/">View all</a></p>'
    step = "<p>Practical next step:</p>" if english_step else ""
    defaults = "".join(
        f"<p>{text}</p>"
        for text in (
            "Buyer decision criteria, not XUYI certification, published MOQ or guaranteed delivery times. Verify the exact model and market requirements.",
            "Need a quote for a specific model?",
            "Send the model, expected order quantity, customization and destination market so the sourcing team can review the confirmed scope.",
            "Request a Plastic Bottle Quote →",
        )
        if english_defaults
    )
    return "".join(parts) + step + defaults + f'<section class="section blog-related">{links}</section>'


def reviewed_page(*, temporary=False, arbitrary=False, missing_faq=False) -> str:
    urls = [
        "https://asq.org/quality-resources/check-sheet",
        "https://www.fefco.org/technical-information/fefco-code",
        "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material",
    ]
    if temporary:
        urls[0] = "https://www.astm.org/d4169-23.html"
    if arbitrary:
        urls[0] = "https://example.org/reviewed-source"
    sources = '<section id="primary-sources">' + "".join(
        f'<a href="{url}">Source</a>' for url in urls
    ) + "</section>"
    faq = "" if missing_faq else (
        '<section class="blog-faq">' + "".join(
            f"<details><summary>Q{index}</summary><p>A{index}</p></details>"
            for index in range(4)
        ) + "</section>"
    )
    schema = "" if missing_faq else (
        '<script type="application/ld+json">'
        + '{"@graph":[{"@type":"FAQPage","mainEntity":['
        + ",".join(
            f'{{"@type":"Question","name":"Q{index}","acceptedAnswer":{{"@type":"Answer","text":"A{index}"}}}}'
            for index in range(4)
        )
        + ']}]}'
        + "</script>"
    )
    checklist = '<section class="blog-checklist"><ul>' + "".join(
        f"<li>Check {index}</li>" for index in range(10)
    ) + "</ul></section>"
    return page(related=["one", "two", "three"]) + sources + faq + schema + checklist


def test_valid_contract() -> None:
    validate_blog_html_contract(
        reviewed_page(),
        slug="fixture",
        locale="es",
        locale_prefix="/es",
        expected_related_slugs=["one", "two", "three"],
        expected_primary_source_urls=[
            "https://asq.org/quality-resources/check-sheet",
            "https://www.fefco.org/technical-information/fefco-code",
            "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material",
        ],
    )


def test_empty_section_rejected() -> None:
    try:
        validate_blog_html_contract(
            page(empty_index=3, related=["one", "two", "three"]),
            slug="fixture",
            locale="es",
            locale_prefix="/es",
            expected_related_slugs=["one", "two", "three"],
        )
    except ValueError:
        return
    raise AssertionError("empty visible section was accepted")


def test_related_and_ui_rejected() -> None:
    for kwargs in (
        {"related": ["one", "one", "three"]},
        {"related": ["one", "two", "wrong"]},
        {"related": ["one", "two", "three"], "english_step": True},
    ):
        try:
            validate_blog_html_contract(
                page(**kwargs),
                slug="fixture",
                locale="es",
                locale_prefix="/es",
                expected_related_slugs=["one", "two", "three"],
            )
        except ValueError:
            continue
        raise AssertionError(f"invalid rendered contract was accepted: {kwargs}")


def test_reviewed_sources_reject_temporary_origin() -> None:
    try:
        validate_blog_html_contract(
            reviewed_page(temporary=True),
            slug="fixture",
            locale="es",
            locale_prefix="/es",
            expected_related_slugs=["one", "two", "three"],
            expected_primary_source_urls=[
                "https://asq.org/quality-resources/check-sheet",
                "https://www.fefco.org/technical-information/fefco-code",
                "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material",
            ],
        )
    except ValueError:
        return
    raise AssertionError("temporary primary source was accepted")


def test_reviewed_contract_requires_faq_and_checklist() -> None:
    try:
        validate_blog_html_contract(
            reviewed_page(missing_faq=True),
            slug="fixture",
            locale="pt",
            locale_prefix="/pt",
            expected_related_slugs=["one", "two", "three"],
            expected_primary_source_urls=[
                "https://asq.org/quality-resources/check-sheet",
                "https://www.fefco.org/technical-information/fefco-code",
                "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material",
            ],
        )
    except ValueError:
        return
    raise AssertionError("missing FAQ contract was accepted")





def test_reviewed_sources_reject_noncanonical_origin() -> None:
    try:
        validate_blog_html_contract(
            reviewed_page(arbitrary=True),
            slug="fixture",
            locale="es",
            locale_prefix="/es",
            expected_related_slugs=["one", "two", "three"],
            expected_primary_source_urls=[
                "https://example.org/reviewed-source",
                "https://www.fefco.org/technical-information/fefco-code",
                "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material",
            ],
        )
    except ValueError:
        return
    raise AssertionError("arbitrary primary source origin was accepted")


def test_visible_and_schema_faq_must_match() -> None:
    html = reviewed_page().replace(
        "<summary>Q0</summary><p>A0</p>",
        "<summary>Q0</summary><p>Different answer</p>",
    )
    try:
        validate_blog_html_contract(
            html,
            slug="fixture",
            locale="es",
            locale_prefix="/es",
            expected_related_slugs=["one", "two", "three"],
            expected_primary_source_urls=[
                "https://asq.org/quality-resources/check-sheet",
                "https://www.fefco.org/technical-information/fefco-code",
                "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material",
            ],
        )
    except ValueError:
        return
    raise AssertionError("visible FAQ/schema mismatch was accepted")


def test_english_default_ui_rejected_for_non_english() -> None:
    try:
        validate_blog_html_contract(
            page(related=["one", "two", "three"], english_defaults=True),
            slug="fixture",
            locale="pt",
            locale_prefix="/pt",
            expected_related_slugs=["one", "two", "three"],
        )
    except ValueError:
        return
    raise AssertionError("English default Blog UI leaked into a non-English page")


def test_duplicate_evidence_heading_is_rejected() -> None:
    html = page(related=["one", "two", "three"]) + (
        '<section class="blog-evidence" id="primary-sources">'
        '<span class="eyebrow">SOURCE-CHECKED BUYER NOTES</span>'
        '<h2>Same conclusion</h2><p>Same conclusion.</p></section>'
    )
    try:
        validate_blog_html_contract(
            html,
            slug="fixture",
            locale="en",
            locale_prefix="",
            expected_related_slugs=["one", "two", "three"],
        )
    except ValueError:
        return
    raise AssertionError("duplicate evidence heading was accepted")


def test_duplicate_evidence_eyebrow_is_rejected() -> None:
    html = page(related=["one", "two", "three"]) + (
        '<section class="blog-evidence" id="primary-sources">'
        '<span class="eyebrow">SOURCE-CHECKED BUYER NOTES</span>'
        '<h2>SOURCE-CHECKED BUYER NOTES</h2><p>Independent evidence.</p></section>'
    )
    try:
        validate_blog_html_contract(
            html,
            slug="fixture",
            locale="en",
            locale_prefix="",
            expected_related_slugs=["one", "two", "three"],
        )
    except ValueError:
        return
    raise AssertionError("duplicate evidence eyebrow was accepted")


def test_product_note_links_match_reviewed_skus() -> None:
    html = reviewed_page() + "".join(
        f'<a class="blog-editorial__product-link" href="/es/products/{sku.lower()}/">{sku}</a>'
        for sku in ("CP01001", "CP02001", "CP03001")
    )
    validate_blog_html_contract(
        html,
        slug="fixture",
        locale="es",
        locale_prefix="/es",
        expected_related_slugs=["one", "two", "three"],
        expected_product_skus=["CP01001", "CP02001", "CP03001"],
    )
    try:
        validate_blog_html_contract(
            html.replace("cp03001", "cp99999"),
            slug="fixture",
            locale="es",
            locale_prefix="/es",
            expected_related_slugs=["one", "two", "three"],
            expected_product_skus=["CP01001", "CP02001", "CP03001"],
        )
    except ValueError:
        return
    raise AssertionError("wrong reviewed product link was accepted")


def test_partial_localized_fallback_is_rejected() -> None:
    try:
        validate_localized_blocks(
            [{"question": "What is MOQ?", "answer": "Ask the supplier."}],
            [{"question": "¿Qué es MOQ?", "answer": "Ask the supplier."}],
            ["Check the sample"],
            ["Revise la muestra"],
            slug="fixture",
            locale="es",
        )
    except ValueError:
        return
    raise AssertionError("partial English FAQ fallback was accepted")


def test_renderer_uses_localized_source_label_for_duplicate_conclusion() -> None:
    data = {
        "title": "A reorder sheet is a control document",
        "ui": {"sourceCheckedNotes": "NOTAS DE COMPRA CON FUENTES"},
    }
    evidence = {
        "title": "A reorder sheet is a control document",
        "insight": "A reorder sheet is a control document.",
    }
    assert evidence_heading(data, evidence) == "NOTAS DE COMPRA CON FUENTES"


def test_localized_materialized_evidence_eyebrow_is_removed_only_when_identical() -> None:
    body = (
        '<section class="blog-evidence" id="primary-sources">'
        '<span class="eyebrow">NOTAS DE COMPRA COM FONTES VERIFICADAS</span>\n'
        '<h2 id="primary-sources-heading">NOTAS DE COMPRA COM FONTES VERIFICADAS</h2>'
        '<p>Texto aprovado.</p><ul><li>Fonte aprovada</li></ul></section>'
        '<p id="after">Não tocar</p>'
    )
    fixed = dedupe_blog_evidence_heading(
        body, "/blog/how-should-buyers-build-a-custom-water-bottle-production-timeline-before-a-bulk-order/"
    )
    assert 'class="eyebrow"' not in fixed
    assert '<h2 id="primary-sources-heading">NOTAS DE COMPRA COM FONTES VERIFICADAS</h2>' in fixed
    assert '<p>Texto aprovado.</p><ul><li>Fonte aprovada</li></ul></section><p id="after">Não tocar</p>' in fixed
    assert dedupe_blog_evidence_heading(fixed, "/blog/example/") == fixed


def test_localized_materialized_evidence_different_eyebrow_is_preserved() -> None:
    body = (
        '<section class="blog-evidence" id="primary-sources">'
        '<span class="eyebrow">FUENTES DEL COMPRADOR</span>'
        '<h2 id="primary-sources-heading">La capacidad conecta uso, modelo y embalaje</h2>'
        '<p>Texto aprobado.</p></section>'
    )
    assert dedupe_blog_evidence_heading(body, "/blog/example/") == body


if __name__ == "__main__":
    test_valid_contract()
    test_empty_section_rejected()
    test_related_and_ui_rejected()
    test_english_default_ui_rejected_for_non_english()
    test_reviewed_sources_reject_temporary_origin()
    test_reviewed_sources_reject_noncanonical_origin()
    test_visible_and_schema_faq_must_match()
    test_reviewed_contract_requires_faq_and_checklist()
    test_duplicate_evidence_heading_is_rejected()
    test_product_note_links_match_reviewed_skus()
    test_partial_localized_fallback_is_rejected()
    test_renderer_uses_localized_source_label_for_duplicate_conclusion()
    test_localized_materialized_evidence_eyebrow_is_removed_only_when_identical()
    test_localized_materialized_evidence_different_eyebrow_is_preserved()
    print("XUYI_BLOG_HTML_CONTRACT_PASSED")



