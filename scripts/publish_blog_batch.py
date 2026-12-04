#!/usr/bin/env python3
"""Publish a reviewed multilingual Blog batch through the D1/R2 CMS route.

The batch is editorial input only. Public language configuration is read from
the site, media is uploaded to R2 before D1 is written, and D1 remains the
runtime source of truth after publication.
"""
from __future__ import annotations

import base64
import html
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

# The workflow executes this file as scripts/publish_blog_batch.py. Add the
# repository root explicitly so the shared, root-owned normalizer is importable
# in both GitHub Actions and local manual runs.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from blog_content_normalization import dedupe_section_paragraphs

ORIGIN = os.environ.get("XUYI_SITE_ORIGIN", "https://xuyibottles.com").rstrip("/")
INTENT = "explicit-owner-approval"
BLOG_BYLINES = {
    "en": "By XUYI Bottles · Product Sourcing Editorial Team",
    "es": "Por XUYI Bottles · Equipo editorial de abastecimiento de productos",
    "pt": "Por XUYI Bottles · Equipa editorial de aprovisionamento de produtos",
    "ru": "XUYI Bottles · Редакционная команда по подбору продукции",
    "tr": "XUYI Bottles · Ürün tedarik editör ekibi",
}


def esc(value):
    return html.escape(str(value or ""), quote=True)


def ui(data, key, fallback):
    return str((data.get("ui") or {}).get(key) or fallback)


