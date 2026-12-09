"""Verify the release workflow's source/build/artifact/online ordering."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import os
import subprocess
import sys

from release_context import ReleaseContext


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

def assert_release_revision_contract():
    import build_release

    with TemporaryDirectory() as test_dir:
        root = Path(test_dir)
        (root / "deployment").mkdir()
        (root / "_local_ops").mkdir()
        (root / "deployment/site.config.json").write_bytes(
            (ROOT / "deployment/site.config.json").read_bytes()
        )
        snapshot = root / "_local_ops/build-snapshot.json"
        dist = root / "dist"
        dist.mkdir()
        marker = dist / "previous.txt"
        marker.write_text("preserve", encoding="utf-8")
        state = {"site": "xuyi-drinkware-site", "schemaVersion": 1,
                 "pages": {}, "products": [], "blogPosts": [], "languages": []}

        for malformed in ({}, {"publishRevision": None}, {"publishRevision": True},
                          {"publishRevision": -1}, {"publishRevision": "1103"},
                          {"publishRevision": 1.5}):
            snapshot.write_text(json.dumps(state | malformed), encoding="utf-8")
            with patch.object(build_release, "ROOT", root), patch.object(
                build_release, "prepare_static_tree"
            ) as generate:
                try:
                    build_release.main()
                except SystemExit as exc:
                    assert "non-negative integer publishRevision" in str(exc)
                else:
                    raise AssertionError(f"bad snapshot accepted: {malformed}")
                generate.assert_not_called()
                assert marker.read_text(encoding="utf-8") == "preserve"

        with patch.dict(os.environ, {"XUYI_BUILD_SNAPSHOT": "stale", "XUYI_PUBLISH_REVISION": "1"}):
            for explicit in (0, 1103):
                snapshot.write_text(json.dumps(state | {"publishRevision": explicit}), encoding="utf-8")
                release = ReleaseContext.load(root)
                release.validate_identity()
                env = release.build_environment()
                assert env["XUYI_BUILD_SNAPSHOT"] == str(snapshot)
                assert env["XUYI_PUBLISH_REVISION"] == str(explicit)
                assert env["XUYI_REQUIRE_D1_CATALOG"] == "1"
                assert os.environ["XUYI_PUBLISH_REVISION"] == "1"


assert_release_revision_contract()
subprocess.run(["node", "scripts/test_build_snapshot_revision.mjs"], cwd=ROOT, check=True)
subprocess.run(["node", "scripts/test_publish_revision_atomic.mjs"], cwd=ROOT, check=True)
subprocess.run([sys.executable, "-B", "scripts/test_shaker_wholesale_editorial_locales.py"], cwd=ROOT, check=True)
subprocess.run([sys.executable, "-B", "scripts/test_home_variant_badges.py"], cwd=ROOT, check=True)
subprocess.run([sys.executable, "-B", "scripts/test_localized_blog_hero_owner_alt.py"], cwd=ROOT, check=True)
subprocess.run([sys.executable, "-B", "scripts/test_shaker_final_document.py"], cwd=ROOT, check=True)
print("XUYI_RELEASE_STAGE_CONTRACT_PASSED")
