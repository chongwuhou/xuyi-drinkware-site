"""Contract checks for the one-time, conditional localized D1 migration.

The renderer must stay a pure D1/config reader. Exact historical corrections
belong to the migration endpoint and its CI runner, with an owner fingerprint
guard so a later human edit is never silently replaced.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


source = read("scripts/locale_route_source.py")
rules = read("scripts/locale_editorial_rules.py")
runner = read("scripts/repair_localized_source.py")
endpoint = read("functions/api/admin/page-translations.js")
translation_common = read("functions/_shared/page-translation-common.js")
auth = read("functions/_shared/build-auth.js")
workflow = read(".github/workflows/publish-xuyi.yml")

assert "locale_editorial_rules" not in source
assert "apply_route_editorial_rules" in runner
assert "conditional-source-migration" in endpoint
assert "expectedRaw" in endpoint
assert "translated_json=?" in endpoint
assert "changed by an owner" in endpoint
assert "bumpPublishRevision" in endpoint
assert "if (row.translated_json !== expectedRaw)" in endpoint
assert "The locale route source stage does not import this module" in rules
assert '"/api/build-snapshot"' in runner
assert '"/api/admin/blog"' not in auth
assert "rawJson" in runner
assert "legacy response" in runner
assert "limit={PAGE_SIZE}" in runner
assert "LIMIT ? OFFSET ?" in endpoint
assert "Invalid page translation pagination" in endpoint
assert "allowExplicitMigration" in translation_common
assert "conditional-source-migration" in endpoint
assert "authorizedExplicitPublishRequest" in translation_common
assert 'error.code == 401' in runner
assert 'path.startswith("/api/admin/page-translations")' in runner
assert "pages secret put XUYI_PUBLISH_TOKEN" in workflow
special = read("scripts/locale_route_special.py")
source_stage = read("scripts/locale_route_source.py")
assert "XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING" in special
assert "XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING" in source_stage
assert "blog_locale_meta" in source_stage
assert 'echo "XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING=true"' in workflow
assert "translation_index" in runner
assert "translated=translation_index" in runner

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from locale_editorial_rules import apply_route_editorial_rules
from about_company_page import render as render_about

duplicated = {"title": "About", "description": "Description", "mainHtml": render_about("es") * 2}
repaired = apply_route_editorial_rules(
    route="/about/", locale="es", fields=duplicated,
    original_owner_body=duplicated["mainHtml"], blog_sources={}, translated=duplicated,
)
assert repaired["mainHtml"].count('id="xuyi-about-company"') == 1

from blog_locale_meta import REFERENCE_ROUTE, OVERRIDES, apply as apply_blog_meta
from home_bpa_source import add_home_bpa_note, dedupe_home_bpa_note

duplicate = "same bicycle guide description"
for (route, locale), reviewed in OVERRIDES.items():
    source_fields = {"title": "CMS title", "description": duplicate, "mainHtml": "<p>owner body</p>"}
    translations = {
        (REFERENCE_ROUTE, locale): {"description": duplicate},
        (route, locale): {"description": duplicate},
    }
    fixed = apply_blog_meta(source_fields, route, locale, translations)
    assert fixed["description"] == reviewed
    assert fixed["title"] == source_fields["title"]
    owner_edit = {**source_fields, "description": "owner-edited unique description"}
    assert apply_blog_meta(owner_edit, route, locale, translations) is owner_edit

marker = '<div class="home-bpa-verification"><span>one</span></div>'
homepage = "<p>before</p>" + marker + "<p>middle</p>" + marker + "<p>after</p>"
assert dedupe_home_bpa_note(homepage).count('class="home-bpa-verification"') == 1
assert dedupe_home_bpa_note("<p>owner</p>" + marker).count('class="home-bpa-verification"') == 1
with_attributes = '<div data-source="cms" class="home-bpa-verification reviewed"><span>one</span></div>'
assert dedupe_home_bpa_note(with_attributes + with_attributes).count("home-bpa-verification") == 1
assert add_home_bpa_note(with_attributes, "es") == '<div data-source="cms" class="home-bpa-verification"><span>one</span></div>'
span_marker = '<span class="home-bpa-verification"><strong>one</strong></span>'
assert add_home_bpa_note(span_marker, "es") == '<span class="home-bpa-verification"><strong>one</strong></span>'
uppercase_marker = '<DIV class="home-bpa-verification"><SPAN>one</SPAN></DIV>'
assert add_home_bpa_note(uppercase_marker, "es") == uppercase_marker
hero_note = '<section><p class="hero__note">Owner-edited localized note</p></section>'
assert 'class="home-bpa-verification"' in add_home_bpa_note(hero_note, "es")
single_quote_hero = "<section><p class='hero__note'>Owner-edited localized note</p></section>"
assert 'class="home-bpa-verification"' in add_home_bpa_note(single_quote_hero, "pt")

# Owner-authored lookalikes are not migration markers or approved insertion anchors.
for owner in (
    '<div class="home-bpa-verification-shadow">Keep exactly.</div>',
    '<aside data-class="home-bpa-verification">Keep exactly.</aside>',
    """<aside title='editor class="home-bpa-verification"'>Keep exactly.</aside>""",
):
    assert dedupe_home_bpa_note(owner) == owner
    assert add_home_bpa_note(owner, "es") == owner
    original = owner + marker + owner + span_marker + owner
    expected = owner + marker + owner + owner
    assert add_home_bpa_note(original, "es") == expected
    assert add_home_bpa_note(expected, "es") == expected

for owner in ('<p data-class="hero__note">Keep.</p>', '<p class="hero__note-shadow">Keep.</p>'):
    assert add_home_bpa_note(owner, "pt") == owner

mixed = """<div data-class="home-bpa-verification" CLASS='editor home-bpa-verification reviewed'>one</div>"""
normalized = '<div data-class="home-bpa-verification" class="home-bpa-verification">one</div>'
assert dedupe_home_bpa_note(mixed) == normalized
assert dedupe_home_bpa_note(normalized) == normalized

print("XUYI_LOCALIZED_SOURCE_MIGRATION_CONTRACT_PASSED")


