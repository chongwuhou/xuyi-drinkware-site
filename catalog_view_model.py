"""Compatibility exports for the canonical :mod:`catalog_repository`.

New production code must import ``catalog_repository``.  This module remains
only for older tests and maintenance tools while the repository is migrated.
"""

from catalog_repository import CAT, NEW_PRODUCT_COUNT, SERIES

__all__ = ["CAT", "SERIES", "NEW_PRODUCT_COUNT"]
