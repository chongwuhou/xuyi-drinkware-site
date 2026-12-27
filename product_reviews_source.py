"""D1-owned customer reviews in Product JSON-LD + visible SKU-specific pages.

This is a source-render component (English and localized CMS pages), NOT a
post-processing change to dist. It never manufactures a rating/price or
assigns general company testimonials to specific product models.
"""
from collections import defaultdict
from html import escape, unescape
from datetime import date
import json
import re

LD_SCRIPT = re.compile(
    r'<script\b(?=[^>]*\btype=["\x27]application/ld\+json["\x27])[^>]*>.*?</script>',
    re.I | re.S
)
TITLES = {
    "en": ("Customer reviews for this model", "Verified by the site editor against customer feedback. Original words are shown."),
    "es": ("Opiniones de clientes sobre este modelo", "Opiniones originales de clientes asociadas a este modelo."),
    "pt": ("Avaliações de clientes deste modelo", "Opiniões originais de clientes sobre este modelo."),
    "ru": ("Отзывы покупателей об этой модели", "Оригинальные отзывы клиентов об этой модели."),
    "tr": ("Bu model hakkında müşteri yorumları", "Bu modele ait müşterilerin özgün yorumları.")
}


def published_reviews(snapshot, model):
    result = []
    seen = set()
    for r in (snapshot or {}).get("productReviews", []):
        if not isinstance(r, dict) or str(r.get("model")) != str(model) or r.get("status") != "published":
            continue
        uid = str(r.get("id", ""))
        if not uid or uid in seen:
            continue
        rating = r.get("rating")
        author = str(r.get("author", "")).strip()
        review_date = str(r.get("reviewDate", ""))
        body = str(r.get("content", "")).strip()
        if type(rating) is not int or not 1 <= rating <= 5 or not 2 <= len(author) < 100 or not 12 <= len(body) <= 3000:
            continue
        try:
            if date.fromisoformat(review_date).isoformat() != review_date:
                continue
        except ValueError:
            continue
        seen.add(uid)
        result.append({"id": uid, "rating": rating, "author": author,
                       "reviewDate": review_date, "content": body})
    return sorted(result, key=lambda r: (r["reviewDate"], r["id"]), reverse=True)


def schema_properties(reviews):
    if not reviews:
        return {}
    review = [{
        "@type": "Review",
        "author": {"@type": "Person", "name": r["author"]},
        "datePublished": r["reviewDate"],
        "reviewBody": r["content"],
        "reviewRating": {"@type": "Rating", "ratingValue": r["rating"], "bestRating": 5, "worstRating": 1}
    } for r in reviews]
    result = {"review": review[0] if len(review) == 1 else review}
    if len(reviews) > 1:
        result["aggregateRating"] = {
            "@type": "AggregateRating",
            "ratingValue": round(sum(r["rating"] for r in reviews) / len(reviews), 2),
            "bestRating": 5,
            "worstRating": 1,
            "reviewCount": len(reviews)
        }
    return result


