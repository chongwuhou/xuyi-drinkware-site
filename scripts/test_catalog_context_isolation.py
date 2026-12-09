#!/usr/bin/env python3
"""The catalog projection must be selected by the caller's build context."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from catalog_d1_projection import load_d1_catalog
from catalog_repository import load_catalog
from site_catalog_render import category_card


def snapshot(model: str, category: str, slug: str, label: str) -> dict:
    return {
        "catalogCategories": [
            {
                "key": category,
                "label": label,
                "slug": slug,
                "image": "/media/" + slug + ".webp",
                "description": "Test category",
            }
        ],
        "catalogProducts": [
            {
                "model": model,
                "catalog": {
                    "name": label + " " + model,
                    "category": category,
                    "slug": slug + "-" + model,
                    "images": ["/media/" + slug + "-" + model + ".webp"],
                    "variants": [],
                },
            }
        ],
        "products": [],
    }


def check_route_ownership():
    # A collection and a product can share a segment, not a destination.
    state = snapshot("A", "category-a", "shared", "Owner A")
    state["catalogProducts"][0]["catalog"]["slug"] = "shared"
    state["products"] = [{"model": "A", "content": {"description": "Buyer-approved copy"}}]
    cat, products = load_d1_catalog(state)
    assert cat["category-a"][1] == products["A"]["slug"] == "shared"
    assert products["A"]["description"] == "Buyer-approved copy"
    assert "description" not in state["catalogProducts"][0]["catalog"]

    def assert_rejected(extra, bucket, diagnostic):
        bad = deepcopy(state)
        bad[bucket].append(extra)
        try:
            load_d1_catalog(bad)
        except RuntimeError as exc:
            assert diagnostic in str(exc), exc
        else:
            raise AssertionError(f"Accepted conflicting catalog route: {diagnostic}")

    assert_rejected({"model": "B", "catalog": dict(state["catalogProducts"][0]["catalog"])},
                    "catalogProducts", "/products/shared/")
    category = state["catalogCategories"][0]
    assert_rejected(dict(category, key="category-b"), "catalogCategories", "/collections/shared/")
    assert_rejected(dict(category, slug="other"), "catalogCategories", "category-a")


def main() -> None:
    check_route_ownership()
    first = load_catalog(SimpleNamespace(
        state=snapshot("A-001", "first", "first-cups", "First Cups"),
        root=ROOT,
    ))
    second = load_catalog(SimpleNamespace(
        state=snapshot("B-002", "second", "second-cups", "Second Cups"),
        root=ROOT,
    ))

    assert list(first.SERIES) == ["A-001"]
    assert list(second.SERIES) == ["B-002"]
    first_card = category_card(first.CAT["first"], first)
    second_card = category_card(second.CAT["second"], second)
    assert "/collections/first-cups/" in first_card
    assert "/collections/second-cups/" in second_card
    assert "/collections/second-cups/" not in first_card
    print("CATALOG_CONTEXT_ISOLATION_PASSED")


if __name__ == "__main__":
    main()

