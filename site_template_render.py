"""Shared HTML partial and asset rendering primitives."""

from __future__ import annotations

import html
from functools import lru_cache

from build_context import BUILD_OUTPUT_DIR, ROOT


TEMPLATE_NAMES = {
    "shell", "header", "footer", "sidebar", "home", "listing", "content", "static",
    "product-card", "category-card", "page-intro", "catalog-filter", "catalog-pagination",
    "faq-list", "product-spec", "product-thumbnails", "product-benefit", "product-overview",
    "contact-form", "section-heading", "head", "process-step",
}


@lru_cache(maxsize=8)
def read_template(name: str) -> str:
    if name not in TEMPLATE_NAMES:
        raise ValueError("Unknown site partial")
    return (ROOT / "templates" / "site" / (name + ".html")).read_text(encoding="utf-8").rstrip("\n")


def render_template(name: str, **parts: str) -> str:
    template = read_template(name)
    for key, value in parts.items():
        template = template.replace("{{" + key + "}}", value)
    if "{{" in template or "}}" in template:
        raise ValueError("Unfilled template placeholder: " + name)
    return template


def e(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def photo(src: str, alt: str, loading: str = "lazy", aspect_ratio: str | None = None) -> str:
    from product_source_identity import GENERIC_ALT

    if src in GENERIC_ALT:
        alt = GENERIC_ALT[src]
    allowed = {
        "4/3": ("4 / 3", "1200", "900"),
        "3/2": ("3 / 2", "1200", "800"),
        "16/9": ("16 / 9", "1200", "675"),
    }
    sizing = (
        ' style="aspect-ratio:' + allowed[aspect_ratio][0] + '" width="'
        + allowed[aspect_ratio][1] + '" height="' + allowed[aspect_ratio][2] + '"'
        if aspect_ratio in allowed else ""
    )
    return f'<img src="{e(src)}" alt="{e(alt)}" loading="{loading}" decoding="async"{sizing}>'


def write(path: str, content: str) -> None:
    output = ROOT / BUILD_OUTPUT_DIR / path
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content, encoding="utf-8")

