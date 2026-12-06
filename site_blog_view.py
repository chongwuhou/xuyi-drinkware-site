"""Blog-specific static rendering helpers.

The page renderer owns the shell and product pages; this module owns the
published Blog list/card view. Both use the same D1-backed build view model.
The route context is explicit so list ordering cannot depend on import state.
"""

from __future__ import annotations

import html
import re

from blog_view_model import published_blog_rows
from build_context import BuildContext, get_build_context


def _escape(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def sort_d1_blog_index(body: str, context: BuildContext | None = None) -> str:
    """Keep existing English cards in the published D1 order."""

    context = context or get_build_context()
    ordered = [
        str(row.get("slug"))
        for row in published_blog_rows(context)
        if row.get("status") == "published"
        and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(row.get("slug", "")))
    ]
    if not ordered or len(ordered) != len(set(ordered)):
        return body
    cards = list(re.finditer(r'<article class="news-card">[\s\S]*?</article>', body, re.I))
    if len(cards) != len(ordered):
        return body
    parsed = []
    for match in cards:
        links = re.findall(
            r'href=["\']/((?:[a-z0-9_-]+/)?blog/([a-z0-9]+(?:-[a-z0-9-]*)*)/)["\']',
            match.group(0),
            re.I,
        )
        slugs = {slug for _, slug in links}
        if len(slugs) != 1:
            return body
        parsed.append((next(iter(slugs)), match.group(0)))
    if len({slug for slug, _ in parsed}) != len(parsed) or {slug for slug, _ in parsed} != set(ordered):
        return body
    by_slug = dict(parsed)
    separator = body[cards[0].end():cards[1].start()] if len(cards) > 1 else ""
    replacement = separator.join(by_slug[slug] for slug in ordered)
    return body[:cards[0].start()] + replacement + body[cards[-1].end():]


def render_d1_blog_index(body: str, context: BuildContext | None = None) -> str:
    """Render every published D1 Blog row into the static English index."""

    posts = [
        row for row in published_blog_rows(context or get_build_context())
        if row.get("status") == "published"
        and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(row.get("slug", "")))
    ]
    if not posts:
        return body
    posts_by_slug = {str(row["slug"]): row for row in posts}
    cards = []
    for post in posts:
        slug = str(post["slug"])
        title = str(post.get("title") or "").strip()
        description = str(post.get("description") or "").strip()
        cover = str(post.get("cover") or "").strip()
        try:
            from blog_editorial_relations import cover_path
            baseline = str(posts_by_slug[slug].get("cover") or "")
            if baseline and not baseline.startswith("/"):
                baseline = "/media/ppt/" + baseline
            if cover == baseline:
                cover = cover_path(slug)
        except (ImportError, KeyError):
            pass
        if len(title) < 12 or len(description) < 25 or not cover.startswith("/"):
            raise ValueError("Published D1 Blog row has incomplete index fields: " + slug)
        url = "/blog/" + _escape(slug) + "/"
        category = _escape(str(post.get("group") or "Buyer Resources").upper())
        cards.append(
            '<article class="news-card"><a class="news-card__image" href="' + url + '">'
            '<img src="' + _escape(cover) + '" alt="' + _escape(post.get("coverAlt") or title)
            + '" loading="lazy"></a><div class="news-card__info"><span class="news-card__category">'
            + category + '</span><h3><a href="' + url + '">' + _escape(title)
            + '</a></h3><p>' + _escape(description) + '</p><a class="news-card__read" href="'
            + url + '">Read Article →</a></div></article>'
        )
    pattern = re.compile(
        r'(<section class="section blog-listing"><div class="shell"><div class="blog-listing__grid">)'
        r'[\s\S]*?(</div></div></section>)',
        re.I,
    )
    updated, count = pattern.subn(lambda m: m.group(1) + "".join(cards) + m.group(2), body, count=1)
    if count == 1:
        return updated
    existing = list(re.finditer(r'<article class="news-card">[\s\S]*?</article>', body, re.I))
    if existing:
        separator = body[existing[0].end():existing[1].start()] if len(existing) > 1 else ""
        replacement = separator.join(cards)
        return body[:existing[0].start()] + replacement + body[existing[-1].end():]
    listing = '<section class="section blog-listing"><div class="shell"><div class="blog-listing__grid">'         + "".join(cards) + "</div></div></section>"
    main_close = re.search(r'</main>', body, re.I)
    return body[:main_close.start()] + listing + body[main_close.start():] if main_close else body + listing
