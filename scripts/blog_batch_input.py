"""Input, locale and content contracts for a reviewed Blog batch."""

from __future__ import annotations

import base64
import json
from pathlib import Path

from blog_batch_transport import request_json
from blog_html_contract import (
    BLOG_UI_KEYS,
    validate_blog_html_contract,
    validate_localized_blocks,
)


BLOG_BYLINES = {
    "en": "By XUYI Bottles · Product Sourcing Editorial Team",
    "es": "Por XUYI Bottles · Equipo editorial de abastecimiento de productos",
    "pt": "Por XUYI Bottles · Equipa editorial de aprovisionamento de produtos",
    "ru": "XUYI Bottles · Редакционная команда по подбору продукции",
    "tr": "XUYI Bottles · Ürün tedarik editör ekibi",
}


def esc(value):
    import html

    return html.escape(str(value or ""), quote=True)


def ui(data, key, fallback):
    return str((data.get("ui") or {}).get(key) or fallback)


def public_locale_config():
    config = request_json("/api/site-settings")
    languages = config.get("languages") or {}
    source = str(languages.get("sourceLocale") or "en")
    items = languages.get("items") or []
    public_items = [item for item in items if item.get("public") is not False]
    prefixes = {}
    for item in public_items:
        code = str(item.get("code"))
        raw_prefix = str(item.get("pathPrefix") or "")
        prefixes[code] = "" if code == source else (
            raw_prefix if raw_prefix.startswith("/") else "/" + (raw_prefix or code)
        )
    if source not in prefixes:
        prefixes[source] = ""
    targets = [code for code in prefixes if code != source]
    if not targets:
        raise SystemExit("No published target languages found in D1 configuration")
    return source, prefixes, targets


def resolve_media(media, batch_path):
    """Resolve local media into upload payloads without writing R2."""

    result = []
    root = Path(batch_path).resolve().parent.parent
    for item in media:
        row = dict(item)
        candidate = None
        if row.get("sourcePath"):
            source_path = str(row["sourcePath"]).replace("\\", "/")
            candidate = Path(source_path)
            if not candidate.is_absolute():
                candidate = root / candidate
            if not row.get("contentBase64"):
                row["contentBase64"] = base64.b64encode(candidate.read_bytes()).decode("ascii")
            if not row.get("contentType") and candidate.suffix.lower() == ".webp":
                row["contentType"] = "image/webp"
        if row.get("contentType") != "image/webp":
            raise ValueError(
                "reviewed Blog media must declare contentType=image/webp: "
                + str(row.get("path") or "")
            )
        row.pop("sourcePath", None)
        result.append(row)
    return result


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _assert_no_repeated_long_paragraphs(sections, slug, locale):
    """Reject repeated boilerplate before it can be written to D1."""

    seen = set()
    for index, section in enumerate(sections or [], 1):
        paragraph = str(section.get("paragraph") or "") if isinstance(section, dict) else ""
        for part in paragraph.split("\n\n"):
            normalized = " ".join(part.split()).strip().casefold()
            if len(normalized) >= 80 and normalized in seen:
                raise ValueError(f"{slug} {locale} repeats a long paragraph in section {index}")
            if normalized:
                seen.add(normalized)


