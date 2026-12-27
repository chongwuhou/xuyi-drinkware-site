#!/usr/bin/env python3
"""Prove the production shell follows the explicit D1 navigation context."""

from pathlib import Path
import ast
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build_context import BuildContext
import site_shell_navigation as shell


config = {
    "schemaVersion": 1,
    "productColumns": [
        {"heading": "D1 Collections", "image": "/media/shared/nav.webp", "links": [{"label": "D1 Models", "url": "/products/"}]},
        {"heading": "D1 Features", "image": "/media/shared/nav.webp", "links": [{"label": "D1 Feature", "url": "/features/flip-top/"}]},
        {"heading": "D1 Uses", "image": "/media/shared/nav.webp", "links": [{"label": "D1 Use", "url": "/applications/gym-sports/"}]},
        {"heading": "D1 OEM", "image": "/media/shared/nav.webp", "links": [{"label": "D1 OEM", "url": "/capabilities/oem-odm/"}]},
    ],
    "miniMenus": {
        "Capabilities": [{"label": "D1 Capability", "url": "/capabilities/custom-logo/"}],
        "Why Us": [{"label": "D1 Trust", "url": "/quality-control/"}],
    },
}
state = {"navigation": [
    {"id": "home", "parent_id": "", "label": "Start", "url": "/", "sort_order": 10},
    {"id": "products", "parent_id": "", "label": "D1 Product Menu", "url": "/products/", "sort_order": 20},
    {"id": "faq", "parent_id": "", "label": "D1 FAQ", "url": "/faq/", "sort_order": 80},
]}
context = BuildContext(
    root=ROOT,
    state=state,
    languages=[{"code": "en", "nativeName": "English"}],
    output_dir=".",
    page_overrides={},
    product_overrides={},
    brand_config={},
    body_overrides={},
    navigation_config=config,
)

first = shell.header(context)
assert "D1 Collections" in first and "D1 OEM" in first
assert ">D1 Product Menu<" in first and ">D1 FAQ<" in first
changed = shell.header(
    BuildContext(
        root=ROOT,
        state=state,
        languages=context.languages,
        output_dir=".",
        page_overrides={},
        product_overrides={},
        brand_config={},
        body_overrides={},
        navigation_config={**config, "productColumns": [{**config["productColumns"][0], "heading": "Changed D1"}] + config["productColumns"][1:]},
    )
)
assert "Changed D1" in changed and "D1 Collections" not in changed

tree = ast.parse((ROOT / "site_shell_navigation.py").read_text(encoding="utf-8"))
top_level_reads = [
    node for node in tree.body
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
    and isinstance(node.value.func, ast.Attribute) and node.value.func.attr == "read_text"
]
assert not top_level_reads, "site shell must not read navigation JSON at import time"
print("XUYI_D1_NAVIGATION_SOURCE_PASSED", 4, "checks")

