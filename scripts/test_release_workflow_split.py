"""Guard the two-job release boundary.

This deliberately checks the source contract without depending on PyYAML in
the build image: build validation creates a short-lived artifact, and only
the deploy job owns Wrangler/Pages publication.
"""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/publish-xuyi.yml").read_text(encoding="utf-8")

for marker in (
    "  build-and-validate:",
    "  deploy-and-verify:",
    "credential_ready: ${{ steps.credential.outputs.ready }}",
    "build_needed: ${{ steps.plan.outputs.needed }}",
    "migration_pending: ${{ steps.source-migration-before.outputs.pending }}",
    "localized_migration_pending: ${{ steps.localized-source-migration-before.outputs.pending }}",
    "uses: actions/upload-artifact@v4",
    "uses: actions/download-artifact@v4",
):
    assert marker in WORKFLOW, marker

build_block, deploy_block = WORKFLOW.split("  deploy-and-verify:", 1)
assert "wrangler@4.148.0 pages deploy" not in build_block
assert "wrangler@4.148.0 pages deploy" in deploy_block
# Both release paths must verify the live response using the strict CLI. Its
# SHA/project/revision semantics are exercised by test_build_snapshot_revision.mjs.
for step_name, probe in (
    ("Verify XUYI live deployment", "xuyi_check"),
    ("Verify final XUYI deployment after source migration", "xuyi_final_check"),
):
    header = f"      - name: Online / {step_name}\n"
    assert deploy_block.count(header) == 1, step_name
    step = deploy_block.split(header, 1)[1].split("      - name:", 1)[0]
    assert "continue-on-error:" not in step, step_name
    lines = [line.strip() for line in step.splitlines()]
    probe_cmd = (
        f'if curl --fail --silent --show-error --retry 2 '
        f'"$SITE_ORIGIN/build-meta.json?{probe}=$n&sha=$GITHUB_SHA" '
        '| node scripts/read_release_revision.mjs verify-live; then'
    )
    check = lines.index(probe_cmd)
    assert lines.index("set -euo pipefail") < check, step_name
    assert lines.index("exit 0") == check + 2, step_name
    assert lines[check + 3] == "fi" and lines[-1] == "exit 1", step_name
assert "xuyi-pages-release-${{ github.run_id }}" in build_block
assert "xuyi-pages-release-${{ github.run_id }}" in deploy_block
assert "Require bootstrap Blog migration to change D1" in deploy_block
assert "Require bootstrap localized migration to change D1" in deploy_block
assert "steps.localized-source-migration-after.outputs.localized_changed != '0'" in deploy_block

print("XUYI_RELEASE_WORKFLOW_SPLIT_PASSED")

