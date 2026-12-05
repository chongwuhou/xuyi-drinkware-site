"""Canonical product catalog repository for one XUYI build.

The repository owns the product projection consumed by the renderers.  It
first uses the authenticated D1 catalog projection and only uses the named
legacy source adapter while the migration gate is still pending.  Callers
must not read product JSON, LO or gallery manifests directly.
"""

import os

from build_context import BUILD_LANGUAGES, BUILD_STATE, ROOT
from catalog_d1_projection import load_d1_catalog
_D1_CATALOG = load_d1_catalog(BUILD_STATE)
if _D1_CATALOG is not None:
    CAT, SERIES = _D1_CATALOG

    # D1 is the primary owner, but the current production snapshot is still
    # missing the reviewed LO/G identity rows.  Keep that gap explicit and
    # observable instead of silently falling back to the old catalog.  The
    # adapter may only add models absent from D1; it can never replace an
    # existing D1 row or overwrite a D1 category.
    # The current reviewed catalog contract contains eight LO launch rows and
    # eight G-series gallery rows.  A partial D1 projection must not be
    # mistaken for a complete one just because one flag has arrived.
    _has_lo_identity = sum(item.get("loNew") is True for item in SERIES.values()) >= 8
    _has_gallery_identity = sum(item.get("galleryReference") is True for item in SERIES.values()) >= 8
    _localized_priority_cards_ready = True
    translation_rows = {
        (str(row.get("resourceId") or ""), str(row.get("locale") or "")): row.get("content") or {}
        for row in BUILD_STATE.get("translations", [])
        if isinstance(row, dict)
    }
    for language in BUILD_LANGUAGES:
        locale = str(language.get("code") or "")
        if not locale or locale == "en":
            continue
        fields = translation_rows.get(("page:/products/", locale))
        body = fields.get("mainHtml") if isinstance(fields, dict) else ""
        if not isinstance(body, str) or body.count('data-gallery-reference="true"') < 8 or body.count('data-lo-reference="true"') < 8:
            _localized_priority_cards_ready = False
            break
    if _has_lo_identity and _has_gallery_identity and _localized_priority_cards_ready:
        CATALOG_SOURCE = "d1"
        NEW_PRODUCT_COUNT = sum(1 for item in SERIES.values() if item.get("manualNew"))
        GALLERY = {}
        LO_MODELS = frozenset()
        LO_PRODUCTS = []

        def _legacy_catalog_disabled(*_args, **_kwargs):
            raise RuntimeError("Legacy catalog adapter is unavailable in complete D1 mode")

        add_gallery_references = _legacy_catalog_disabled
        add_lo_products = _legacy_catalog_disabled
        gallery_catalog_cards = _legacy_catalog_disabled
        gallery_detail = _legacy_catalog_disabled
        gallery_labels = {}
        lo_catalog_cards = _legacy_catalog_disabled
        lo_detail = _legacy_catalog_disabled
    else:
        # This is a migration bridge, not a second source of truth.  It is
        # intentionally visible in build metadata and is removed only after
        # the catalog-migration endpoint has supplied the missing D1 rows.
        from catalog_legacy_adapter import (
            GALLERY, LO_MODELS, LO_PRODUCTS, add_gallery_references,
            add_lo_products, gallery_catalog_cards, gallery_detail,
            gallery_labels, lo_catalog_cards, lo_detail, load_legacy_catalog,
        )

        legacy_cat, legacy_series, _legacy_new_count = load_legacy_catalog(ROOT, BUILD_STATE)
        for model, item in legacy_series.items():
            if model not in SERIES:
                SERIES[model] = item
            elif item.get("loNew") is True or item.get("galleryReference") is True:
                # Some D1 rows already exist but predate the LO/G identity
                # fields.  Copy only identity/renderer markers that are absent
                # from D1; never replace D1 content, specifications or images.
                target = SERIES[model]
                for field in (
                    "loNew", "galleryReference", "factoryModel", "sourceDocument",
                    "sourcePage", "sourceNotes",
                ):
                    if field not in target and field in item:
                        target[field] = item[field]
        for key, value in legacy_cat.items():
            CAT.setdefault(key, value)
        CATALOG_SOURCE = "d1-migration-bridge"
        NEW_PRODUCT_COUNT = sum(1 for item in SERIES.values() if item.get("manualNew"))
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


