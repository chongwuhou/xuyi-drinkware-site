#!/usr/bin/env python3
"""Regression tests for the shared rendered Blog HTML contract."""
# This file is intentionally under scripts/ so the standard release gate runs it.
from __future__ import annotations

from scripts.blog_html_contract import validate_blog_html_contract


def page(*, empty_index: int | None = None, related=None, english_step=False) -> str:
    parts = []
    for index in range(7):
        heading = "" if empty_index == index else f"Section {index}"
        paragraph = "" if empty_index == index else f"Buyer evidence and action for section {index}."
        parts.append(
            f'<section class="blog-section" id="article-section-{index}">'
            f"<h2>{heading}</h2><p>{paragraph}</p></section>"
        )
    links = "".join(f'<article><a href="/es/blog/{slug}/">Guide</a></article>' for slug in (related or []))
    step = "<p>Practical next step:</p>" if english_step else ""
    return "".join(parts) + step + f'<section class="section blog-related">{links}</section>'


def test_valid_contract() -> None:
    validate_blog_html_contract(
        page(related=["one", "two", "three"]),
        slug="fixture",
        locale="es",
        locale_prefix="/es",
        expected_related_slugs=["one", "two", "three"],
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


if __name__ == "__main__":
    test_valid_contract()
    test_empty_section_rejected()
    test_related_and_ui_rejected()
    print("XUYI_BLOG_HTML_CONTRACT_PASSED")
