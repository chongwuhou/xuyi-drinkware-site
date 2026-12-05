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
auth = read("functions/_shared/build-auth.js")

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
special = read("scripts/locale_route_special.py")
source_stage = read("scripts/locale_route_source.py")
workflow = read(".github/workflows/publish-xuyi.yml")
assert "XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING" in special
assert "XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING" in source_stage
assert 'echo "XUYI_LOCALIZED_SOURCE_MIGRATION_PENDING=true"' in workflow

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

print("XUYI_LOCALIZED_SOURCE_MIGRATION_CONTRACT_PASSED")

