"""Pure HTML rendering for a validated Blog batch row."""

from __future__ import annotations

from blog_content_normalization import dedupe_section_paragraphs
from blog_batch_input import BLOG_BYLINES, esc, ui


def _normalized_evidence_text(value: str) -> str:
    """Normalize short visible evidence text for duplicate-heading checks."""
    return " ".join(str(value or "").strip().rstrip(".!?。！？").split()).casefold()


def evidence_heading(data, evidence) -> str:
    """Return a useful source heading without repeating the first conclusion.

    Reviewed batches sometimes use the same one-sentence buyer conclusion for
    ``editorialEvidence.title`` and ``editorialEvidence.insight``.  The old
    renderer then split the insight and printed the same sentence as both the
    H2 and the following paragraph.  Keep the conclusion as body evidence, but
    use the existing localized UI label as the heading when the two values are
    the same.
    """
    insight = str(evidence.get("insight") or "").strip()
    title = str(evidence.get("title") or data.get("title") or "").strip()
    first_sentence = insight.split(".", 1)[0].split("。", 1)[0].strip()
    if (
        _normalized_evidence_text(insight) == _normalized_evidence_text(first_sentence)
        or _normalized_evidence_text(first_sentence) == _normalized_evidence_text(title)
    ):
        return str(ui(data, "sourceCheckedNotes", "SOURCE-CHECKED BUYER NOTES"))
    return first_sentence or str(ui(data, "sourceCheckedNotes", "SOURCE-CHECKED BUYER NOTES"))


