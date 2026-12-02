"""D1 locale build entrypoint.

Snapshot loading stays here; the transformation pipeline is owned by
locale_release_pipeline.py so tests and future callers can pass an explicit
D1 snapshot without hidden I/O.
"""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))

from locale_build_context import load_reviewed_snapshot
import locale_release_pipeline as _pipeline
from locale_release_pipeline import (
    BLOG_DATE_LABELS,
    CONTACT_FORM_TRANSLATIONS,
    GALLERY_FALLBACK_TITLES,
    ORIGIN,
    ROOT,
    RUNTIME_UI_TRANSLATIONS,
    UI_TRANSLATIONS,
    dedupe_localized_blog_sections,
    ensure_blog_image_geometry,
    render_locales,
)

# Compatibility surface for tests and small internal tools that historically
# patched the output directory on this module. The pipeline receives the same
# explicit override before each run; production still uses the D1-owned path.
DIST=_pipeline.DIST

def main():
    _pipeline.DIST=DIST
    data=load_reviewed_snapshot()
    if data is not None:
        render_locales(data)

if __name__=="__main__":
    main()

