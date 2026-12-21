"""Blog article body, metadata and structured-data rendering."""

from __future__ import annotations

import json
import re

from blog_content_normalization import dedupe_section_paragraphs
from blog_view_model import BLOG_POSTS as GUIDES
from site_shell_document import intro
from site_render_context import SITE_ORIGIN
from site_template_render import e, photo

from blog_editorial_relations import cover_path, related_cover_path, resolve_related_cards
from blog_editorial_sources import (
    article_modified_date,
    render_buyer_matrix,
    render_depth_evidence,
    render_primary_evidence,
    render_product_notes,
    render_reviewed_note,
)


CONTEXT_LINKS = {
    "wholesale-plastic-water-bottle-buying-guide": [("Browse all bottle models", "/products/"), ("OEM/ODM services", "/capabilities/oem-odm/")],
    "plastic-bottle-material-selection": [("Browse plastic bottle models", "/products/"), ("Quality control approach", "/quality-control/")],
    "custom-logo-water-bottle-checklist": [("Custom logo service", "/capabilities/custom-logo/"), ("Custom packaging", "/capabilities/custom-packaging/")],
    "sports-bottle-vs-water-jug": [("Sports bottles", "/collections/sports-water-bottles/"), ("Large water jugs", "/collections/large-capacity-water-jugs/")],
    "kids-water-bottle-procurement": [("Kids bottles", "/collections/kids-water-bottles/"), ("Request samples", "/request-sample/")],
    "shaker-bottle-wholesale": [("Protein shaker bottles", "/collections/plastic-shaker-bottles/"), ("Custom logo options", "/capabilities/custom-logo/")],
    "tritan-vs-pp-petg-pc": [("Plastic bottle range", "/products/"), ("Quality requirements", "/quality-control/")],
    "bpa-free-plastic-water-bottle-sourcing": [("Plastic bottle range", "/products/"), ("Quality control", "/quality-control/")],
    "water-bottle-lid-leakproof-testing": [("Bottle feature range", "/features/flip-top/"), ("Quality control", "/quality-control/")],
    "custom-water-bottle-moq-pricing": [("Wholesale bottle models", "/products/"), ("Custom packaging", "/capabilities/custom-packaging/")],
    "oem-vs-odm-plastic-water-bottles": [("OEM & ODM", "/capabilities/oem-odm/"), ("Request a sample", "/request-sample/")],
    "water-bottle-quality-control-checklist": [("Quality control", "/quality-control/"), ("Sample approval", "/request-sample/")],
    "custom-water-bottle-export-packaging": [("Shipping and logistics", "/shipping-logistics/"), ("Custom packaging", "/capabilities/custom-packaging/")],
    "how-to-start-private-label-water-bottle-brand": [("All product models", "/products/"), ("OEM and ODM service", "/capabilities/oem-odm/")],
    "water-bottle-logo-printing-methods": [("Custom logo service", "/capabilities/custom-logo/"), ("Request a sample", "/request-sample/")],
    "sports-water-bottle-customization": [("Sports bottle collection", "/collections/sports-water-bottles/"), ("Custom bottle service", "/capabilities/custom-water-bottle/")],
}


def anchor(heading):
    return re.sub(r"[^a-z0-9-]+", "-", heading.lower().replace("’", "").replace("'", "")).strip("-")[:90]


def render_copy(value):
    """Escape D1 copy while preserving safe same-site Markdown links."""
    escaped = e(value)

    def replace(match):
        label, href = match.group(1), match.group(2)
        if not href.startswith("/") or href.startswith("//"):
            return match.group(0)
        return '<a href="' + e(href) + '">' + label + '</a>'

    return re.sub(r"\[([^\]]+)\]\((/[^)\s]+)\)", replace, escaped)