def localized_product_note(post, locale, prefixes, section_index):
    for note in post.get("product_notes", []):
        if int(note.get("section", -1)) != section_index:
            continue
        pattern = str((note.get("text") or {}).get(locale) or "")
        label = str((note.get("label") or {}).get(locale) or note.get("sku") or "")
        if pattern.count("{product}") != 1:
            raise ValueError("invalid product note " + post["slug"])
        front, back = pattern.split("{product}")
        href = prefixes.get(locale, "/" + locale) + "/products/" + str(note["sku"]).lower() + "/"
        return (
            ' <span class="blog-editorial__product-note" data-editorial-model="'
            + esc(note["sku"])
            + '">' + esc(front)
            + '<a class="blog-editorial__product-link" href="' + href + '">'
            + esc(label) + "</a>" + esc(back) + "</span>"
        )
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
    body = (
        '<section class="page-intro"><div class="shell"><div class="breadcrumb"><a href="'
        + prefix + '/">' + esc(ui(data, "home", "Home"))
        + '</a> / <a href="' + prefix + '/blog/">' + esc(ui(data, "blog", "Blog"))
        + '</a> / ' + esc(ui(data, "buyingGuide", "Buying Guide"))
        + '</div><span class="eyebrow">' + esc(data["category"])
        + '</span><h1>' + esc(data["title"]) + '</h1><p>'
        + esc(data["description"]) + '</p></div></section>'
    )
    body += (
        '<section class="section blog-editorial"><div class="shell"><div class="blog-detail__cover"><img src="'
        + esc(post["cover"]) + '" alt="' + esc(data.get("coverAlt") or post["coverAlt"])
        + '" width="1200" height="800" loading="eager" decoding="async"></div>'
        '<div class="blog-editorial__layout"><aside class="blog-editorial__aside"><div class="blog-toc"><span class="eyebrow">'
        + esc(ui(data, "inThisGuide", "IN THIS GUIDE"))
        + '</span><nav aria-label="' + esc(ui(data, "articleSections", "Article sections")) + '">'
    )
    for i, section in enumerate(sections):
        heading, _ = section_parts(section)
        body += '<a href="#article-section-' + str(i) + '">' + esc(heading) + '</a>'
    body += (
        '</nav><a class="blog-toc__quote" href="' + prefix + '/contact/#inquiry">'
        + esc(ui(data, "discussProject", "Discuss your project →"))
        + '</a></div></aside><article class="article blog-editorial__body">'
        '<div class="blog-meta"><span>' + esc(data["category"]) + '</span><span><time datetime="'
        + post["updated"] + '">' + post["updated"] + '</time></span></div>'
        '<p class="blog-author-byline"><a rel="author" href="' + prefix + '/about/">'
        + esc(ui(data, "authorByline", BLOG_BYLINES.get(locale, BLOG_BYLINES["en"])))
        + '</a></p><p class="blog-lede">' + esc(data["intro"]) + '</p>'
    )
    body += '<div class="blog-takeaway"><strong>' + esc(ui(data, "beforeOrder", "Before releasing a wholesale order")) + '</strong><ul>' + "".join("<li>" + esc(x) + "</li>" for x in data["checklist"][:3]) + '</ul></div>'
    for i, section in enumerate(sections):
        heading, paragraph = section_parts(section)
        body += '<section class="blog-section" id="article-section-' + str(i) + '"><h2>' + esc(heading) + '</h2><p>' + esc(paragraph) + localized_product_note(post, locale, prefixes, i) + '</p></section>'
    ev = data.get("evidence") or post["evidence"]
    evidence_heading_text = evidence_heading(data, ev)
    evidence_label = str(ui(data, "sourceCheckedNotes", "SOURCE-CHECKED BUYER NOTES"))
    eyebrow = "" if _normalized_evidence_text(evidence_label) == _normalized_evidence_text(evidence_heading_text) else '<span class="eyebrow">' + esc(evidence_label) + '</span>'
    body += ('<section class="blog-evidence" id="primary-sources" aria-labelledby="primary-sources-heading">' + eyebrow
             + '<h2 id="primary-sources-heading">' + esc(evidence_heading_text) + '</h2><p>' + esc(ev["insight"]) + '</p><p><strong>' + esc(ui(data, "practicalNextStep", "Practical next step:")) + '</strong> ' + esc(ev["next_step"]) + '</p><h3>' + esc(ui(data, "primaryReferences", "Primary references")) + '</h3><ul>')
    for i, ref in enumerate(ev["sources"]):
        label = data["sourceLabels"][i] if i < len(data["sourceLabels"]) else ref["label"]
        body += '<li><a href="' + esc(ref["url"]) + '" target="_blank" rel="noopener noreferrer">' + esc(label) + ' ↗</a></li>'
    body += '</ul><p class="blog-evidence__caveat">' + esc(ui(data, "evidenceCaveat", "These independent references do not certify an XUYI bottle, factory, material or test. Verify the exact model, destination market and current requirements.")) + '</p></section>'
    matrix = data["matrix"]
    body += ('<section class="blog-buyer-matrix" id="buyer-decision-table"><h2>' + esc(matrix["title"]) + '</h2><p>' + esc(matrix["intro"]) + '</p><div class="blog-buyer-matrix__scroll"><table><thead><tr>'
             + "".join('<th scope="col">' + esc(x) + '</th>' for x in matrix["head"]) + '</tr></thead><tbody>')
    for row in matrix["rows"]:
        body += '<tr><th scope="row">' + esc(row[0]) + '</th><td>' + esc(row[1]) + '</td><td>' + esc(row[2]) + '</td></tr>'
    body += '</tbody></table></div><p class="blog-buyer-matrix__note">' + esc(ui(data, "matrixNote", "Buyer decision criteria, not XUYI certification, published MOQ or guaranteed delivery times. Verify the exact model and market requirements.")) + '</p></section>'
    body += '<section class="blog-checklist"><h2>' + esc(ui(data, "buyerChecklist", "Buyer checklist")) + '</h2><ul>' + "".join("<li>" + esc(x) + "</li>" for x in data["checklist"]) + '</ul></section>'
    faqs = [(str(item["question"]).strip(), str(item["answer"]).strip()) for item in data.get("faqs", [])]
    if len(faqs) != 4:
        raise ValueError(slug + " must have exactly 4 complete FAQ answers")
    body += '<section class="blog-faq"><h2>' + esc(ui(data, "faqHeading", "Frequently asked questions")) + '</h2>' + "".join('<details><summary>' + esc(q) + '</summary><p>' + esc(a) + '</p></details>' for q, a in faqs) + '</section>'
    body += '<div class="blog-editorial__cta"><h2>' + esc(ui(data, "quoteHeading", "Need a quote for a specific model?")) + '</h2><p>' + esc(ui(data, "quoteBody", "Send the model, expected order quantity, customization and destination market so the sourcing team can review the confirmed scope.")) + '</p><a class="button" href="' + prefix + '/contact/#inquiry">' + esc(ui(data, "quoteButton", "Request a Plastic Bottle Quote →")) + '</a></div>'
    body += '<section class="section section--soft blog-related"><div class="shell"><div class="section__head"><div><span class="eyebrow">' + esc(ui(data, "continueReading", "CONTINUE READING")) + '</span><h2 class="section__title">' + esc(ui(data, "relatedGuides", "Related Buying Guides")) + '</h2></div></div><div class="blog-related__grid">'
    for item in data["related"]:
        body += '<article class="blog-related__item"><a href="' + prefix + '/blog/' + item["slug"] + '/"><strong>' + esc(item["title"]) + '</strong></a><p>' + esc(item["description"]) + '</p></article>'
    # JSON-LD is added by the canonical D1 page renderer.  The reviewed batch
    # endpoint accepts only the visible article fragment and rejects scripts.
    return body + '</div></div></section></article></div></div></section>'


def card_html(post, data, prefix):
    url = prefix + "/blog/" + post["slug"] + "/"
    return ('<article class="news-card"><a class="news-card__image" href="' + url + '"><img src="' + esc(post["cover"]) + '" alt="' + esc(data["title"]) + '" width="1200" height="800" loading="lazy"></a>'
            '<div class="news-card__info"><span class="news-card__category">' + esc(data["category"]) + '</span><h3><a href="' + url + '">' + esc(data["title"]) + '</a></h3><p>' + esc(data["description"]) + '</p><a class="news-card__read" href="' + url + '">' + esc(ui(data, "readArticle", "Read Article →")) + '</a></div></article>')


def render_post(post, locale, data, prefixes, source_locale):
    return (
        main_html(post, locale, data, prefixes, source_locale),
        card_html(post, data, prefixes.get(locale, "/" + locale)),
    )

