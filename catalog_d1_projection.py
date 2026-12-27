"""D1-owned product catalog projection for the static renderer.

The migration endpoint stores the complete catalog identity separately from
editable product copy. This module only combines those two D1 projections; it
does not read checked-in catalog files and it does not write data.
"""

from __future__ import annotations

from collections import OrderedDict
from copy import deepcopy
from typing import Any


EDITABLE_FIELDS = (
    "name", "description", "capacity", "material", "colors", "packing",
    "dimensions", "carton_quantity", "carton_size",
)


def load_d1_catalog(state: dict[str, Any]):
    rows = state.get("catalogProducts")
    categories = state.get("catalogCategories")
    if not isinstance(rows, list) or not rows or not isinstance(categories, list) or not categories:
        return None

    series = OrderedDict()
    product_routes: dict[str, str] = {}
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError("Invalid D1 catalog product projection")
        model = str(row.get("model") or "").strip()
        catalog = row.get("catalog")
        if not model or not isinstance(catalog, dict):
            raise RuntimeError("Incomplete D1 catalog product projection")
        if model in series:
            raise RuntimeError("Duplicate D1 catalog product: " + model)
        item = deepcopy(catalog)
        item["model"] = model
        item.setdefault("slug", model)
        slug = item["slug"]
        if not isinstance(slug, str) or not slug.strip():
            raise RuntimeError(f"Missing D1 catalog product slug: {model}")
        if slug in product_routes:
            raise RuntimeError(f"Duplicate D1 catalog route /products/{slug}/: {product_routes[slug]} and {model}")
        product_routes[slug] = model
        item.setdefault("variants", [])
        item.setdefault("images", [])
        if not item["images"]:
            raise RuntimeError("D1 catalog product has no approved image: " + model)
        series[model] = item

    overrides = {
        str(row.get("model")): row.get("content")
        for row in state.get("products", [])
        if isinstance(row, dict) and isinstance(row.get("content"), dict)
    }
    for model, item in series.items():
        override = overrides.get(model) or {}
        for field in EDITABLE_FIELDS:
            value = override.get(field)
            if isinstance(value, str) and value.strip():
                item[field] = value.strip()
                for variant in item.get("variants", []):
                    if isinstance(variant, dict):
                        variant[field] = value.strip()
        image = override.get("image")
        if isinstance(image, str) and image.startswith(("/assets/", "/media/")) and ".." not in image:
            item["images"] = [image] if image.startswith("/media/product/") else [image] + [old for old in item["images"] if old != image]

    category_map = {}
    category_routes: dict[str, str] = {}
    for row in categories:
        if not isinstance(row, dict):
            raise RuntimeError("Invalid D1 catalog category projection")
        key = str(row.get("key") or "").strip()
        label = str(row.get("label") or "").strip()
        slug = str(row.get("slug") or "").strip()
        if not key or not label or not slug:
            raise RuntimeError("Incomplete D1 catalog category projection")
        if key in category_map:
            raise RuntimeError(f"Duplicate D1 catalog category key: {key}")
        if slug in category_routes:
            raise RuntimeError(f"Duplicate D1 catalog route /collections/{slug}/: {category_routes[slug]} and {key}")
        category_routes[slug] = key
        category_map[key] = (label, slug, str(row.get("image") or ""), str(row.get("description") or ""))

    missing = sorted({str(item.get("category") or "") for item in series.values()} - set(category_map))
    if missing:
        raise RuntimeError("D1 catalog is missing categories: " + ", ".join(missing))
    return category_map, series
