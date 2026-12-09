"""Display-only repair for the five reviewed transparent homepage catalogue cards."""
import re

from product_locale_seo import TRANSPARENT
from product_slug_fix import ALIASES, REVERSE
from product_source_identity import LOCAL_MODEL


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