def validate_source_post(post, targets):
    """Validate the exact object shape accepted by the D1 batch endpoint."""

    slug = str(post.get("slug") or "")
    required = (
        "slug", "title", "description", "intro", "cover", "updated", "publishedAt",
        "sections", "checklist", "faqs", "related", "product_notes",
        "buyerDecisionTable", "evidence",
    )
    missing = [key for key in required if key not in post]
    if missing:
        raise ValueError(slug + " missing " + ", ".join(missing))
    if not slug or not all(
        _nonempty(post.get(key))
        for key in ("title", "description", "intro", "cover", "updated", "publishedAt")
    ):
        raise ValueError(slug + " has incomplete required text fields")

    sections = post.get("sections")
    if not isinstance(sections, list) or len(sections) != 7:
        raise ValueError(slug + " must have exactly 7 source sections")
    for index, section in enumerate(sections, 1):
        if not isinstance(section, dict) or not _nonempty(section.get("heading")) or not _nonempty(section.get("paragraph")):
            raise ValueError(f"{slug} section {index} must be an object with heading and paragraph")
        if len(section["paragraph"].strip()) < 650:
            raise ValueError(f"{slug} section {index} paragraph must be at least 650 characters")
    _assert_no_repeated_long_paragraphs(sections, slug, "en")

    checklist = post.get("checklist")
    if not isinstance(checklist, list) or len(checklist) != 10 or not all(_nonempty(item) for item in checklist):
        raise ValueError(slug + " must have exactly 10 non-empty checklist items")
    faqs = post.get("faqs")
    if not isinstance(faqs, list) or len(faqs) != 4 or any(
        not isinstance(item, dict) or not _nonempty(item.get("question")) or not _nonempty(item.get("answer"))
        for item in faqs
    ):
        raise ValueError(slug + " FAQs must be 4 objects with question and answer")
    related = post.get("related")
    if not isinstance(related, list) or len(related) != 3 or len(set(related)) != 3 or not all(_nonempty(item) for item in related):
        raise ValueError(slug + " must have 3 unique related slugs")

    notes = post.get("product_notes")
    if not isinstance(notes, list) or len(notes) != 3:
        raise ValueError(slug + " must have exactly 3 product notes")
    for note in notes:
        if not isinstance(note, dict) or not _nonempty(str(note.get("sku") or "")):
            raise ValueError(slug + " product notes must identify a SKU")
        labels, texts = note.get("label") or {}, note.get("text") or {}
        for locale in ["en", *targets]:
            if not _nonempty(labels.get(locale)) or str(texts.get(locale) or "").count("{product}") != 1:
                raise ValueError(slug + " product note is incomplete for " + locale)

    table = post.get("buyerDecisionTable")
    if not isinstance(table, dict) or not _nonempty(table.get("title")) or not _nonempty(table.get("intro")):
        raise ValueError(slug + " buyerDecisionTable is incomplete")
    if not isinstance(table.get("head"), list) or len(table["head"]) != 3 or not isinstance(table.get("rows"), list) or len(table["rows"]) < 4:
        raise ValueError(slug + " buyerDecisionTable must have 3 headings and 4+ rows")
    if any(not isinstance(row, list) or len(row) != 3 or not all(_nonempty(str(cell)) for cell in row) for row in table["rows"]):
        raise ValueError(slug + " buyerDecisionTable rows must have 3 non-empty cells")

    evidence = post.get("evidence")
    if not isinstance(evidence, dict) or not _nonempty(evidence.get("insight")) or not _nonempty(evidence.get("next_step")) or not isinstance(evidence.get("sources"), list) or len(evidence["sources"]) < 3:
        raise ValueError(slug + " evidence must contain an insight, next step and 3 sources")
    if any(not isinstance(source, dict) or not _nonempty(source.get("label")) or not _nonempty(source.get("url")) for source in evidence["sources"]):
        raise ValueError(slug + " evidence sources must contain labels and URLs")
    if len(json.dumps(post, ensure_ascii=False)) > 100000:
        raise ValueError(slug + " source content exceeds the D1 batch limit")


def validate_translation(data, slug, locale, source_post=None):
    required = ("title", "description", "intro", "category", "coverAlt", "sections", "checklist", "faqs", "matrix", "evidence", "sourceLabels")

    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError(slug + " " + locale + " missing " + ", ".join(missing))
    if not all(_nonempty(data.get(key)) for key in ("title", "description", "intro", "category")):
        raise ValueError(slug + " " + locale + " has incomplete translated header")
    ui_values = data.get("ui")
    if not isinstance(ui_values, dict) or any(not _nonempty(ui_values.get(key)) for key in BLOG_UI_KEYS):
        raise ValueError(slug + " " + locale + " must provide every localized Blog UI label")
    sections = data.get("sections")
    if not isinstance(sections, list) or len(sections) != 7 or any(
        not isinstance(section, dict) or not _nonempty(section.get("heading")) or len(str(section.get("paragraph") or "").strip()) < 120
        for section in sections
    ):
        raise ValueError(slug + " " + locale + " sections must be 7 translated objects")
    checklist, faqs = data.get("checklist"), data.get("faqs")
    if locale != "en" and isinstance(source_post, dict):
        source_faqs = source_post.get("faqs") or []
        source_checklist = source_post.get("checklist") or []
        validate_localized_blocks(
            source_faqs,
            faqs,
            source_checklist,
            checklist,
            slug=slug,
            locale=locale,
        )

    if not isinstance(checklist, list) or len(checklist) != 10 or not all(_nonempty(item) for item in checklist):
        raise ValueError(slug + " " + locale + " must have exactly 10 checklist items")
    if not isinstance(faqs, list) or len(faqs) != 4 or any(
        not isinstance(item, dict) or not _nonempty(item.get("question")) or not _nonempty(item.get("answer"))
        for item in faqs
    ):
        raise ValueError(slug + " " + locale + " FAQs must be 4 translated objects")
    _assert_no_repeated_long_paragraphs(sections, slug, locale)
    matrix = data.get("matrix")
    if not isinstance(matrix, dict) or not _nonempty(matrix.get("title")) or not _nonempty(matrix.get("intro")) or not isinstance(matrix.get("head"), list) or len(matrix["head"]) != 3 or not isinstance(matrix.get("rows"), list) or len(matrix["rows"]) < 4:
        raise ValueError(slug + " " + locale + " decision matrix is incomplete")
    evidence = data.get("evidence")
    if not isinstance(evidence, dict) or not _nonempty(evidence.get("insight")) or not _nonempty(evidence.get("next_step")) or not isinstance(evidence.get("sources"), list) or len(evidence["sources"]) < 3:
        raise ValueError(slug + " " + locale + " evidence is incomplete")
    if not isinstance(data.get("sourceLabels"), list) or len(data["sourceLabels"]) < 3 or not all(_nonempty(item) for item in data["sourceLabels"]):
        raise ValueError(slug + " " + locale + " source labels are incomplete")


