"""Explicit product-catalog repository for one XUYI build.

The production renderer must load a catalog from the ``BuildContext`` that it
was given. Keeping the catalog in module globals made two builds in the same
process depend on import order and on whichever snapshot happened to be
loaded first. The old module-level names remain as a lazy compatibility
surface for migration scripts and old tests only; new production code must
pass a :class:`CatalogView` explicitly.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from catalog_d1_projection import load_d1_catalog


@dataclass(frozen=True)
class CatalogView:
    """The immutable catalog projection used by one build/render context."""

    CAT: Mapping[str, tuple]
    SERIES: Mapping[str, dict]
    NEW_PRODUCT_COUNT: int
    CATALOG_SOURCE: str
    GALLERY: Mapping[str, dict]
    LO_MODELS: frozenset
    LO_PRODUCTS: tuple
    add_gallery_references: Callable[..., Any]
    add_lo_products: Callable[..., Any]
    gallery_catalog_cards: Callable[..., Any]
    gallery_detail: Callable[..., Any]
    gallery_labels: Mapping[str, str]
    lo_catalog_cards: Callable[..., Any]
    lo_detail: Callable[..., Any]


def _legacy_disabled(*_args: Any, **_kwargs: Any) -> Any:
    raise RuntimeError("Legacy catalog adapter is unavailable in complete D1 mode")


def _validate(view: CatalogView) -> CatalogView:
    if not view.SERIES:
        raise AssertionError("No product models loaded from the authoritative catalog")
    missing_images = [
        (model, item.get("images"))
        for model, item in view.SERIES.items()
        if not item.get("images")
    ]
    if missing_images:
        raise AssertionError(missing_images)
    return view


def load_catalog(context: Any) -> CatalogView:
    """Load the catalog for ``context`` without retaining snapshot state.

    A real build context contains the authenticated D1 projection. Legacy
    files are available only for explicit offline tooling and unit tests; a
    release with ``XUYI_REQUIRE_D1_CATALOG=1`` fails instead of silently
    falling back.
    """

    if context is None or not hasattr(context, "state"):
        raise TypeError("load_catalog requires an explicit BuildContext")
    state = context.state
    d1_catalog = load_d1_catalog(state)
    if d1_catalog is not None:
        cat, series = d1_catalog
        return _validate(CatalogView(
            CAT=cat,
            SERIES=series,
            NEW_PRODUCT_COUNT=sum(1 for item in series.values() if item.get("manualNew")),
            CATALOG_SOURCE="d1",
            GALLERY={},
            LO_MODELS=frozenset(),
            LO_PRODUCTS=(),
            add_gallery_references=_legacy_disabled,
            add_lo_products=_legacy_disabled,
            gallery_catalog_cards=_legacy_disabled,
            gallery_detail=_legacy_disabled,
            gallery_labels={},
            lo_catalog_cards=_legacy_disabled,
            lo_detail=_legacy_disabled,
        ))

    if os.environ.get("XUYI_REQUIRE_D1_CATALOG") == "1":
        raise RuntimeError(
            "Production release requires the complete D1 catalog projection; "
            "refresh the authenticated snapshot instead of using legacy catalog files"
        )

    # No authenticated projection means explicit offline/migration mode. The
    # adapter is imported and evaluated here, not at module import time.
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

    root = getattr(context, "root", None)
    cat, series, new_product_count = load_legacy_catalog(root, state)
    return _validate(CatalogView(
        CAT=cat,
        SERIES=series,
        NEW_PRODUCT_COUNT=new_product_count,
        CATALOG_SOURCE="legacy-offline",
        GALLERY=GALLERY,
        LO_MODELS=LO_MODELS,
        LO_PRODUCTS=tuple(LO_PRODUCTS),
        add_gallery_references=add_gallery_references,
        add_lo_products=add_lo_products,
        gallery_catalog_cards=gallery_catalog_cards,
        gallery_detail=gallery_detail,
        gallery_labels=gallery_labels,
        lo_catalog_cards=lo_catalog_cards,
        lo_detail=lo_detail,
    ))


def compatibility_catalog() -> CatalogView:
    """Resolve the old global-style view for migration tools and old tests.

    This is deliberately not used by the formal static render chain. Keeping
    it lazy lets legacy callers survive while making import order harmless.
    """

    from build_context import get_build_context

    return load_catalog(get_build_context())


_COMPAT_NAMES = {
    "CAT", "SERIES", "NEW_PRODUCT_COUNT", "CATALOG_SOURCE", "GALLERY",
    "LO_MODELS", "LO_PRODUCTS", "add_gallery_references", "add_lo_products",
    "gallery_catalog_cards", "gallery_detail", "gallery_labels", "lo_catalog_cards",
    "lo_detail",
}


def __getattr__(name: str) -> Any:
    if name in _COMPAT_NAMES:
        return getattr(compatibility_catalog(), name)
    raise AttributeError(name)


__all__ = ["CatalogView", "load_catalog", "compatibility_catalog"]