def request_json(path, token=None, payload=None):
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "XUYI-Blog-Batch-Publisher/2.0",
        "x-xuyi-publish-intent": INTENT,
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None if payload is None else json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    request = urllib.request.Request(ORIGIN + path, data=body, method="GET" if body is None else "POST", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        detail = err.read().decode("utf-8", "replace")[:1000]
        raise SystemExit("XUYI request " + path + " HTTP " + str(err.code) + ": " + detail)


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
        prefixes[code] = "" if code == source else (raw_prefix if raw_prefix.startswith("/") else "/" + (raw_prefix or code))
    if source not in prefixes:
        prefixes[source] = ""
    targets = [code for code in prefixes if code != source]
    if not targets:
        raise SystemExit("No published target languages found in D1 configuration")
    return source, prefixes, targets


def resolve_media(media, batch_path):
    result = []
    root = Path(batch_path).resolve().parent.parent
    for item in media:
        row = dict(item)
        candidate = None
        if row.get("sourcePath"):
            # Batch files may be authored on Windows and executed by the
            # Linux GitHub runner.  Normalize before Path() so a backslash is
            # never treated as part of a filename on the runner.
            source_path = str(row["sourcePath"]).replace("\\", "/")
            candidate = Path(source_path)
            if not candidate.is_absolute():
                candidate = root / candidate
            if not row.get("contentBase64"):
                row["contentBase64"] = base64.b64encode(candidate.read_bytes()).decode("ascii")
            if not row.get("contentType") and candidate.suffix.lower() == ".webp":
                row["contentType"] = "image/webp"
        if row.get("contentType") != "image/webp":
            raise ValueError("reviewed Blog media must declare contentType=image/webp: " + str(row.get("path") or ""))
        row.pop("sourcePath", None)
        result.append(row)
    return result


def publish_media(token, media):
    if not media:
        return {"uploaded": [], "kept": []}
    result = request_json("/api/admin/blog-media-batch", token, {"media": media})
    if result.get("success") is not True:
        raise SystemExit("R2 media upload was not confirmed")
    print("XUYI_BLOG_MEDIA_UPLOADED", json.dumps(result, ensure_ascii=False, sort_keys=True))
    return result


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate_source_post(post, targets):
    """Validate the exact object shapes accepted by the D1 batch endpoint.

    This is deliberately stricter than the renderer's compatibility helpers.
    A reviewed batch must fail locally before any R2 upload when an authoring
    tool emits tuple/list FAQs or sections instead of the D1 object shape.
    """
    slug = str(post.get("slug") or "")
    required = ("slug", "title", "description", "intro", "cover", "updated", "publishedAt",
                "sections", "checklist", "faqs", "related", "product_notes",
                "buyerDecisionTable", "evidence")
    missing = [key for key in required if key not in post]
    if missing:
        raise ValueError(slug + " missing " + ", ".join(missing))
    if not slug or not all(_nonempty(post.get(key)) for key in ("title", "description", "intro", "cover", "updated", "publishedAt")):
        raise ValueError(slug + " has incomplete required text fields")

    sections = post.get("sections")
    if not isinstance(sections, list) or len(sections) != 7:
        raise ValueError(slug + " must have exactly 7 source sections")
    for index, section in enumerate(sections, 1):
        if not isinstance(section, dict) or not _nonempty(section.get("heading")) or not _nonempty(section.get("paragraph")):
            raise ValueError(f"{slug} section {index} must be an object with heading and paragraph")
        if len(section["paragraph"].strip()) < 650:
            raise ValueError(f"{slug} section {index} paragraph must be at least 650 characters")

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


def validate_translation(data, slug, locale):
    required = ("title", "description", "intro", "category", "sections", "checklist", "faqs", "matrix", "evidence", "sourceLabels")
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError(slug + " " + locale + " missing " + ", ".join(missing))
    if not all(_nonempty(data.get(key)) for key in ("title", "description", "intro", "category")):
        raise ValueError(slug + " " + locale + " has incomplete translated header")
    sections = data.get("sections")
    if not isinstance(sections, list) or len(sections) != 7 or any(
        not isinstance(section, dict) or not _nonempty(section.get("heading")) or len(str(section.get("paragraph") or "").strip()) < 120
        for section in sections
    ):
        raise ValueError(slug + " " + locale + " sections must be 7 translated objects")
    checklist, faqs = data.get("checklist"), data.get("faqs")
    if not isinstance(checklist, list) or len(checklist) != 10 or not all(_nonempty(item) for item in checklist):
        raise ValueError(slug + " " + locale + " must have exactly 10 checklist items")
    if not isinstance(faqs, list) or len(faqs) != 4 or any(
        not isinstance(item, dict) or not _nonempty(item.get("question")) or not _nonempty(item.get("answer"))
        for item in faqs
    ):
        raise ValueError(slug + " " + locale + " FAQs must be 4 translated objects")
    matrix = data.get("matrix")
    if not isinstance(matrix, dict) or not _nonempty(matrix.get("title")) or not _nonempty(matrix.get("intro")) or not isinstance(matrix.get("head"), list) or len(matrix["head"]) != 3 or not isinstance(matrix.get("rows"), list) or len(matrix["rows"]) < 4:
        raise ValueError(slug + " " + locale + " decision matrix is incomplete")
    evidence = data.get("evidence")
    if not isinstance(evidence, dict) or not _nonempty(evidence.get("insight")) or not _nonempty(evidence.get("next_step")) or not isinstance(evidence.get("sources"), list) or len(evidence["sources"]) < 3:
        raise ValueError(slug + " " + locale + " evidence is incomplete")
    if not isinstance(data.get("sourceLabels"), list) or len(data["sourceLabels"]) < 3 or not all(_nonempty(item) for item in data["sourceLabels"]):
        raise ValueError(slug + " " + locale + " source labels are incomplete")


def localized_product_note(post, locale, prefixes, section_index):
    for note in post.get("product_notes", []):
        if int(note.get("section", -1)) != section_index:
            continue
        pattern = str((note.get("text") or {}).get(locale) or "")
        label = str((note.get("label") or {}).get(locale) or note.get("sku") or "")
        if pattern.count("{product}") != 1:
            raise ValueError("invalid product note " + post["slug"])
        front, back = pattern.split("{product}")
        href = prefixes.get(locale, "/" + locale) + "/products/" + str(note["sku"]) + "/"
        return (' <span class="blog-editorial__product-note" data-editorial-model="' + esc(note["sku"]) + '">' + esc(front)
                + '<a class="blog-editorial__product-link" href="' + href + '">' + esc(label) + '</a>' + esc(back) + '</span>')
    return ""


def main_html(post, locale, data, prefixes, source_locale):
    slug = post["slug"]
    sections = dedupe_section_paragraphs(data["sections"])
    if len(sections) != 7:
        raise ValueError(slug + " must have 7 translated sections")
    def section_parts(section):
        if isinstance(section, dict):
            return str(section.get("heading", "")), str(section.get("paragraph", ""))
        return str(section[0]), str(section[1])
    prefix = prefixes.get(locale, "" if locale == source_locale else "/" + locale)
    body = ('<section class="page-intro"><div class="shell"><div class="breadcrumb"><a href="' + prefix + '/">' + esc(ui(data, "home", "Home"))
            + '</a> / <a href="' + prefix + '/blog/">' + esc(ui(data, "blog", "Blog")) + '</a> / ' + esc(ui(data, "buyingGuide", "Buying Guide")) + '</div>'
            '<span class="eyebrow">' + esc(data["category"]) + '</span><h1>' + esc(data["title"]) + '</h1><p>' + esc(data["description"]) + '</p></div></section>')
    body += ('<section class="section blog-editorial"><div class="shell"><div class="blog-detail__cover"><img src="' + esc(post["cover"]) + '" alt="' + esc(post["coverAlt"]) + '" width="1200" height="800" loading="eager" decoding="async"></div>'
             '<div class="blog-editorial__layout"><aside class="blog-editorial__aside"><div class="blog-toc"><span class="eyebrow">' + esc(ui(data, "inThisGuide", "IN THIS GUIDE"))
             + '</span><nav aria-label="' + esc(ui(data, "articleSections", "Article sections")) + '">')
    for i, section in enumerate(sections):
        heading, _ = section_parts(section)
        body += '<a href="#article-section-' + str(i) + '">' + esc(heading) + '</a>'
    body += ('</nav><a class="blog-toc__quote" href="' + prefix + '/contact/#inquiry">' + esc(ui(data, "discussProject", "Discuss your project →")) + '</a></div></aside><article class="article blog-editorial__body">'
             '<div class="blog-meta"><span>' + esc(data["category"]) + '</span><span><time datetime="' + post["updated"] + '">' + post["updated"] + '</time></span></div>'
             '<p class="blog-author-byline"><a rel="author" href="' + prefix + '/about/">' + esc(ui(data, "authorByline", BLOG_BYLINES.get(locale, BLOG_BYLINES["en"])) ) + '</a></p><p class="blog-lede">' + esc(data["intro"]) + '</p>')
    body += '<div class="blog-takeaway"><strong>' + esc(ui(data, "beforeOrder", "Before releasing a wholesale order")) + '</strong><ul>' + ''.join("<li>" + esc(x) + "</li>" for x in data["checklist"][:3]) + '</ul></div>'
    for i, section in enumerate(sections):
        heading, paragraph = section_parts(section)
        body += '<section class="blog-section" id="article-section-' + str(i) + '"><h2>' + esc(heading) + '</h2><p>' + esc(paragraph) + localized_product_note(post, locale, prefixes, i) + '</p></section>'
    ev = data.get("evidence") or post["evidence"]
    body += ('<section class="blog-evidence" id="primary-sources" aria-labelledby="primary-sources-heading"><span class="eyebrow">' + esc(ui(data, "sourceCheckedNotes", "SOURCE-CHECKED BUYER NOTES"))
             + '</span><h2 id="primary-sources-heading">' + esc(ev["insight"].split(".")[0]) + '</h2><p>' + esc(ev["insight"]) + '</p><p><strong>' + esc(ui(data, "practicalNextStep", "Practical next step:")) + '</strong> ' + esc(ev["next_step"]) + '</p><h3>' + esc(ui(data, "primaryReferences", "Primary references")) + '</h3><ul>')
    for i, ref in enumerate(ev["sources"]):
        label = data["sourceLabels"][i] if i < len(data["sourceLabels"]) else ref["label"]
        body += '<li><a href="' + esc(ref["url"]) + '" target="_blank" rel="noopener noreferrer">' + esc(label) + ' ↗</a></li>'
    body += '</ul><p class="blog-evidence__caveat">' + esc(ui(data, "evidenceCaveat", "These independent references do not certify an XUYI bottle, factory, material or test. Verify the exact model, destination market and current requirements.")) + '</p></section>'
    matrix = data["matrix"]
    body += ('<section class="blog-buyer-matrix" id="buyer-decision-table"><h2>' + esc(matrix["title"]) + '</h2><p>' + esc(matrix["intro"]) + '</p><div class="blog-buyer-matrix__scroll"><table><thead><tr>'
             + ''.join('<th scope="col">' + esc(x) + '</th>' for x in matrix["head"]) + '</tr></thead><tbody>')
    for row in matrix["rows"]:
        body += '<tr><th scope="row">' + esc(row[0]) + '</th><td>' + esc(row[1]) + '</td><td>' + esc(row[2]) + '</td></tr>'
    body += '</tbody></table></div><p class="blog-buyer-matrix__note">' + esc(ui(data, "matrixNote", "Buyer decision criteria, not XUYI certification, published MOQ or guaranteed delivery times. Verify the exact model and market requirements.")) + '</p></section>'
    body += '<section class="blog-checklist"><h2>' + esc(ui(data, "buyerChecklist", "Buyer checklist")) + '</h2><ul>' + ''.join("<li>" + esc(x) + "</li>" for x in data["checklist"]) + '</ul></section>'
    faqs=[(str(item["question"]).strip(), str(item["answer"]).strip()) for item in data.get("faqs", [])]
    if len(faqs) != 4:
        raise ValueError(slug + " must have exactly 4 complete FAQ answers")
    body += '<section class="blog-faq"><h2>' + esc(ui(data, "faqHeading", "Frequently asked questions")) + '</h2>' + ''.join('<details><summary>' + esc(q) + '</summary><p>' + esc(a) + '</p></details>' for q, a in faqs) + '</section>'
    body += '<div class="blog-editorial__cta"><h2>' + esc(ui(data, "quoteHeading", "Need a quote for a specific model?")) + '</h2><p>' + esc(ui(data, "quoteBody", "Send the model, expected order quantity, customization and destination market so the sourcing team can review the confirmed scope.")) + '</p><a class="button" href="' + prefix + '/contact/#inquiry">' + esc(ui(data, "quoteButton", "Request a Plastic Bottle Quote →")) + '</a></div>'
    body += '<section class="section section--soft blog-related"><div class="shell"><div class="section__head"><div><span class="eyebrow">' + esc(ui(data, "continueReading", "CONTINUE READING")) + '</span><h2 class="section__title">' + esc(ui(data, "relatedGuides", "Related Buying Guides")) + '</h2></div></div><div class="blog-related__grid">'
    for item in data["related"]:
        body += '<article class="blog-related__item"><a href="' + prefix + '/blog/' + item["slug"] + '/"><strong>' + esc(item["title"]) + '</strong></a><p>' + esc(item["description"]) + '</p></article>'
    return body + '</div></div></section></article></div></div></section>'


def card_html(post, data, prefix):
    url = prefix + "/blog/" + post["slug"] + "/"
    return ('<article class="news-card"><a class="news-card__image" href="' + url + '"><img src="' + esc(post["cover"]) + '" alt="' + esc(data["title"]) + '" width="1200" height="800" loading="lazy"></a>'
            '<div class="news-card__info"><span class="news-card__category">' + esc(data["category"]) + '</span><h3><a href="' + url + '">' + esc(data["title"]) + '</a></h3><p>' + esc(data["description"]) + '</p><a class="news-card__read" href="' + url + '">' + esc(ui(data, "readArticle", "Read Article →")) + '</a></div></article>')


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: publish_blog_batch.py <reviewed-batch.json>")
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "")
    if not token:
        raise SystemExit("CLOUDFLARE_API_TOKEN unavailable")
    batch_path = Path(sys.argv[1])
    document = json.loads(batch_path.read_text(encoding="utf-8"))
    rows = document.get("posts", []) if isinstance(document, dict) else document
    media = document.get("media", []) if isinstance(document, dict) else []
    if not isinstance(rows, list) or not rows:
        raise SystemExit("source must contain a non-empty posts list")
    source_locale, prefixes, targets = public_locale_config()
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
            validate_translation(data, source["slug"], locale)
            data["related"] = []
            for related_slug in source["related"]:
                item = (related_map.get(locale) or {}).get(related_slug)
                if not item:
                    raise ValueError(source["slug"] + " missing related translation " + locale + " " + related_slug)
                data["related"].append({"slug": related_slug, "title": item["title"], "description": item["description"]})
            main = main_html(source, locale, data, prefixes, source_locale)
            if main.count('class="blog-section"') != 7 or main.count('class="blog-editorial__product-link"') != 3 or main.count('class="blog-related__item"') != 3 or main.count('class="blog-buyer-matrix"') != 1 or main.count("<details>") != len(data.get("faqs", [])):
                raise ValueError(source["slug"] + " " + locale + " HTML contract failed")
            translations.append({"route": "/blog/" + source["slug"] + "/", "locale": locale, "title": data["title"], "description": data["description"], "mainHtml": main})
            cards.append({"slug": source["slug"], "locale": locale, "html": card_html(source, data, prefixes.get(locale, "/" + locale))})
    # No R2 write is allowed until every source, translation, rendered HTML
    # and card has passed the same contracts that D1 will enforce.
    publish_media(token, resolve_media(media, batch_path))
    result = request_json("/api/admin/blog-batch", token, {"posts": posts, "translations": translations, "indexCards": cards})
    print("XUYI_BLOG_BATCH_PUBLISHED", json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()




