"""Explicit offline/first-install adapter for the pre-D1 catalog sources.

This module is the only place where the legacy JSON, Excel image manifest,
verified gallery and LO/G catalog extensions are assembled.  Production
releases set ``XUYI_REQUIRE_D1_CATALOG=1`` and never enter this adapter.
Keeping the adapter separate makes the migration boundary visible without
deleting the rollback and offline-test capability prematurely.
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

from catalog_legacy_compat import (
    GALLERY,
    LO_MODELS,
    LO_PRODUCTS,
    add_gallery_references,
    add_lo_products,
    gallery_catalog_cards,
    gallery_detail,
    gallery_labels,
    lo_catalog_cards,
    lo_detail,
)
from catalog_extensions import append_new_products


def load_legacy_catalog(root: Path, build_state: dict) -> tuple[dict, collections.OrderedDict, int]:
    """Load the old catalog only for migration/inspection compatibility."""

    raw = json.loads((root / "data/products.json").read_text(encoding="utf-8"))
    images = json.loads((root / "data/excel-images.json").read_text(encoding="utf-8"))
    categories = {
        "Plastic Sports Water Bottles": (
            "Sports Water Bottles", "sports-water-bottles", "/media/ppt/slide-059.webp",
            "Lightweight reusable plastic bottles for daily hydration and active lifestyles.",
        ),
        "Large Capacity Water Jugs": (
            "Large Capacity Water Jugs", "large-capacity-water-jugs", "/media/ppt/slide-055.webp",
            "Carry-friendly larger volume plastic water bottles for fitness, outdoor and everyday use.",
        ),
        "Kids Plastic Water Bottles": (
            "Kids Water Bottles", "kids-water-bottles", "/media/ppt/slide-030.webp",
            "Colorful children's plastic straw and carrying-strap bottle designs.",
        ),
        "Plastic Shaker Bottles": (
            "Protein Shaker Bottles", "plastic-shaker-bottles", "/media/ppt/slide-094.webp",
            "Plastic shaker cups for gym, fitness and sports nutrition buyers.",
        ),
        "Spray Water Bottles": (
            "Spray Water Bottles", "spray-water-bottles", "/media/ppt/slide-059.webp",
            "Spray water bottles for promotional, outdoor and everyday drinkware projects. Confirm nozzle, trigger and materials by model.",
        ),
        "Two-Way Drinking Cups": (
            "Two-Way Drinking Cups", "two-way-drinking-cups", "/media/ppt/slide-055.webp",
            "Dual-mode drinking cups for travel, retail and promotional collections. Confirm lid components and materials by exact model.",
        ),
        "Titanium Vacuum Cups": (
            "Titanium Vacuum Cups", "titanium-vacuum-cups", "/media/ppt/slide-094.webp",
            "Titanium vacuum cups for insulated drinkware sourcing. Verify grade, purity, vacuum construction and test documents for each SKU.",
        ),
    }
    series = collections.OrderedDict()
    for index, product in enumerate(raw):
        model = product["model"]
        if model not in series:
            series[model] = {**product, "variants": [], "images": []}
        item = series[model]
        item["variants"].append(product)
        media = images.get(str(index + 3))
        if media and media["sku"] == model:
            item["images"].append("/media/excel/row-%03d.webp" % (index + 3))

    for model, slide in [("501", 91), ("502", 92), ("507", 93), ("509", 94), ("510", 95), ("5247", 96), ("5248", 96)]:
        if model in series:
            series[model]["images"].append("/media/ppt/slide-%03d.webp" % slide)

    gallery_images = json.loads((root / "data/verified-gallery.json").read_text(encoding="utf-8"))
    for model, item in series.items():
        if model in gallery_images:
            item["images"] = gallery_images[model] + item["images"]
        if model == "2100":
            item["images"] = gallery_images["2099"] + item["images"]
        item["images"] = list(dict.fromkeys(item["images"]))

    add_lo_products(series)
    add_gallery_references(series)

    for row in build_state.get("products", []):
        model = str(row.get("model", ""))
        override = row.get("content") or {}
        if model not in series or not isinstance(override, dict):
            continue
        for field in ("name", "description", "capacity", "material", "colors", "packing", "dimensions", "carton_quantity", "carton_size"):
            value = override.get(field)
            if isinstance(value, str) and value.strip():
                series[model][field] = value.strip()
                for variant in series[model]["variants"]:
                    variant[field] = value.strip()
        image = override.get("image")
        if isinstance(image, str) and image.startswith(("/assets/", "/media/")) and ".." not in image:
            if image.startswith("/media/product/"):
                series[model]["images"] = [image]
            else:
                series[model]["images"] = [image] + [old for old in series[model]["images"] if old != image]

    new_product_count = append_new_products(series, build_state.get("products", []))
    return categories, series, new_product_count


__all__ = [
    "GALLERY", "LO_MODELS", "LO_PRODUCTS", "add_gallery_references", "add_lo_products",
    "gallery_catalog_cards", "gallery_detail", "gallery_labels", "lo_catalog_cards", "lo_detail",
    "load_legacy_catalog",
]

