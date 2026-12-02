"""Authoritative product catalog projection for the static renderer.

This module owns catalog assembly only: source catalog rows, reviewed media,
new product extensions, and D1 product-field overrides. Page markup and SEO
remain in their respective renderers. D1 values are applied only as field-level
overrides and the public API is intentionally kept compatible with existing
callers through ``CAT``, ``SERIES`` and ``NEW_PRODUCT_COUNT``.
"""

import collections
import json

from site_context import BUILD_STATE, ROOT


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

from lo_catalog import add_products as add_lo_products
from gallery_catalog import add_products as add_gallery_references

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
            if field in ("capacity", "material", "colors", "packing", "dimensions", "carton_quantity", "carton_size"):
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
