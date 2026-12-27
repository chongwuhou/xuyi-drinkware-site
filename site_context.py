"""Compatibility exports for the canonical build context.

New production modules import ``build_context`` directly. This stable facade
keeps existing tests and older helper scripts working without creating a
second snapshot or another set of mutable state.
"""

from build_context import (
    BODY_OVERRIDES,
    BRAND_CONFIG,
    BUILD_CONTEXT,
    BUILD_LANGUAGES,
    BUILD_OUTPUT_DIR,
    BUILD_STATE,
    PAGE_OVERRIDES,
    PRODUCT_OVERRIDES,
    ROOT,
    BuildContext,
    load_build_state,
)

__all__ = [
    "BODY_OVERRIDES",
    "BRAND_CONFIG",
    "BUILD_CONTEXT",
    "BUILD_LANGUAGES",
    "BUILD_OUTPUT_DIR",
    "BUILD_STATE",
    "PAGE_OVERRIDES",
    "PRODUCT_OVERRIDES",
    "ROOT",
    "BuildContext",
    "load_build_state",
]
