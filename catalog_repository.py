"""Canonical product catalog repository for one XUYI build.

The repository owns the product projection consumed by the renderers.  It
first uses the authenticated D1 catalog projection and only uses the named
legacy source adapter while the migration gate is still pending.  Callers
must not read product JSON, LO or gallery manifests directly.
"""

import collections
import json
import os

from build_context import BUILD_STATE, ROOT
from catalog_d1_projection import load_d1_catalog


_D1_CATALOG = load_d1_catalog(BUILD_STATE)
if _D1_CATALOG is not None:
    CAT, SERIES = _D1_CATALOG
    NEW_PRODUCT_COUNT = sum(1 for item in SERIES.values() if item.get("manualNew"))
else:
    if os.environ.get("XUYI_REQUIRE_D1_CATALOG") == "1":
        raise RuntimeError(
            "Production release requires the complete D1 catalog projection; "
            "refresh the authenticated snapshot instead of using legacy catalog files"
        )
    # Explicit migration fallback.  It is intentionally isolated here;
    # it is available only to migration/inspection and offline compatibility
    # tests. Production release sets XUYI_REQUIRE_D1_CATALOG=1.
    RAW = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
    IMAGES = json.loads((ROOT / "data/excel-images.json").read_text(encoding="utf-8"))
    CAT = {
        "Plastic Sports Water Bottles": ("Sports Water Bottles", "sports-water-bottles", "/media/ppt/slide-059.webp", "Lightweight reusable plastic bottles for daily hydration and active lifestyles."),
        "Large Capacity Water Jugs": ("Large Capacity Water Jugs", "large-capacity-water-jugs", "/media/ppt/slide-055.webp", "Carry-friendly larger volume plastic water bottles for fitness, outdoor and everyday use."),
        "Kids Plastic Water Bottles": ("Kids Water Bottles", "kids-water-bottles", "/media/ppt/slide-030.webp", "Colorful children's plastic straw and carrying-strap bottle designs."),
        "Plastic Shaker Bottles": ("Protein Shaker Bottles", "plastic-shaker-bottles", "/media/ppt/slide-094.webp", "Plastic shaker cups for gym, fitness and sports nutrition buyers."),
        "Spray Water Bottles": ("Spray Water Bottles", "spray-water-bottles", "/media/ppt/slide-059.webp", "Spray water bottles for promotional, outdoor and everyday drinkware projects. Confirm nozzle, trigger and materials by model."),
        "Two-Way Drinking Cups": ("Two-Way Drinking Cups", "two-way-drinking-cups", "/media/ppt/slide-055.webp", "Dual-mode drinking cups for travel, retail and promotional collections. Confirm lid components and materials by exact model."),
        "Titanium Vacuum Cups": ("Titanium Vacuum Cups", "titanium-vacuum-cups", "/media/ppt/slide-094.webp", "Titanium vacuum cups for insulated drinkware sourcing. Verify grade, purity, vacuum construction and test documents for each SKU."),
    }
    SERIES = collections.OrderedDict()
    for index, product in enumerate(RAW):
        model = product["model"]
        if model not in SERIES:
            SERIES[model] = {**product, "variants": [], "images": []}
        item = SERIES[model]
        item["variants"].append(product)
        media = IMAGES.get(str(index + 3))
        if media and media["sku"] == model:
            item["images"].append("/media/excel/row-%03d.webp" % (index + 3))

    for model, slide in [("501", 91), ("502", 92), ("507", 93), ("509", 94), ("510", 95), ("5247", 96), ("5248", 96)]:
        if model in SERIES:
            SERIES[model]["images"].append("/media/ppt/slide-%03d.webp" % slide)

    GALLERY_IMAGES = json.loads((ROOT / "data/verified-gallery.json").read_text(encoding="utf-8"))
    for model, item in SERIES.items():
        if model in GALLERY_IMAGES:
            item["images"] = GALLERY_IMAGES[model] + item["images"]
        if model == "2100":
            item["images"] = GALLERY_IMAGES["2099"] + item["images"]
        item["images"] = list(dict.fromkeys(item["images"]))

    from catalog_legacy_compat import add_gallery_references, add_lo_products
    add_lo_products(SERIES)
    add_gallery_references(SERIES)

    for row in BUILD_STATE.get("products", []):
        model = str(row.get("model", ""))
        override = row.get("content") or {}
        if model not in SERIES or not isinstance(override, dict):
            continue
        for field in ("name", "description", "capacity", "material", "colors", "packing", "dimensions", "carton_quantity", "carton_size"):
            value = override.get(field)
            if isinstance(value, str) and value.strip():
                SERIES[model][field] = value.strip()
                for variant in SERIES[model]["variants"]:
                    variant[field] = value.strip()
        image = override.get("image")
        if isinstance(image, str) and image.startswith(("/assets/", "/media/")) and ".." not in image:
            if image.startswith("/media/product/"):
                SERIES[model]["images"] = [image]
            else:
                SERIES[model]["images"] = [image] + [old for old in SERIES[model]["images"] if old != image]

    from catalog_extensions import append_new_products
    NEW_PRODUCT_COUNT = append_new_products(SERIES, BUILD_STATE.get("products", []))


assert SERIES, "No product models loaded from the authoritative catalog"
assert all(item["images"] for item in SERIES.values()), [
    (model, item["images"]) for model, item in SERIES.items() if not item["images"]
]


# Transitional collection/detail exports stay behind this repository until
# LO/G records have completed the D1 catalog projection.  Renderers do not
# need to know which legacy source supplies them.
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

__all__ = [
    "CAT", "SERIES", "NEW_PRODUCT_COUNT", "GALLERY", "LO_MODELS", "LO_PRODUCTS",
    "add_gallery_references", "add_lo_products", "gallery_catalog_cards",
    "gallery_detail", "gallery_labels", "lo_catalog_cards", "lo_detail",
]

