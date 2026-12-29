"""Source-backed Blog evidence and editorial annotations.

This module owns only evidence, buyer tables, reviewed product notes and
date calculation. It reads the D1 Blog view model and never rewrites output
HTML after a page has been rendered.
"""

from __future__ import annotations

import re
from blog_d1_contract import BLOG_PRIMARY_REFERENCE_ORIGINS

from blog_view_model import BLOG_POSTS as GUIDES
from site_template_render import e


BLOG_DEPTH = {
    slug: post for slug, post in GUIDES.items()
    if isinstance(post.get("depthEvidence"), dict)
}


def _evidence_heading(evidence: dict) -> str:
    title = str(evidence.get("title") or "").strip()
    insight = str(evidence.get("insight") or "").strip()
    first_sentence = re.split(r"[.!?。！？]", insight, maxsplit=1)[0].strip()
    normalize = lambda value: re.sub(r"[\s.!?。！？:：]+", " ", str(value or "")).strip().casefold()
    if normalize(title) in {normalize(insight), normalize(first_sentence)}:
        return "SOURCE-CHECKED BUYER NOTES"
    return title or "SOURCE-CHECKED BUYER NOTES"


def render_primary_evidence(slug):
    evidence = GUIDES.get(slug, {}).get("editorialEvidence")
    if not evidence:
        return ""
    heading = _evidence_heading(evidence)
    normalize = lambda value: re.sub(r"[\s.!?。！？:：]+", " ", str(value or "")).strip().casefold()
    label = "SOURCE-CHECKED BUYER NOTES"
    eyebrow = "" if normalize(label) == normalize(heading) else '<span class="eyebrow">' + e(label) + "</span>"
    html = (
        '<section class="blog-evidence" id="primary-sources" '
        'aria-labelledby="primary-sources-heading">'
        + eyebrow
        + '<h2 id="primary-sources-heading">'
        + e(heading)
        + '</h2><p>'
        + e(evidence["insight"])
        + '</p><p><strong>Practical next step:</strong> '
        + e(evidence["next_step"])
        + '</p><h3>Primary references</h3><ul>'
    )
    for source in evidence.get("sources", []):
        if not source["url"].startswith(BLOG_PRIMARY_REFERENCE_ORIGINS):
            raise ValueError("Unreviewed primary reference origin: " + source["url"])
        html += (
            '<li><a href="' + e(source["url"])
            + '" target="_blank" rel="noopener noreferrer">'
            + e(source["label"]) + ' ↗</a></li>'
        )
    return html + (
        '</ul><p class="blog-evidence__caveat">External regulations and '
        'standards are independent references, not product certification or '
        'proof of testing by XUYI. Confirm applicability and the latest rules '
        'for the exact product, destination and transaction date.</p></section>'
    )


BUYER_MATRICES = {
    post["slug"]: post["buyerDecisionTable"]
    for post in GUIDES.values()
    if isinstance(post.get("buyerDecisionTable"), dict)
}
assert set(BUYER_MATRICES).issubset(GUIDES)


def render_buyer_matrix(slug, override=None):
    """Render a source-backed editorial table, not a post-build rewrite."""
    if override is None and slug not in BUYER_MATRICES:
        return ""
    matrix = override if override is not None else BUYER_MATRICES[slug]
    assert len(matrix["head"]) == 3 and len(matrix["rows"]) >= 4
    html = '<section class="blog-buyer-matrix" id="buyer-decision-table"><h2>'
    html += e(matrix["title"]) + '</h2><p>' + e(matrix["intro"])
    html += '<div class="blog-buyer-matrix__scroll"><table><thead><tr>'
    html += "".join('<th scope="col">' + e(value) + "</th>" for value in matrix["head"])
    html += '</tr></thead><tbody>'
    for cells in matrix["rows"]:
        assert len(cells) == 3, (slug, cells)
        html += '<tr><th scope="row">' + e(cells[0]) + '</th>'
        html += "".join('<td>' + e(value) + '</td>' for value in cells[1:])
        html += '</tr>'
    html += (
        '</tbody></table></div><p class="blog-buyer-matrix__note">Buyer '
        'decision criteria, not XUYI certification, published MOQ or '
        'guaranteed delivery times. Verify the exact model and market '
        'requirements.</p><nav class="blog-buyer-matrix__links" '
        'aria-label="Relevant product and collection references">'
    )
    for label, url in matrix.get("links", []):
        assert url.startswith("/") and not url.startswith("//"), url
        html += '<a href="' + e(url) + '">' + e(label) + ' →</a>'
    return html + '</nav></section>'


