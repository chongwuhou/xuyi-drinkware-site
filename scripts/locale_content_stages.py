"""Content and index transformations for the localized static build.

Each function receives rendered HTML or reviewed D1 fields and returns the
transformed source value. It never writes dist directly.
"""

from __future__ import annotations

import html
import re

from locale_build_context import LOCALIZED_DATE_LABELS

def normalize_drinkware_terms(markup,locale):

    """Repair identified false-friend translations without altering SKU/specs.

    Rendered local HTML only: original D1 copy remains untouched.

    Plastic drinkware is neither liquid beverages nor a mechanical variator.

    """

    changes={

        "es":[("variadores de plástico","botellas de plástico"),

              ("bebidas de plástico","botellas de plástico")],

        "pt":[("bebidas de plástico","garrafas de plástico")],

    }

    for incorrect,correct in changes.get(locale,[]):

        pat=re.compile(re.escape(incorrect),re.I)

        def replacement(match):

            raw=match.group()

            if raw.isupper():return correct.upper()

            if raw[:1].isupper():return correct[:1].upper()+correct[1:]

            return correct

        markup=pat.sub(replacement,markup)

    return markup


# Offline compatibility for historical tests. Runtime document rendering uses
# the neutral owner name above.
correct_reviewed_drinkware_terms = normalize_drinkware_terms

def dedupe_catalog_cards(body):
    """Keep one localized product card per href before catalog enrichers run."""
    seen=set()
    pattern=re.compile(r'<a\b[^>]*\bdata-product-card\b[^>]*>[\s\S]*?</a>',re.I|re.S)
    def replace(match):
        card=match.group(0)
        opening=card.split(">",1)[0]
        href=re.search(r'\bhref=["\']([^"\']+)["\']',opening,re.I)
        if not href:
            return card
        url=href.group(1)
        if url in seen:
            return ""
        seen.add(url)
        return card
    return pattern.sub(replace,body)

def _localized_blog_card(slug,locale,fields,source):
    """Build a missing index card from the reviewed D1 article record."""
    title=str((fields or {}).get("title") or (source or {}).get("title") or "").strip()
    description=str((fields or {}).get("description") or (source or {}).get("description") or "").strip()
    cover=str((source or {}).get("cover") or "").strip()
    main=str((fields or {}).get("mainHtml") or "")
    cover_match=re.search(r'<div class="blog-detail__cover"><img\b[^>]*\bsrc="([^"]+)"',main,re.I)
    if cover_match and cover_match.group(1).startswith("/"):
        cover=cover_match.group(1)
    if not cover.startswith("/"):
        cover="/media/blog/"+cover.lstrip("/")
    prefix="/"+locale
    url=prefix+"/blog/"+slug+"/"
    category=html.escape(str((source or {}).get("group") or "BUYER RESOURCES").upper())
    return ('<article class="news-card"><a class="news-card__image" href="'+html.escape(url,quote=True)+'">'
            '<img src="'+html.escape(cover,quote=True)+'" alt="'+html.escape(title,quote=True)+'" loading="lazy"></a>'
            '<div class="news-card__info"><span class="news-card__category">'+category+'</span>'
            '<h3><a href="'+html.escape(url,quote=True)+'">'+html.escape(title)+'</a></h3>'
            '<p>'+html.escape(description)+'</p><a class="news-card__read" href="'+html.escape(url,quote=True)+'">Read Article →</a></div></article>')

def sort_localized_blog_index(body,ordered_slugs,replacements=None):
    """Order all localized cards by D1 and fill cards missing from an old index override."""
    if not ordered_slugs:
        return body
    replacements=replacements or {}
    cards=list(re.finditer(r'<article class="news-card">[\s\S]*?</article>',body,re.I))
    parsed=[]
    for match in cards:
        links=re.findall(r'href=["\']/((?:[a-z0-9_-]+/)?blog/([a-z0-9]+(?:-[a-z0-9]+)*)/)["\']',match.group(0),re.I)
        slugs={slug for _,slug in links}
        if len(slugs)!=1:
            return body
        slug=next(iter(slugs))
        if any(item[0]==slug for item in parsed):
            return body
        parsed.append((slug,match.group(0)))
    by_slug=dict(parsed)
    missing=[slug for slug in ordered_slugs if slug not in by_slug]
    if any(slug not in replacements for slug in missing):
        return body
    ordered_cards=[by_slug.get(slug) or replacements[slug] for slug in ordered_slugs]
    actual=[slug for slug,_ in parsed]
    if not missing and actual==list(ordered_slugs):
        return body
    if cards:
        separator=body[cards[0].end():cards[1].start()] if len(cards)>1 else "\n"
        replacement=separator.join(ordered_cards)
        return body[:cards[0].start()]+replacement+body[cards[-1].end():]
    grid=re.search(r'(<div class="blog-listing__grid">)([\s\S]*?)(</div>)',body,re.I)
    if not grid:
        return body
    replacement="\n".join(ordered_cards)
    return body[:grid.start(2)]+replacement+body[grid.end(2):]