def render_article(slug):
    post = GUIDES[slug]
    sections = dedupe_section_paragraphs(post["sections"])
    related = resolve_related_cards(post)
    html = intro("Blog / Buying Guide", post["title"], post["description"])
    html += '<section class="section blog-editorial"><div class="shell">'
    html += '<div class="blog-detail__cover">' + photo(cover_path(slug), post.get("coverAlt", post["title"] + " | XUYI plastic drinkware buyer guide"), loading="eager", aspect_ratio="3/2") + '</div>'
    html += '<div class="blog-editorial__layout"><aside class="blog-editorial__aside"><div class="blog-toc"><span class="eyebrow">IN THIS GUIDE</span><nav aria-label="Article sections">'
    html += "".join('<a href="#' + anchor(item["heading"]) + '">' + e(item["heading"]) + '</a>' for item in sections)
    html += '</nav><a class="blog-toc__quote" href="/contact/#inquiry">Discuss your project →</a></div></aside>'
    updated = article_modified_date(slug, post)
    published = post["updated"]
    timeline = '<time datetime="' + e(published) + '">Published ' + e(published) + '</time>'
    if updated > published:
        timeline += ' · <time datetime="' + e(updated) + '">Reviewed ' + e(updated) + '</time>'
    html += '<article class="article blog-editorial__body"><div class="blog-meta"><span>BUYER RESOURCES</span><span>' + timeline + '</span></div>'
    html += '<p class="blog-lede">' + e(post["intro"]) + '</p><div class="blog-takeaway"><strong>Before requesting a quote</strong><ul>'
    html += "".join('<li>' + e(tip) + '</li>' for tip in post["checklist"][:3]) + '</ul></div>'
    for index, section in enumerate(sections):
        html += '<section class="blog-section" id="' + anchor(section["heading"]) + '"><h2>' + e(section["heading"]) + '</h2><p>'
        html += render_copy(section["paragraph"]) + render_reviewed_note(post, index) + render_product_notes(post, index, "en") + '</p></section>'
    if post.get("inline_links"):
        html += '<nav class="blog-buyer-matrix__links blog-inline-links" aria-label="Related reading">'
        for label, href in post["inline_links"]:
            assert href.startswith("/") and not href.startswith("//"), href
            html += '<a href="' + e(href) + '">' + e(label) + ' →</a>'
        html += '</nav>'
    html += render_primary_evidence(slug) + render_buyer_matrix(slug) + render_depth_evidence(slug)
    html += '<section class="blog-checklist"><h2>Buyer checklist</h2><p>Use these points when comparing a factory sample, artwork approval and purchase quotation.</p><ul>'
    html += "".join('<li>' + e(tip) + '</li>' for tip in post["checklist"]) + '</ul></section>'
    valid_faqs = [qa for qa in post.get("faqs", []) if isinstance(qa, dict) and str(qa.get("question") or "").strip() and str(qa.get("answer") or "").strip()]
    if valid_faqs:
        html += '<section class="blog-faq"><h2>Frequently asked questions</h2>'
        html += "".join('<details><summary>' + e(qa["question"]) + '</summary><p>' + e(qa["answer"]) + '</p></details>' for qa in valid_faqs)
        html += '</section>'
    context = CONTEXT_LINKS.get(slug, [])
    if context:
        html += '<div class="blog-context-links"><h2>Explore XUYI products and services</h2>'
        html += "".join('<a href="' + e(href) + '">' + e(name) + ' →</a>' for name, href in context) + '</div>'
    html += '<div class="blog-editorial__cta"><h2>Need a quote for a specific model?</h2><p>Send the intended model, material requirements, expected order quantity, artwork and destination market. We will review the options for that exact product rather than assume one specification fits every bottle.</p><a class="button" href="/contact/#inquiry">Request a Plastic Bottle Quote →</a></div>'
    html += '<section class="section section--soft blog-related"><div class="shell"><div class="section__head"><div><span class="eyebrow">CONTINUE READING</span><h2 class="section__title">Related Buying Guides</h2></div></div><div class="blog-related__grid">'
    for item in related:
        html += '<article class="blog-related__item"><a href="/blog/' + e(item["slug"]) + '/">' + photo(related_cover_path(item), item["title"], aspect_ratio="3/2") + '<strong>' + e(item["title"]) + '</strong></a><p>' + e(item["description"]) + '</p></article>'
    html += '</div><p class="blog-related__all"><a href="/blog/">View all XUYI buyer guides →</a></p></div></section></article></div></div></section>'
    return html


def enrich_article_html(document, slug, *, site_origin=None):
    origin = str(site_origin or SITE_ORIGIN).rstrip('/')
    post = GUIDES[slug]
    updated = article_modified_date(slug, post)
    keyword_values = [str(post.get("primary_keyword") or "").strip()]
    keyword_values.extend(str(value).strip() for value in (post.get("secondary_keywords") or []) if str(value).strip())
    keyword_text = ", ".join(value for value in keyword_values if value)
    url = origin + "/blog/" + slug + "/"
    breadcrumb = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": origin + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": origin + "/blog/"},
        {"@type": "ListItem", "position": 3, "name": post["title"], "item": url},
    ]}
    blogpost = {
        "@type": "BlogPosting", "@id": url + "#article", "headline": post["title"],
        "description": post["description"], "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "image": [origin + cover_path(slug)], "datePublished": post["updated"],
        "dateModified": updated, "inLanguage": "en",
        "author": {"@type": "Organization", "name": "XUYI Bottles", "url": origin + "/"},
        "publisher": {"@type": "Organization", "name": "XUYI Bottles", "url": origin + "/"},
    }
    if keyword_text:
        blogpost["keywords"] = keyword_text
    evidence = GUIDES.get(slug, {}).get("editorialEvidence")
    if isinstance(evidence, dict):
        blogpost["citation"] = [{"@type": "CreativeWork", "name": ref["label"], "url": ref["url"]} for ref in evidence.get("sources", [])]
    valid_faqs = [qa for qa in post.get("faqs", []) if isinstance(qa, dict) and str(qa.get("question") or "").strip() and str(qa.get("answer") or "").strip()]
    graph_nodes = [blogpost, breadcrumb]
    if valid_faqs:
        graph_nodes.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": qa["question"], "acceptedAnswer": {"@type": "Answer", "text": qa["answer"]}} for qa in valid_faqs]})
    graph = {"@context": "https://schema.org", "@graph": graph_nodes}
    metadata = '<meta property="og:type" content="article"><meta property="article:published_time" content="' + e(post["updated"]) + '"><meta property="article:modified_time" content="' + e(updated) + '">'
    if keyword_text:
        metadata += '<meta name="keywords" content="' + e(keyword_text) + '">'
    metadata += '<meta property="og:image" content="' + e(origin + cover_path(slug)) + '"><script type="application/ld+json">'
    metadata += json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + '</script>'
    return document.replace("</head>", metadata + "</head>", 1)


