"""Contract checks for the one-time, conditional localized D1 migration.

The renderer must stay a pure D1/config reader. Exact historical corrections
belong to the migration endpoint and its CI runner, with an owner fingerprint
guard so a later human edit is never silently replaced.
"""
from pathlib import Path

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

print("XUYI_LOCALIZED_SOURCE_MIGRATION_CONTRACT_PASSED")