def repair_blog_related_routes(body, locale, current_slug, blog_order, blog_sources, translated):
    """Keep localized Blog related cards on currently published D1 routes.

    A historical CMS row can retain a related slug after that article was
    retired. Do not emit a localized 404 or an untranslated stale card. Keep
    valid cards in place and replace each missing card with the first unused
    published D1 article, using its reviewed localized title/description.
    """
    if not re.fullmatch(r"/blog/[a-z0-9-]+/", current_slug):
        return body
    published = [str(slug) for slug in blog_order if str(slug) in blog_sources]
    if not published:
        return body
    card_pattern = re.compile(r'<article class="blog-related__item">[\s\S]*?</article>', re.I)
    cards = list(card_pattern.finditer(body))
    if not cards:
        return body
    route_pattern = re.compile(r'(?:/(?:es|pt|ru|tr))?/blog/([a-z0-9-]+)/', re.I)
    existing = []
    for match in cards:
        found = route_pattern.findall(match.group(0))
        existing.append(found[0] if len(found) == 1 else "")
    used = {slug for slug in existing if slug in published}
    replacements = {}
    for index, slug in enumerate(existing):
        if slug in published:
            continue
        fallback = next(
            (candidate for candidate in published
             if candidate not in used and candidate != current_slug),
            None,
        )
        if fallback is None:
            raise RuntimeError("No published D1 Blog route available for related card: " + current_slug)
        used.add(fallback)
        localized = translated.get(("/blog/" + fallback + "/", locale), {})
        source = blog_sources.get(fallback, {})
        title = str(localized.get("title") or source.get("title") or fallback)
        description = str(localized.get("description") or source.get("description") or "")
        prefix = "/" + locale
        replacements[index] = (
            '<article class="blog-related__item"><a href="' + prefix + '/blog/' + fallback + '/">'
            + html.escape(title, quote=True) + '</a><p>' + html.escape(description, quote=True)
            + '</p></article>'
        )
    if not replacements:
        return body
    output = []
    cursor = 0
    for index, match in enumerate(cards):
        output.append(body[cursor:match.start()])
        output.append(replacements.get(index, match.group(0)))
        cursor = match.end()
    output.append(body[cursor:])
    return "".join(output)

def relocate_product_intro(body):
    """Move the existing product intro below the full two-column product block.

    Preserve translated/editor-owned copy exactly; only change its layout position.
    """
    h1=re.search(r"<h1\b[^>]*>.*?</h1>",body,re.I|re.S)
    if not h1:
        return body
    rest=body[h1.end():]
    intro=re.match(r'\s*(<p\b[^>]*class="[^"]*\bcopy-muted\b[^"]*"[^>]*>.*?</p>)\s*(?=<table\b)',rest,re.I|re.S)
    if not intro:
        return body
    paragraph=html.unescape(intro.group(1))
    body=body[:h1.end()]+rest[intro.end():]
    if '<div class="product-detail__lead">' in body:
        return body
    start=body.find('<div class="product-detail">')
    if start<0:
        return body
    depth=0
    closing_end=None
    for match in re.finditer(r'<div\b[^>]*>|</div>',body[start:],re.I):
        token=match.group(0)
        if token.lower().startswith('</div'):
            depth-=1
            if depth==0:
                closing_end=start+match.end()
                break
        else:
            depth+=1
    if closing_end is None:
        raise RuntimeError("Cannot locate matching product-detail closing div")
    return body[:closing_end]+'<div class="product-detail__lead">'+paragraph+'</div>'+body[closing_end:]

def localize_blog_timeline(body,original,locale,route):

    """Reflect actual source publication/review dates in the translated page.

    Localized D1 HTML predates the truthful publication-vs-review distinction.

    Read dates from the canonical article HEAD; never backdate or guess dates.

    """

    if not re.fullmatch(r"/blog/[a-z0-9-]+/",route):return body

    def dated(key):

        match=re.search(r'<meta property="article:'+key+r'_time" content="(\d{4}-\d{2}-\d{2})">',original)

        return match.group(1) if match else None

    published,modified=dated("published"),dated("modified")

    if not published:return body  # No verified source date: preserve approved D1 copy.

    first,reviewed=LOCALIZED_DATE_LABELS[locale]

    timeline='<time datetime="'+published+'">'+html.escape(first)+" "+published+"</time>"

    if modified and modified>published:

        timeline+=' · <time datetime="'+modified+'">'+html.escape(reviewed)+" "+modified+"</time>"

    updated,count=re.subn(r'(<div class="blog-meta">\s*<span>[^<]*</span>\s*)(?:<span>.*?</span>|<time\b[^>]*>.*?</time>)(\s*</div>)',
        lambda match:match.group(1)+'<span>'+timeline+'</span>'+match.group(2),body,count=1,flags=re.S)

    if count!=1:raise RuntimeError("Cannot update localized blog date safely: "+locale+" "+route)

    return updated

