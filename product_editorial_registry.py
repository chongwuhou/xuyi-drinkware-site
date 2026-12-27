"""Canonical product-editorial rule registry.

The reviewed source bundles retain their historical audit identifiers, but
production route handlers import this registry rather than knowing cohort or
phase module names. This is an import boundary, not a second content source.
"""

from product_editorial_openings import editor_intro
from product_factual_sections import apply as verified_sku_sections
from product_material_performance import inject as inject_materials

__all__ = ["editor_intro", "verified_sku_sections", "inject_materials"]

