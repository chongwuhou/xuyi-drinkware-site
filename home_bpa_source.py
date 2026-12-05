"""Conditional BPA enquiry prompt, generated from approved homepage source HTML.

This is *not* a BPA-free certification. Only a known unchanged hero-note
element may receive the badge; editor-selected D1 content overrides it.
"""
from html import escape
from pathlib import Path
import json,re

_SOURCE={
"en":("Taizhou, China · Plastic drinkware · OEM/ODM inquiries","BPA-FREE?","Ask for material and test verification by model"),
"es":("Taizhou, China · Botellas de plástico · Consultas OEM/ODM","¿Sin BPA?","Solicite verificación del material y ensayos según el modelo"),
"pt":("Taizhou, China · Artigos para bebidas de plástico · Consultas de OEM/ODM","SEM BPA?","Peça verificação de material e ensaios por modelo"),
"ru":("Тайчжоу, Китай · Пластиковая посуда для питья · Запросы OEM/ODM","БЕЗ BPA?","Запросите документы на материал и испытания для модели"),
"tr":("Taizhou, Çin · Plastik içecek ürünleri · OEM/ODM talepleri","BPA İÇERMEZ Mİ?","Modele özel malzeme ve test doğrulaması isteyin")
}

_MARKER_RE = re.compile(
    r'''<(?P<tag>[a-z][\w:-]*)\b(?=[^>]*\bclass\s*=\s*["'][^"']*\bhome-bpa-verification\b[^"']*["'])[^>]*>[\s\S]*?</(?P=tag)>''',
    re.IGNORECASE,
)

_HERO_NOTE_RE = re.compile(
    r'''<p\b(?=[^>]*\bclass\s*=\s*["'][^"']*\bhero__note\b[^"']*["'])[^>]*>[\s\S]*?</p>''',
    re.IGNORECASE,
)


def _canonicalize_marker(body, match):
    block = re.sub(
        r'''\bclass\s*=\s*["'][^"']*\bhome-bpa-verification\b[^"']*["']''',
        'class="home-bpa-verification"',
        match.group(0),
        count=1,
    )
    return body[: match.start()] + block + body[match.end() :]


def dedupe_home_bpa_note(body):
    """Keep the first reviewed homepage verification note only.

    This is used by the guarded source migration and its one bootstrap build.
    It never rewrites a homepage without at least two exact verification
    blocks, so an owner-authored single block remains untouched.
    """
    matches = list(_MARKER_RE.finditer(body))
    if not matches:
        return body
    if len(matches) == 1:
        return _canonicalize_marker(body, matches[0])
    first_end = matches[0].end()
    tail = _MARKER_RE.sub("", body[first_end:])
    updated = body[:first_end] + tail
    return _canonicalize_marker(updated, _MARKER_RE.search(updated))


def add_home_bpa_note(body,locale):
    if locale not in _SOURCE:return body
    if _MARKER_RE.search(body):return dedupe_home_bpa_note(body)
    _note,label,description=_SOURCE[locale]
    hero_notes=list(_HERO_NOTE_RE.finditer(body))
    if len(hero_notes)!=1:return body  # changed CMS hero or unsupported new layout
    marker=('<div class="home-bpa-verification">'
            '<span class="home-bpa-verification__icon" aria-hidden="true">?</span>'
            '<span><strong>'+escape(label)+'</strong><small>'+escape(description)+'</small></span></div>')
    anchor=hero_notes[0]
    return body[:anchor.end()]+marker+body[anchor.end():]

