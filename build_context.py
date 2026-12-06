"""Canonical build context for one XUYI static release.

This module owns only build identity and the authenticated D1/CMS snapshot.
It deliberately does not render HTML, apply SEO transforms, or write output.
Compatibility imports remain in site_context.py while production modules
migrate to this owner.
"""

from __future__ import annotations

import json
import hashlib
import os
from collections.abc import Iterator, MutableMapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from locale_registry import approved_locales

ROOT = Path(__file__).resolve().parent


def load_build_state() -> dict[str, Any]:
    """Load and validate the one snapshot used by a clean build."""

    snapshot_path = os.environ.get("XUYI_BUILD_SNAPSHOT", "")
    if not snapshot_path:
        return {}
    path = Path(snapshot_path).resolve()
    if not path.is_file():
        raise RuntimeError("Missing XUYI build snapshot")
    state = json.loads(path.read_text(encoding="utf-8"))
    if state.get("site") != "xuyi-drinkware-site" or state.get("schemaVersion") != 1:
        raise RuntimeError("Refusing build snapshot from another project")
    return state

@dataclass(frozen=True)
class BuildContext:
    """Validated inputs for one static build.

    The renderer modules still expose the historic mutable dictionaries below
    for test and compatibility callers.  They are projections of this one
    context, not separate sources of truth.  New code should receive or read
    ``BUILD_CONTEXT`` instead of reconstructing snapshot-derived maps.
    """

    root: Path
    state: dict[str, Any]
    languages: list[dict[str, Any]]
    output_dir: str
    page_overrides: dict[str, dict[str, Any]]
    product_overrides: dict[str, Any]
    brand_config: dict[str, Any]
    body_overrides: dict[str, str]
    navigation_config: dict[str, Any]
    site_config: dict[str, Any] = field(default_factory=dict)
    site_origin: str = ""
    indexing_approved: bool = False
    asset_version: str = ""

    @classmethod
    def from_environment(cls) -> "BuildContext":
        state = load_build_state()
        output_dir = os.environ.get("XUYI_OUTPUT_DIR", ".")
        if output_dir not in (".", "dist"):
            raise ValueError("XUYI_OUTPUT_DIR must be . or dist")
        config_path = ROOT / "deployment" / "site.config.json"
        site_config = json.loads(config_path.read_text(encoding="utf-8"))
        site = site_config.get("site") or {}
        site_origin = str(site.get("origin") or "").rstrip("/")
        if not site_origin:
            raise RuntimeError("Missing site.origin in deployment/site.config.json")
        assets = []
        for name in ("site.css", "site-settings.css"):
            asset = ROOT / "assets" / name
            if asset.is_file():
                assets.append(asset.read_bytes())
        asset_version = hashlib.sha256(b"\0".join(assets)).hexdigest()[:12]
        return cls(
            root=ROOT,
            state=state,
            languages=approved_locales(state, require_resources=False) if state else [],
            output_dir=output_dir,
            page_overrides={
                str(value.get("route")): value
                for value in state.get("pages", [])
                if isinstance(value, dict)
            },
            product_overrides={
                str(value.get("model")): value.get("content", {})
                for value in state.get("products", [])
                if isinstance(value, dict)
            },
            brand_config=state.get("brand") or {},
            body_overrides={
                str(record.get("route")): record.get("mainHtml", "")
                for record in state.get("pageBodies", [])
                if isinstance(record, dict)
            },
            navigation_config=state.get("navigationConfig") or {},
            site_config=site_config,
            site_origin=site_origin,
            indexing_approved=site.get("indexingApproved") is True,
            asset_version=asset_version,
        )


_CONTEXT: BuildContext | None = None


def get_build_context() -> BuildContext:
    """Load one validated context on first use, never during module import."""

    global _CONTEXT
    if _CONTEXT is None:
        _CONTEXT = BuildContext.from_environment()
    return _CONTEXT


def reset_build_context_for_tests() -> None:
    """Clear the process cache for isolated offline tests."""

    global _CONTEXT
    _CONTEXT = None


class _LazyContext:
    """Compatibility object that defers context creation until attribute use."""

    def __getattr__(self, name: str):
        return getattr(get_build_context(), name)


class _LazyMapping(MutableMapping[str, Any]):
    """Mutable mapping projection for legacy test/admin imports."""

    def __init__(self, attribute: str):
        self.attribute = attribute

    def _mapping(self) -> MutableMapping[str, Any]:
        return getattr(get_build_context(), self.attribute)

    def __getitem__(self, key: str) -> Any:
        return self._mapping()[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self._mapping()[key] = value

    def __delitem__(self, key: str) -> None:
        del self._mapping()[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._mapping())

    def __len__(self) -> int:
        return len(self._mapping())


class _LazyValue:
    """Sequence/value projection used only by compatibility imports."""

    def __init__(self, attribute: str):
        self.attribute = attribute

    def _value(self):
        return getattr(get_build_context(), self.attribute)

    def __iter__(self):
        return iter(self._value())

    def __len__(self):
        return len(self._value())

    def __getitem__(self, item):
        return self._value()[item]

    def __bool__(self):
        return bool(self._value())

    def __str__(self):
        return str(self._value())

    def __fspath__(self):
        return os.fspath(self._value())


# Explicit compatibility surface. New production modules should call
# get_build_context() and pass the result to domain owners; these projections
# remain solely for the stable site_renderer/site_context/test contract.
BUILD_CONTEXT = _LazyContext()
BUILD_STATE = _LazyMapping("state")
BUILD_LANGUAGES = _LazyValue("languages")
PAGE_OVERRIDES = _LazyMapping("page_overrides")
PRODUCT_OVERRIDES = _LazyMapping("product_overrides")
BRAND_CONFIG = _LazyMapping("brand_config")
BODY_OVERRIDES = _LazyMapping("body_overrides")
BUILD_OUTPUT_DIR = os.environ.get("XUYI_OUTPUT_DIR", ".")

