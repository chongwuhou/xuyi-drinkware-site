#!/usr/bin/env python3
"""The catalog projection must be selected by the caller's build context."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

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


def main() -> None:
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

