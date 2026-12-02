"""D1-owned localized Blog editorial helpers.

Reviewed inline links are migrated into each published Blog row's
``reviewed_inline`` field. This module remains a narrow compatibility adapter
for the locale build; it does not read historical JSON batches.
"""

from __future__ import annotations

import html
import re


LANGS = ("es", "pt", "ru", "tr")
MODEL_LABEL = {"es": "modelo", "pt": "modelo", "ru": "модель", "tr": "model"}
SECTION = re.compile(r'(<section class="blog-section"[^>]*><h2>.*?</h2><p>)(.*?)(</p></section>)', re.S)


def _note_html(post: dict, section_index: int, locale: str) -> str:
    reviewed = post.get("reviewed_inline") or {}
    notes = [item for item in reviewed.get("notes", []) if item.get("section") == section_index]
    if not notes:
        return ""
    item = notes[0]
    pattern = str((item.get("text") or {}).get(locale) or "")
    sku = str(item.get("sku") or "")
    if pattern.count("{model}") != 1 or not re.fullmatch(r"[0-9]+", sku):
        raise ValueError(f"Invalid localized model annotation: {post.get('slug')} {locale}")
    front, back = pattern.split("{model}")
    label = f"{MODEL_LABEL.get(locale, 'model')} {sku}"
    href = f"/{locale}/products/{sku}/"
    link = f'<a class="blog-editorial__product-link" href="{href}">{html.escape(label)}</a>'
    return (
        f' <span class="blog-editorial__product-note" data-editorial-model="{html.escape(sku)}">'
        f"{html.escape(front)}{link}{html.escape(back)}</span>"
    )


def reviewed_localized_article(body: str, route: str, locale: str, source_original: str, post: dict | None = None) -> str:
    """Render a reviewed D1 row without a repository content fallback."""
    if locale not in LANGS or not route.startswith("/blog/") or not isinstance(post, dict):
        return body
    reviewed = post.get("reviewed_inline")
    if not isinstance(reviewed, dict) or 'data-editorial-model="' in body:
        return body
    sections = SECTION.findall(body)
    if not sections:
        return body
    output = body
    offset = 0
    for index, match in enumerate(sections):
        note = _note_html(post, index, locale)
        if not note:
            continue
        start = match.start() + len(match[1]) + len(match[2]) + offset
        output = output[:start] + note + output[start:]
        offset += len(note)
    return output


def english_note(slug: str, section_index: int) -> str:
    """Legacy entry point; English notes are rendered from the D1 row."""
    return ""

