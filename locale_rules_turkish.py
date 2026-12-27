"""Canonical Turkish terminology rules for localized D1 content.

This owner contains only the reviewed, exact-match correction.  The old
``turkish_bottle_cap_source`` module remains a compatibility wrapper for
historical tests and migration scripts; production locale code imports this
module instead.
"""

from hashlib import sha256
import json
from pathlib import Path


_RULES = json.loads(
    (Path(__file__).resolve().parent / "data/turkish-bottle-cap-review.json")
    .read_text(encoding="utf8")
)


def reviewed_turkish_bottle_caps(route, locale, fields):
    if locale != _RULES["locale"] or route not in _RULES["originalFields"]:
        return fields
    updated = None
    for field, source_sha in _RULES["originalFields"][route].items():
        value = fields.get(field)
        if not isinstance(value, str) or sha256(value.encode("utf8")).hexdigest() != source_sha:
            continue
        if _RULES["legacy"] not in value:
            raise ValueError("Reviewed D1 translation fingerprint missing old Turkish phrase: " + route)
        if updated is None:
            updated = fields.copy()
        updated[field] = value.replace(_RULES["legacy"], _RULES["corrected"])
    return updated if updated is not None else fields