def owner_schema_reviews(markup, model):
    """Return visible-review records from an owner-authored Product JSON-LD node.

    None means no owner review schema exists. An empty list means an owner
    aggregate-only node exists and must not be mixed with D1 review records.
    """
    for match in LD_SCRIPT.finditer(markup or ""):
        tag = match.group(0)
        first = tag.index(">") + 1
        last = tag.lower().rfind("</script>")
        try:
            data = json.loads(tag[first:last])
        except (ValueError, TypeError):
            continue
        if not isinstance(data, dict):
            continue
        nodes = data.get("@graph") if isinstance(data.get("@graph"), list) else [data]
        for node in nodes:
            if not isinstance(node, dict) or node.get("@type") != "Product":
                continue
            visible_sku = str(node.get("sku", ""))
            canonical_sku = visible_sku.replace(" (Transparent Variant)", "透明款")
            if canonical_sku != str(model):
                continue
            if "review" not in node and "aggregateRating" not in node:
                continue
            raw_reviews = node.get("review")
            if raw_reviews is None:
                return []
            if isinstance(raw_reviews, dict):
                raw_reviews = [raw_reviews]
            if not isinstance(raw_reviews, list):
                raise ValueError("Owner Product review schema is not a review object/list for " + str(model))
            records = []
            for index, item in enumerate(raw_reviews):
                if not isinstance(item, dict):
                    raise ValueError("Invalid owner Product review for " + str(model))
                author = item.get("author")
                author = author.get("name") if isinstance(author, dict) else author
                author = str(author or "").strip()
                body = str(item.get("reviewBody") or "").strip()
                review_date = str(item.get("datePublished") or "")
                rating_value = (item.get("reviewRating") or {}).get("ratingValue")
                try:
                    numeric_rating = float(rating_value)
                    rating = int(numeric_rating)
                    if numeric_rating != rating or not 1 <= rating <= 5:
                        raise ValueError
                    if date.fromisoformat(review_date).isoformat() != review_date:
                        raise ValueError
                except (TypeError, ValueError):
                    raise ValueError("Invalid owner Product review rating/date for " + str(model))
                if not (2 <= len(author) < 100 and 12 <= len(body) <= 3000):
                    raise ValueError("Invalid owner Product review author/body for " + str(model))
                records.append({
                    "id": "owner-schema-" + str(model) + "-" + str(index),
                    "rating": rating,
                    "author": author,
                    "reviewDate": review_date,
                    "content": body,
                })
            return records
    return None


def render_visible(reviews, model, locale):
    if not reviews:
        return ""
    title, note = TITLES.get(locale, TITLES["en"])
    count = len(reviews)
    mean = round(sum(r["rating"] for r in reviews) / count, 2)
    parts = ['<section id="xuyi-customer-reviews" class="section section--soft" data-reviewed-model="' +
             escape(str(model), quote=True) + '"><div class="shell"><div class="section__head"><div>' +
             '<span class="eyebrow">CUSTOMER FEEDBACK</span><h2 class="section__title">' +
             escape(title) + '</h2><p>' + escape(note) + '</p></div></div>' +
             '<p class="product-review__summary"><strong>' + str(mean) +
             '/5 ★</strong> · ' + str(count) + ' customer review' +
             ('s' if count != 1 else '') + '</p><div class="product-reviews__list">']
    for r in reviews:
        score = r["rating"]
        parts.append('<article class="product-review"><div class="product-review__stars" aria-label="' +
                     str(score) + ' out of 5 stars">' + '★' * score + '☆' * (5 - score) +
                     '</div><p class="product-review__text">' +
                     escape(r["content"]).replace("\n", "<br>") + '</p><p class="product-review__meta"><strong>' +
                     escape(r["author"]) + '</strong> · <time datetime="' +
                     r["reviewDate"] + '">' + r["reviewDate"] + '</time></p></article>')
    return "".join(parts) + "</div></div></section>"


def _visible_review_records(markup):
    """Read the already-rendered owner review cards without changing them."""
    section = re.search(
        r'<section\b[^>]*\bid="xuyi-customer-reviews"[^>]*>.*?</section>',
        markup or "",
        re.S,
    )
    if not section:
        return []
    records = []
    for index, card in enumerate(re.findall(
        r'<article class="product-review">(.*?)</article>',
        section.group(0),
        re.S,
    )):
        rating = re.search(r'aria-label="([1-5]) out of 5 stars"', card)
        author = re.search(r'<strong>(.*?)</strong>', card, re.S)
        review_date = re.search(r'<time datetime="([0-9]{4}-[0-9]{2}-[0-9]{2})"', card)
        body = re.search(r'<p class="product-review__text">(.*?)</p>', card, re.S)
        if not (rating and author and review_date and body):
            return []
        records.append({
            "id": "visible-owner-review-" + str(index),
            "model": "visible-owner-review",
            "rating": int(rating.group(1)),
            "author": unescape(author.group(1)),
            "reviewDate": review_date.group(1),
            "content": unescape(body.group(1)).replace("<br>", "\n"),
            "status": "published",
        })
    return records


