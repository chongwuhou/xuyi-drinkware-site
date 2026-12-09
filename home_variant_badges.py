"""Source label helpers for the homepage catalogue. Preserve owner-edited alternatives."""
import json
from pathlib import Path
import re

from product_locale_seo import TRANSPARENT
from product_slug_fix import ALIASES, REVERSE
from product_source_identity import LOCAL_MODEL


def product_photo_label(name, model):
    """Append the generated model label only if it is not already the name suffix."""
    name, model = name.strip(), model.strip()
    if not model:
        return name
    if re.search(r"(?:^|\s)Model\s+" + re.escape(model) + r"$", name, flags=re.I):
        return name
    return f"{name} Model {model}".strip()


# Earlier catalog homepage templates embedded seven English shaker image labels.
# Match the reviewed card route, photo and full old value, never a CMS custom ALT.
_LEGACY_SHAKER_SLIDE = {"501":"091","502":"092","507":"093","509":"094",
                        "510":"095","5247":"096","5248":"096"}


def badge_value(slug, text, locale):
    canonical = ALIASES.get(slug, slug)
    if canonical not in REVERSE or locale not in TRANSPARENT:
        return text
    model = canonical.split("-", 1)[0]
    if text != f"{LOCAL_MODEL[locale]} {model}透明款":
        return text
    return f"{LOCAL_MODEL[locale]} {model} ({TRANSPARENT[locale]})"


# Only the exact card and badge markup owned by bottle_collection_tabs.
# No whole-document text substitutions; do not reserialize CMS-authored HTML.
_CARD = re.compile(r'(<a class="kreat-collections__item" href="/(?:(?P<lang>es|pt|ru|tr)/)?products/(?P<slug>[\w-]+)/">)(?P<body>(?:(?!<a\b|</a>).)*)(</a>)', re.S)
_BADGE = re.compile(r'(<span class="kreat-collections__model">)([^<>]*)(</span>)')


def repair_home_badges(markup, locale):
    def fix(card):
        if card["lang"] not in (None, locale):
            return card[0]
        def local(badge):
            return badge[1] + badge_value(card["slug"], badge[2], locale) + badge[3]
        return card[1] + _BADGE.sub(local, card["body"]) + "</a>"
    return _CARD.sub(fix, markup)


_DATA = Path(__file__).resolve().parent / "data"
_LOCALIZED_ALT = json.loads((_DATA / "home-shaker-photo-alt-signatures.json").read_text(encoding="utf-8"))
_REVIEWED_SHAKER_PATHS = {
    model: (row["old"], row["new"])
    for row in json.loads((_DATA / "gpt-reviewed-shaker-hd-20261013.json").read_text(encoding="utf-8"))["approved"]
    for model in row["skuIds"]
}


def repair_localized_home_photo_labels(markup, locale):
    """Replace only exact historical labels on their reviewed card/photo pair."""
    reviewed = _LOCALIZED_ALT.get(locale)
    if reviewed is None:
        return markup
    def fix(card):
        model = card["slug"]
        old = reviewed["legacy"].get(model)
        if not old or card["lang"] not in (None, locale):
            return card[0]
        body = card["body"]
        for src in _REVIEWED_SHAKER_PATHS.get(model, ()):
            prefix = f'<span class="kreat-collections__photo"><img src="{src}" alt="'
            expected = prefix + old + '"'
            if expected in body:
                updated = prefix + reviewed["label"].format(model=model) + '"'
                return card[1] + body.replace(expected, updated, 1) + "</a>"
        return card[0]
    return _CARD.sub(fix, markup)


def repair_legacy_home_photo_labels(markup):
    def fix(card):
        model = card["slug"]
        body = card["body"]
        if card["lang"] is None and model in _LEGACY_SHAKER_SLIDE:
            old_name = "Plastic Protein Shaker Bottle Model " + model
            prefix = '<span class="kreat-collections__photo"><img src="/media/ppt/slide-' + _LEGACY_SHAKER_SLIDE[model] + '.webp" alt="'
            body = body.replace(prefix + old_name + " Model " + model + '"',
                                prefix + old_name + '"', 1)
        return card[1] + body + "</a>"
    return _CARD.sub(fix, markup)