def build_batch_payload(document, source_locale, prefixes, targets, batch_path, render_post):
    """Validate every row, render every locale, and return the D1/R2 payload."""

    rows = document.get("posts", []) if isinstance(document, dict) else document
    media = document.get("media", []) if isinstance(document, dict) else []
    if not isinstance(rows, list) or not rows:
        raise SystemExit("source must contain a non-empty posts list")
    posts, translations, cards = [], [], []
    for source in rows:
        validate_source_post(source, targets)
        content = {k: v for k, v in source.items() if k not in {"locales", "localized_related"}}
        posts.append({"slug": source["slug"], "publishedAt": source["publishedAt"], "post": content})
        locales = source.get("locales") or {}
        if set(locales) != set(targets):
            raise ValueError(source["slug"] + " locale set mismatch; D1 configured targets are " + ",".join(targets))
        related_map = source.get("localized_related") or {}
        for locale in targets:
            data = dict(locales[locale])
            validate_translation(data, source["slug"], locale, source)
            data["related"] = []
            for related_slug in source["related"]:
                item = (related_map.get(locale) or {}).get(related_slug)
                if not item:
                    raise ValueError(source["slug"] + " missing related translation " + locale + " " + related_slug)
                data["related"].append({"slug": related_slug, "title": item["title"], "description": item["description"]})
            main, card = render_post(source, locale, data, prefixes, source_locale)
            reviewed_evidence = source.get("editorialEvidence") or source.get("evidence") or {}
            expected_primary_sources = [
                str(item.get("url") or "").strip()
                for item in (reviewed_evidence.get("sources") or [])
                if isinstance(item, dict) and str(item.get("url") or "").strip()
            ]
            if len(expected_primary_sources) != 3:
                raise ValueError(source["slug"] + " must provide exactly 3 reviewed primary source URLs")
            validate_blog_html_contract(
                main,
                slug=source["slug"],
                locale=locale,
                locale_prefix=prefixes.get(locale, "/" + locale),
                expected_related_slugs=[item["slug"] for item in data["related"]],
                expected_primary_source_urls=expected_primary_sources,
                expected_product_skus=[note["sku"] for note in source.get("product_notes", [])],
                expected_faq_pairs=[
                    (str(item["question"]).strip(), str(item["answer"]).strip())
                    for item in data.get("faqs", [])
                ],
                require_faq_schema=False,
            )
            expected_faqs = len(data.get("faqs", []))
            expected_byline = '<p class="blog-author-byline"><a rel="author" href="' + prefixes.get(locale, "/" + locale) + '/about/">'
            if (
                main.count('class="blog-section"') != 7
                or main.count('class="blog-editorial__product-link"') != 3
                or main.count('class="blog-related__item"') != 3
                or main.count('class="blog-buyer-matrix"') != 1
                or main.count("<details>") != expected_faqs
                or "<summary></summary><p></p>" in main
                or main.count('class="blog-author-byline"') != 1
                or expected_byline not in main
            ):
                raise ValueError(source["slug"] + " " + locale + " HTML contract failed: FAQ/byline/content")
            translations.append({"route": "/blog/" + source["slug"] + "/", "locale": locale, "title": data["title"], "description": data["description"], "mainHtml": main})
            cards.append({"slug": source["slug"], "locale": locale, "html": card})
    return {
        "posts": posts,
        "translations": translations,
        "indexCards": cards,
        "media": resolve_media(media, batch_path),
    }

