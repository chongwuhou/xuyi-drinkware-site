"""Temporary adapter for catalog sources awaiting D1 projection.

New rendering code imports this module instead of importing ``lo_catalog`` or
``gallery_catalog`` directly. It gives the migration boundary one explicit
replacement point after the authenticated D1 catalog projection is confirmed.
"""

from lo_catalog import LO_MODELS, LO_PRODUCTS, add_products as add_lo_products
from lo_catalog import catalog_cards as lo_catalog_cards
from lo_catalog import detail as lo_detail
from gallery_catalog import GALLERY, LABELS as gallery_labels
from gallery_catalog import add_products as add_gallery_references
from gallery_catalog import catalog_cards as gallery_catalog_cards
from gallery_catalog import detail as gallery_detail

__all__ = [
    "GALLERY", "LO_MODELS", "LO_PRODUCTS", "add_gallery_references",
    "add_lo_products", "gallery_catalog_cards",
    "gallery_detail", "gallery_labels", "lo_catalog_cards", "lo_detail",
]
