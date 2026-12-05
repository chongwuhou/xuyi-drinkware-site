#!/usr/bin/env python3
"""Guard the consolidated product editorial source boundary."""

from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = json.loads((ROOT / "data/product-editorial-modules.json").read_text(encoding="utf8"))
assert BUNDLE["site"] == "xuyi-drinkware-site"
assert BUNDLE["schemaVersion"] == 1
assert set(BUNDLE["openings"]) == {
    "pilot", "phase2-6", "phase2-next14", "phase3-next14", "phase4-next14",
    "phase5-next14", "phase6-lo8", "phase7-g8", "phase8-last3",
}
assert set(BUNDLE["volumeSeoBaselines"]) == {"en", "es", "pt", "ru", "tr"}
assert BUNDLE["pendingFactoryFactVerification"]["items"]

production = []
for path in ROOT.rglob("*"):
    if not path.is_file() or ".git" in path.parts or "data/archive" in path.as_posix():
        continue
    if path.suffix not in {".py", ".js", ".mjs", ".yml", ".yaml"} or path.name.startswith("test_"):
        continue
    text = path.read_text(encoding="utf8", errors="ignore")
    if re.search(r"data/(?:phase\d|pilot-20|product-(?:10|20)-module|volume-oz-cms-baseline|product-identity-d1|transparent-variant-title|no-volume-source)", text):
        production.append(path.relative_to(ROOT).as_posix())
    if "data/blog-guides.json" in text:
        production.append(path.relative_to(ROOT).as_posix())
    if "data/product-editorial-modules.json" in text and path.name not in {"product_editorial_source.py", "migrate_product_editorial_source.py"}:
        production.append(path.relative_to(ROOT).as_posix())
assert not production, "archived product/Blog inputs still referenced: " + ", ".join(production)

source = (ROOT / "product_editorial_source.py").read_text(encoding="utf8")
assert "XUYI_BUILD_SNAPSHOT" in source
assert "productEditorial" in source
assert "XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING" in source

print("XUYI_PRODUCT_EDITORIAL_SOURCE_PASSED", len(BUNDLE["openings"]), "opening cohorts")