BLOG_BYLINES = {
    "en": "By XUYI Bottles · Product Sourcing Editorial Team",
    "es": "Por XUYI Bottles · Equipo editorial de abastecimiento de productos",
    "pt": "Por XUYI Bottles · Equipa editorial de aprovisionamento de produtos",
    "ru": "XUYI Bottles · Редакционная команда по подбору продукции",
    "tr": "XUYI Bottles · Ürün tedarik editör ekibi",
}

def localize_blog_byline(body,locale,route):
    """Keep the visible author line in the same language as the article."""
    if not re.fullmatch(r"/blog/[a-z0-9-]+/",route):return body
    label=html.escape(BLOG_BYLINES.get(locale,BLOG_BYLINES["en"]))
    pattern=r'(<p class="blog-author-byline"><a\b[^>]*>).*?(</a></p>)'
    updated,count=re.subn(pattern,lambda match:match.group(1)+label+match.group(2),body,count=1,flags=re.S)
    return updated if count else body

def dedupe_blog_evidence_heading(body, route):
    """Remove a repeated visible evidence label from localized Blog HTML.

    Some already-approved D1 translation rows contain both an eyebrow and the
    same adjacent ``h2`` in the ``blog-evidence`` section. The row remains the
    owner-controlled source; this presentation guard removes only the
    redundant span during a locale build. A different eyebrow is preserved,
    and all other markup is returned byte-for-byte unchanged.
    """
    if not re.fullmatch(r"/blog/[a-z0-9-]+/", route):
        return body

    section_pattern = re.compile(
        r'<section\\b[^>]*class=["\\'][^"\\']*\\bblog-evidence\\b[^"\\']*["\\'][^>]*>[\\s\\S]*?</section>',
        re.I,
    )
    pair_pattern = re.compile(
        r'(<span\\b[^>]*class=["\\'][^"\\']*\\beyebrow\\b[^"\\']*["\\'][^>]*>)'
        r'([\\s\\S]*?)'
        r'(</span>)(\\s*)'
        r'(<h2\\b[^>]*>)([\\s\\S]*?)(</h2>)',
        re.I,
    )

    def normalized_visible(value):
        visible = html.unescape(re.sub(r"<[^>]+>", " ", value))
        return re.sub(r"[\\s.!?。！？:：]+", " ", visible).strip().casefold()

    def replace_section(section_match):
        section = section_match.group(0)

        def replace_pair(pair_match):
            if normalized_visible(pair_match.group(2)) != normalized_visible(pair_match.group(6)):
                return pair_match.group(0)
            # Keep the exact whitespace, h2 attributes and h2 content; only
            # the redundant eyebrow span is removed.
            return pair_match.group(4) + pair_match.group(5) + pair_match.group(6) + pair_match.group(7)

        return pair_pattern.sub(replace_pair, section)

    return section_pattern.sub(replace_section, body)

def dedupe_localized_blog_sections(body,route):
    """Hide exact repeated long section copy at render time.

    Existing translated D1 HTML is still the source record; this is a
    deterministic presentation guard for records created before the batch
    publisher learned to normalize section paragraphs. It only removes an
    identical long paragraph from a later ``blog-section`` and never touches
    headings, FAQ answers, tables, links, or other article regions.
    """
    if not re.fullmatch(r"/blog/[a-z0-9-]+/",route):
        return body
    seen=set()
    pattern=re.compile(
        r'(<section class="blog-section"[^>]*>[\s\S]*?<p\b[^>]*>)([\s\S]*?)(</p>[\s\S]*?</section>)',
        re.I,
    )
    def replace(match):
        chunks=[chunk.strip() for chunk in re.split(r"\n\s*\n",match.group(2)) if chunk.strip()]
        kept=[]
        for chunk in chunks:
            plain=html.unescape(re.sub(r"<[^>]+>"," ",chunk))
            key=re.sub(r"\s+"," ",plain).strip().casefold()
            if len(key)>=80 and key in seen:
                continue
            if key:
                seen.add(key)
            kept.append(chunk)
        return match.group(1)+"\n\n".join(kept)+match.group(3)
    return pattern.sub(replace,body)