def _sync_product_schema_to_visible_reviews(markup, model):
    """Make Product JSON-LD mirror a CMS-owned visible review module.

    A localized D1 body may intentionally keep an owner-edited review module
    while the English base document already contains newer D1 reviews. The
    visible module is the owner in that case; retaining the base schema would
    create a false review count and fail the structured-data contract.
    """
    visible = _visible_review_records(markup)
    if not visible:
        return markup
    properties = schema_properties(visible)
    updated = False

    def replace_tag(match):
        nonlocal updated
        if updated:
            return match.group(0)
        tag = match.group(0)
        first = tag.index(">") + 1
        last = tag.lower().rfind("</script>")
        try:
            data = json.loads(tag[first:last])
        except (ValueError, TypeError):
            return tag
        if not isinstance(data, dict):
            return tag
        nodes = data.get("@graph") if isinstance(data.get("@graph"), list) else [data]
        for node in nodes:
            if not isinstance(node, dict) or node.get("@type") != "Product":
                continue
            visible_sku = str(node.get("sku", ""))
            canonical_sku = visible_sku.replace(" (Transparent Variant)", "透明款")
            if canonical_sku != str(model):
                continue
            missing = object()
            old_review = node.get("review", missing)
            old_aggregate = node.get("aggregateRating", missing)
            node.pop("review", None)
            node.pop("aggregateRating", None)
            node.update(properties)
            if old_review == node.get("review", missing) and old_aggregate == node.get("aggregateRating", missing):
                return tag
            updated = True
            encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
            return tag[:first] + encoded + tag[last:]
        return tag

    return LD_SCRIPT.sub(replace_tag, markup)


def _enrich_jsonld(markup, model, properties):
    if not properties:
        return markup
    updated = False
    def replace_tag(m):
        nonlocal updated
        if updated:
            return m.group(0)
        tag = m.group(0)
        first = tag.index(">") + 1
        last = tag.lower().rfind("</script>")
        try:
            data = json.loads(tag[first:last])
        except (ValueError, TypeError):
            return tag
        if not isinstance(data, dict):
            return tag
        nodes = data.get("@graph") if isinstance(data.get("@graph"), list) else [data]
        for node in nodes:
            if not isinstance(node, dict) or node.get("@type") != "Product":
                continue
            # Localized page and source product may have differing display
            # titles, but the unique model/SKU remains the same.
            visible_sku = str(node.get("sku", ""))
            # The source renderer describes Chinese-suffix variants in
            # English for search. It is still the same factory model.
            canonical_sku = visible_sku.replace(" (Transparent Variant)", "透明款")
            if canonical_sku != str(model):
                continue
            # Do not overwrite owner-authored structured reviews or prices.
            if "review" in node or "aggregateRating" in node:
                updated = True
                return tag
            node.update(properties)
            updated = True
            encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
            return tag[:first] + encoded + tag[last:]
        return tag
    return LD_SCRIPT.sub(replace_tag, markup)


def at_product_source(markup, model, locale, snapshot):
    reviews = published_reviews(snapshot, model)
    if not reviews:
        return markup
    # User-edited D1 bodies containing this component take precedence and
    # must not get the previous review section inserted a second time. The
    # same owner module also owns Product JSON-LD, so reconcile the head with
    # its visible cards before returning the document.
    if 'id="xuyi-customer-reviews"' in markup:
        return _sync_product_schema_to_visible_reviews(markup, model)
    if "</main>" not in markup:
        return markup
    # A Product node may already carry an owner-authored review even when the
    # editable body has no review section. Mirror that same source visibly;
    # never attach a different D1 review batch to the owner's JSON-LD.
    owner_reviews = owner_schema_reviews(markup, model)
    if owner_reviews is not None:
        if not owner_reviews:
            return markup
        return markup.replace("</main>", render_visible(owner_reviews, model, locale) + "</main>", 1)
    content = _enrich_jsonld(markup, model, schema_properties(reviews))
    return content.replace("</main>", render_visible(reviews, model, locale) + "</main>", 1)

