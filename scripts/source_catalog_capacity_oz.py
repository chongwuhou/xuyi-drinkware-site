"""Compatibility facade for the split catalog source pipeline.

New production code should import the owning module directly:
``catalog_capacity``, ``catalog_source_facts``, ``catalog_seo`` or
``catalog_enrichment``. This facade remains for older scripts and tests.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.catalog_capacity import *
from scripts.catalog_source_facts import *
from scripts.catalog_seo import *
from scripts.catalog_seo import _seo_kind
from scripts.catalog_enrichment import *
