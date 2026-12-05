"""Canonical product catalog repository for one XUYI build.

The repository owns the product projection consumed by the renderers.  It
first uses the authenticated D1 catalog projection and only uses the named
legacy source adapter while the migration gate is still pending.  Callers
must not read product JSON, LO or gallery manifests directly.
"""

import os

from build_context import BUILD_STATE, ROOT
from catalog_d1_projection import load_d1_catalog
_D1_CATALOG = load_d1_catalog(BUILD_STATE)
if _D1_CATALOG is not None:
    CATALOG_SOURCE = "d1"
    CAT, SERIES = _D1_CATALOG
    NEW_PRODUCT_COUNT = sum(1 for item in SERIES.values() if item.get("manualNew"))
    # The complete D1 projection is self-contained. Do not import the old
    # JSON/LO/G adapters on the production path; their names remain only as
    # explicit migration errors for older callers.
    GALLERY = {}
    LO_MODELS = frozenset()
    LO_PRODUCTS = []

    def _legacy_catalog_disabled(*_args, **_kwargs):
        raise RuntimeError("Legacy catalog adapter is unavailable in D1 mode")

    add_gallery_references = _legacy_catalog_disabled
    add_lo_products = _legacy_catalog_disabled
    gallery_catalog_cards = _legacy_catalog_disabled
    gallery_detail = _legacy_catalog_disabled
    gallery_labels = {}
    lo_catalog_cards = _legacy_catalog_disabled
    lo_detail = _legacy_catalog_disabled
else:
    CATALOG_SOURCE = "legacy-migration"
    if os.environ.get("XUYI_REQUIRE_D1_CATALOG") == "1":
        raise RuntimeError(
            "Production release requires the complete D1 catalog projection; "
            "refresh the authenticated snapshot instead of using legacy catalog files"
        )
    from catalog_legacy_adapter import (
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
        load_legacy_catalog,
    )

    CAT, SERIES, NEW_PRODUCT_COUNT = load_legacy_catalog(ROOT, BUILD_STATE)


assert SERIES, "No product models loaded from the authoritative catalog"
assert all(item["images"] for item in SERIES.values()), [
    (model, item["images"]) for model, item in SERIES.items() if not item["images"]
]


__all__ = [
    "CAT", "SERIES", "NEW_PRODUCT_COUNT", "CATALOG_SOURCE", "GALLERY", "LO_MODELS", "LO_PRODUCTS",
    "add_gallery_references", "add_lo_products", "gallery_catalog_cards",
    "gallery_detail", "gallery_labels", "lo_catalog_cards", "lo_detail",
]


