#!/usr/bin/env python3
"""Current Blog SEO contract.

This is the maintained release regression suite. Historical phase batches may
still be audited explicitly, but the normal release gate must validate the
current D1-backed artifact instead of importing a dated batch test.
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SNAPSHOT = ROOT / "_local_ops" / "build-snapshot.json"
JSONLD = re.compile(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.I | re.S)
IMG = re.compile(r"<img\b[^>]*>", re.I)
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"

# These are maintained regression guards, not a dated migration batch.  A
# corrected page must pass this gate in every future build; the old phase test
# remains available only for explicit historical audits.
BAD_TRANSLATION_FRAGMENTS = {
    "es": ("gorras deportivas",),
    "pt": ("especificar it", "depende depende"),
    "ru": ("спортивных кепок", "оба понятны, но не являются синонимами"),
    "tr": ("anlaşılır olabilir",),
}


def attr(tag: str, key: str):
    return re.search(r"\b" + re.escape(key) + r'=["\']([^"\']+)["\']', tag, re.I)


def schema_nodes(document: str) -> list[dict]:
    nodes = []
    for match in JSONLD.finditer(document):
        try:
            data = json.loads(match.group(1))
        except (ValueError, TypeError):
            continue
        values = data.get("@graph", []) if isinstance(data, dict) and isinstance(data.get("@graph"), list) else [data]
        nodes.extend(item for item in values if isinstance(item, dict))
    return nodes


def assert_no_known_bad_translation_fragments(code: str, document: str) -> None:
    lowered = document.casefold()
    for fragment in BAD_TRANSLATION_FRAGMENTS.get(code, ()):
        assert fragment.casefold() not in lowered, (code, "known translation fragment", fragment)


def main() -> None:
    state = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    published = [
        str(row.get("slug"))
        for row in state.get("blogPosts", [])
        if isinstance(row, dict) and row.get("status") == "published"
    ]
    assert published and len(published) == len(set(published)), "D1 published Blog set is invalid"
    manifest = json.loads((DIST / "locale-manifest.json").read_text(encoding="utf-8"))
    locales = manifest.get("locales") or []
    assert locales, "Locale manifest is empty"
    sitemap = ET.parse(DIST / "sitemap.xml").getroot()
    sitemap_rows = {
        item.find(NS + "loc").text: item
        for item in sitemap
        if item.find(NS + "loc") is not None
    }
    checked = 0
    image_count = 0
    localized_keywords = {}
    citation_pages = 0

    for language in locales:
        code = str(language.get("code") or "")
        prefix = str(language.get("pathPrefix") or "")
        root = DIST / (prefix if prefix else ".") / "blog"
        for slug in published:
            page = root / slug / "index.html"
            assert page.is_file(), (code, slug, "missing static Blog page")
            document = page.read_text(encoding="utf-8")
            assert_no_known_bad_translation_fragments(code, document)
            parsed = schema_nodes(document)
            article = [item for item in parsed if item.get("@type") in {"BlogPosting", "Article"}]
            assert len(article) == 1 and str(article[0].get("keywords") or "").strip(), (code, slug, "Blog keywords")
            localized_keywords[(code, slug)] = str(article[0]["keywords"]).strip()
            breadcrumb = [item for item in parsed if item.get("@type") == "BreadcrumbList"]
            assert len(breadcrumb) == 1 and len(breadcrumb[0].get("itemListElement") or []) >= 3, (
                code, slug, "BreadcrumbList"
            )
            section = re.search(
                r'<section\b[^>]*class=["\'][^"\']*\bblog-faq\b[^"\']*["\'][^>]*>(.*?)</section>',
                document,
                re.I | re.S,
            )
            pairs = re.findall(
                r"<details\b[^>]*>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>",
                section.group(1),
                re.I | re.S,
            ) if section else []
            faq = [item for item in parsed if item.get("@type") == "FAQPage"]
            assert len(pairs) >= 4 and len(faq) == 1 and len(faq[0].get("mainEntity") or []) == len(pairs), (
                code, slug, "visible FAQ and FAQPage"
            )
            if any(marker in document for marker in ('id="primary-sources"', 'id="source-reviewed-deep-dive"')):
                assert isinstance(article[0].get("citation"), list) and article[0]["citation"], (
                    code, slug, "citation"
                )
                citation_pages += 1
            cover = re.search(
                r'<(?:div|figure)\b[^>]*class=["\'][^"\']*\bblog-(?:detail|editorial)__cover\b[^"\']*["\'][^>]*>\s*(<img\b[^>]*>)',
                document,
                re.I | re.S,
            )
            assert cover, (code, slug, "Blog cover")
            tag = cover.group(1)
            assert attr(tag, "loading") and attr(tag, "loading").group(1).lower() == "eager", (
                code, slug, "cover loading"
            )
            assert attr(tag, "width") and attr(tag, "height"), (code, slug, "cover geometry")
            for image in IMG.findall(document.split("</main>", 1)[0]):
                assert attr(image, "width") and attr(image, "height"), (code, slug, "image geometry")
                image_count += 1
            url = "https://xuyibottles.com/" + (prefix + "/" if prefix else "") + "blog/" + slug + "/"
            item = sitemap_rows.get(url)
            assert item is not None and item.find(NS + "lastmod") is not None, (code, slug, "sitemap lastmod")
            checked += 1

    for language in locales:
        code = str(language.get("code") or "")
        if code == "en":
            continue
        for slug in published:
            assert localized_keywords[(code, slug)] != localized_keywords[("en", slug)], (
                code, slug, "English Blog keywords inherited"
            )
    print(
        "CURRENT_BLOG_SEO_PASSED",
        checked,
        "localized_blog_pages",
        "FAQ/Breadcrumb",
        "images",
        image_count,
        "citation_pages",
        citation_pages,
    )


if __name__ == "__main__":
    main()

