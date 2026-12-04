"""Sitemap dates prefer history and use the fixed three-per-day fallback."""

import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))

from sitemap_modification import fallback_lastmods, source_lastmod


assert source_lastmod("/collections/two-way-drinking-cups/") == "2026-11-05"
fallback = fallback_lastmods([
    "/products/unknown-a/", "/products/unknown-b/", "/products/unknown-c/",
    "/products/unknown-d/", "/collections/unknown-e/",
    "/privacy-policy/",
])
assert fallback["/products/unknown-a/"] == "2026-12-04"
assert fallback["/products/unknown-b/"] == "2026-12-03"
assert fallback["/products/unknown-c/"] == "2026-12-03"
assert fallback["/products/unknown-d/"] == "2026-12-03"
assert fallback["/collections/unknown-e/"] == "2026-12-04"
assert fallback["/privacy-policy/"] == "2026-12-04"
print("XUYI_SITEMAP_LASTMOD_POLICY_PASSED", len(fallback))

