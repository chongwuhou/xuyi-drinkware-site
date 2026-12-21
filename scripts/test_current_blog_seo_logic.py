#!/usr/bin/env python3
"""Pure contract checks for the maintained Blog SEO gate."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_current_blog_seo import (
    BAD_TRANSLATION_FRAGMENTS,
    assert_no_known_bad_translation_fragments,
)


for locale, fragments in BAD_TRANSLATION_FRAGMENTS.items():
    assert_no_known_bad_translation_fragments(locale, "A reviewed localized article with clean terminology.")
    for fragment in fragments:
        try:
            assert_no_known_bad_translation_fragments(locale, "clean prefix " + fragment + " clean suffix")
        except AssertionError:
            pass
        else:
            raise AssertionError((locale, fragment, "known bad fragment was not rejected"))

print("CURRENT_BLOG_SEO_LOGIC_PASSED", len(BAD_TRANSLATION_FRAGMENTS), "locales")
