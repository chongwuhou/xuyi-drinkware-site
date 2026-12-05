"""Verify the release workflow's source/build/artifact/online ordering."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
workflow = (ROOT / ".github/workflows/publish-xuyi.yml").read_text(encoding="utf-8")
build, deploy = workflow.split("  deploy-and-verify:", 1)


def position(text: str, marker: str) -> int:
    value = text.find(marker)
    assert value >= 0, "missing release stage marker: " + marker
    return value


source_end = position(build, "      - name: Build / Build from shared templates and source data")
build_validation = position(build, "      - name: Build / Validate release artifact and inquiry readiness")
second_build = position(build, "      - name: Build / Verify second clean source rebuild and CMS-owner priority")
artifact_revision = position(build, "      - name: Artifact / Expose validated publish revision")
artifact_upload = position(build, "      - name: Artifact / Upload validated static release")

assert position(build, "      - name: Source / Verify canonical human and AI operating runbook") < source_end
assert source_end < build_validation < second_build < artifact_revision < artifact_upload
assert "wrangler@4.148.0 pages deploy" not in build

download = position(deploy, "      - name: Artifact / Download validated static release")
deploy_pages = position(deploy, "      - name: Online / Deploy XUYI production")
verify_live = position(deploy, "      - name: Online / Verify XUYI live deployment")
assert download < deploy_pages < verify_live
assert "uses: actions/download-artifact@v4" in deploy
assert "uses: actions/upload-artifact@v4" in build
assert "python scripts/run_release_gate.py primary" in build
assert "python scripts/run_release_gate.py rebuild" in build
assert "python scripts/run_release_gate.py post-migration" in deploy

print("XUYI_RELEASE_STAGE_CONTRACT_PASSED")
