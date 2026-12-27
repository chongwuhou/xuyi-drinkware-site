"""Compatibility exports for the canonical reviewed opening bundle.

The old filename is retained for scripts that imported it, but it is no
longer a second runtime pipeline.
"""

from product_editorial_openings import (
    CATEGORY,
    SECOND_WAVE,
    SECOND_WAVE_COPY as COPY,
    SELECTED_GROUP,
    editor_intro,
)

EN = SECOND_WAVE["en"]
LOCALES = SECOND_WAVE["locales"]
OWNER = SECOND_WAVE["owner"]
ADDENDA = SECOND_WAVE["addenda"]
