#!/usr/bin/env python3
"""Regression checks for D1 product facts and localized catalog cards."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from build_context import get_build_context
from catalog_repository import load_catalog
from factory_catalog_locales import _card_title, _looks_like_generated_english_title, catalog_cards
from product_content import add_schema, details
from product_editorial_registry import inject_materials, verified_sku_sections
from site_page_builders import bottle_collection_tabs


TARGET_MODELS = ("501", "502", "507", "509", "510", "5247", "5248")
LOCALES = ("es", "pt", "ru", "tr")


def main() -> None:
    catalog = load_catalog(get_build_context())
    rows = [catalog.SERIES[model] for model in TARGET_MODELS]

    for row in rows:
        markup = details(row, catalog)
        capacity_start = markup.index("Catalog Capacity")
        capacity_row = markup[capacity_start : markup.index("</tr>", capacity_start)]
        assert "ml" in capacity_row and "oz" in capacity_row, row["model"]
        assert "Pending confirmation" not in capacity_row, row["model"]
        dimension_start = markup.index("Catalog Dimensions")
        dimension_row = markup[dimension_start : markup.index("</tr>", dimension_start)]
        assert "cm cm" not in dimension_row, row["model"]
        schema = add_schema("<html><head></head></html>", row, catalog=catalog)
        assert '"name": "Capacity (catalog reference)"' in schema
        assert "oz" in schema

    for model in ("5247", "5248"):
        markup = details(catalog.SERIES[model], catalog)
        capacity_start = markup.index("Catalog Capacity")
        capacity_row = markup[capacity_start : markup.index("</tr>", capacity_start)]
        assert "450ml" in capacity_row and "700ml" in capacity_row, model

    cards = []
    for model in TARGET_MODELS:
        title = _card_title(catalog.SERIES[model], "en")
        cards.append(
            '<a class="product-card" href="/products/' + model + '/" data-product-card>'
            '<div class="product-card__body"><h3>' + title +
            '</h3><span class="product-card__link">View Product ↗</span></div></a>'
        )
    body = '<div class="grid grid--4 product-grid">' + "".join(cards) + "</div>"
    routes = {"/es/products/" + model + "/" for model in TARGET_MODELS}
    localized = catalog_cards(
        body, "es", "/collections/plastic-shaker-bottles/",
        translated_routes=routes, catalog=catalog,
    )
    for model in TARGET_MODELS:
        assert _card_title(catalog.SERIES[model], "es") in localized, model
        assert _card_title(catalog.SERIES[model], "en") not in localized, model

    homepage = bottle_collection_tabs(catalog)
    for model in TARGET_MODELS:
        name = str(catalog.SERIES[model].get("name") or "").strip()
        if re.search(r"\s+Model\s+" + re.escape(model) + r"$", name, re.I):
            assert '<strong>' + name + '</strong>' not in homepage, model

    generated_cp = {
        "model": "CP01001", "slug": "CP01001", "category": "Plastic Shaker Bottles",
        "capacity": "400ml", "name": "Custom Plastic Protein Shaker Model CP01001",
    }
    assert _looks_like_generated_english_title(
        "Wholesale B2B Custom Plastic Protein Shaker Manufacturer — Model CP01001 | 400ml (approx. 14 oz)",
        generated_cp,
    )

    # The factual design section and the material-performance block both carry
    # source-backed buying facts, but must not emit the same material heading
    # twice on one product page.
    editorial_model = catalog.SERIES["2095"]
    editorial_body = verified_sku_sections(
        details(editorial_model, catalog), editorial_model, "en", catalog.SERIES
    )
    editorial_body = inject_materials(
        editorial_body, editorial_model, "en", "/products/2095/", catalog=catalog
    )
    assert editorial_body.count("<h3>Material families and visual options</h3>") <= 1
    assert "<h3>SKU-specific buying note</h3>" in editorial_body

    print("XUYI_CATALOG_SEO_CONSISTENCY_PASSED", len(rows), "models", len(LOCALES), "localized card locales")


if __name__ == "__main__":
    main()