def render_depth_evidence(slug, post=None):
    owner = post if isinstance(post, dict) else GUIDES.get(slug, {})
    entry = owner.get("depthEvidence") if isinstance(owner, dict) else None
    if not entry:
        return ""
    html = '<section class="blog-deep-dive" id="source-reviewed-deep-dive"><h2>'
    html += e(entry.get("title", "Material sourcing: detailed buyer decisions")) + '</h2>'
    for item in entry["sections"]:
        html += '<section class="blog-deep-dive__section"><h3>'
        html += e(item["heading"]) + '</h3><p>' + e(item["paragraph"]) + '</p></section>'
    if entry.get("sources"):
        html += (
            '<nav class="blog-deep-dive__sources" aria-label="Official research references">'
            '<h3>Research references from official authorities</h3><ul>'
        )
        allowed = (
            "https://www.fda.gov/", "https://www.cpsc.gov/", "https://www.iso.org/",
            "https://www.ftc.gov/", "https://www.ista.org/", "https://www.eastman.com/",
            "https://support.gs1.org/", "https://food.ec.europa.eu/",
            "https://eur-lex.europa.eu/", "https://echa.europa.eu/",
            "https://iccwbo.org/", "https://www.uspto.gov/",
        )
        for source in entry["sources"]:
            url = source["url"]
            if not url.startswith(allowed):
                raise ValueError("Unreviewed reference domain: " + url)
            html += '<li><a href="' + e(url) + '" rel="noopener noreferrer" target="_blank">'
            html += e(source["label"]) + ' ↗</a></li>'
        html += '</ul><p>These are independent educational sources; they do not certify any XUYI bottle, factory or material.</p></nav>'
    return html + '</section>'


def owner_safe_depth(route, body, post=None):
    """Add depth evidence only while the D1-owned intro is unchanged."""
    slug = route.strip("/").split("/")[-1]
    owner = post if isinstance(post, dict) else GUIDES.get(slug, {})
    entry = owner.get("depthEvidence") if isinstance(owner, dict) else None
    if not entry or 'id="source-reviewed-deep-dive"' in body:
        return ""
    match = re.search(r'<p class="blog-lede">(.*?)</p>', body, re.S)
    if not match:
        return ""
    from html import unescape

    intro = unescape(re.sub(r"<[^>]*>", "", match.group(1))).strip()
    return render_depth_evidence(slug, owner) if intro == entry["baselineIntro"] else ""


def render_product_notes(post, section_index, locale="en"):
    notes = [item for item in post.get("product_notes", []) if item.get("section") == section_index]
    html = ""
    for note in notes:
        pattern = note["text"][locale]
        assert pattern.count("{product}") == 1, (post["slug"], section_index, locale)
        sku = str(note["sku"])
        label = note.get("label", {}).get(locale) or sku
        prefix = "" if locale == "en" else "/" + locale
        link = '<a class="blog-editorial__product-link" href="' + prefix + '/products/'
        link += e(sku) + '/">' + e(label) + '</a>'
        front, back = pattern.split("{product}")
        html += ' <span class="blog-editorial__product-note" data-editorial-model="'
        html += e(sku) + '">' + e(front) + link + e(back) + '</span>'
    return html


def render_reviewed_note(post, section_index):
    """Render a D1-owned English note when its baseline still matches."""
    reviewed = post.get("reviewed_inline")
    if not isinstance(reviewed, dict):
        return ""
    baseline = reviewed.get("baselineSections")
    notes = reviewed.get("notes")
    if post.get("intro") != reviewed.get("baselineIntro") or not isinstance(baseline, list):
        return ""
    if section_index >= len(baseline) or section_index >= len(post.get("sections", [])):
        return ""
    current = post["sections"][section_index]
    expected = baseline[section_index]
    if current.get("heading") != expected.get("heading") or current.get("paragraph") != expected.get("paragraph"):
        return ""
    matching = [item for item in (notes or []) if item.get("section") == section_index]
    if not matching:
        return ""
    item = matching[0]
    pattern = str((item.get("text") or {}).get("en") or "")
    sku = str(item.get("sku") or "")
    if pattern.count("{model}") != 1 or not re.fullmatch(r"[0-9]+", sku):
        raise ValueError("Invalid reviewed model annotation " + str(post.get("slug")))
    front, back = pattern.split("{model}")
    link = '<a class="blog-editorial__product-link" href="/products/' + e(sku) + '/">model ' + e(sku) + '</a>'
    return ' <span class="blog-editorial__product-note" data-editorial-model="' + e(sku) + '">' + e(front) + link + e(back) + '</span>'


def article_modified_date(slug, post):
    reviewed = str(post.get("editorial_reviewed_at") or "")[:10]
    return max(str(post.get("updated") or ""), reviewed or str(post.get("updated") or ""))


