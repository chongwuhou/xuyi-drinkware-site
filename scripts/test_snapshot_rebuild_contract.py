"""Offline checks for one fresh input, two clean builds, and a fail-closed production fence."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import shutil
import subprocess
import sys
import textwrap

ROOT = Path(__file__).resolve().parents[1]
workflow = (ROOT / ".github/workflows/publish-xuyi.yml").read_text(encoding="utf-8")
build, deploy = workflow.split("  deploy-and-verify:", 1)
fetch = "python scripts/fetch_build_snapshot.py"
generate = "python scripts/build_release.py"
snapshot = "_local_ops/build-snapshot.json"
record = 'sha256sum ' + snapshot + ' > "$RUNNER_TEMP/xuyi-snapshot.sha256"'
verify = 'sha256sum --strict --check "$RUNNER_TEMP/xuyi-snapshot.sha256"'
assert build.count(fetch) == 1, "running the clean rebuild must not redownload mutable D1 content"
assert build.count(generate) == 2 and deploy.count(fetch) == 1, "keep both builds and the post-migration refetch"
assert build.index("test ! -e " + snapshot) < build.index(fetch) < build.index(record) < build.index(generate)
assert build.index(generate) < build.index(verify) < build.rindex(generate) < build.rindex(verify) < build.index("Artifact / Expose validated publish revision")
assert build.count("actions/cache@") == 0 and "xuyi-snapshot.sha256" not in deploy
assert "set -euo pipefail" in deploy and '"$SITE_ORIGIN/api/publish-state"' in deploy
auth = (ROOT / "functions/_shared/build-auth.js").read_text(encoding="utf-8")
allowlist = auth.split("const BUILD_READ_PATHS", 1)[1].split("]);", 1)[0]
assert '"/api/publish-state"' in allowlist, "the CI credential must be allowed to read the revision endpoint"
download = deploy.index("uses: actions/download-artifact@v4")
sync = deploy.index("run: node scripts/sync_model_overflow.mjs")
check = 'bash "$RUNNER_TEMP/xuyi-revision-fence.sh" "$XUYI_PUBLISH_REVISION"'
publish = "npx --yes wrangler@4.148.0 pages deploy"
assert download < deploy.index(check) < sync < deploy.index(check, sync) < deploy.index(publish)
after = deploy.split("Online / Rebuild and republish after source migration", 1)[1]
assert after.index(fetch) < after.index("run_release_gate.py post-migration") < after.index('bash "$RUNNER_TEMP/xuyi-revision-fence.sh" "$current"') < after.index(publish)

# Run the actual release check from the workflow, against local fixture files only.
body = deploy.split("python - \"$1\" <<'PY'\n", 1)[1].split("\n          PY\n", 1)[0]
fence = textwrap.dedent(body)
with TemporaryDirectory() as scratch:
    base = Path(scratch)
    (base / "dist").mkdir()
    env = dict(os.environ, RUNNER_TEMP=scratch, GITHUB_SHA="synthetic-source")
    def verify_fence(approved, live, revision, sha="synthetic-source", project="xuyi-drinkware-site"):
        (base / "xuyi-live-revision.json").write_text(json.dumps(live), encoding="utf-8")
        (base / "dist/build-meta.json").write_text(json.dumps({"pagesProject":project,"sourceRevision":sha,"publishRevision":revision}), encoding="utf-8")
        return subprocess.run([sys.executable, "-c", fence, str(approved)], cwd=base, env=env, capture_output=True).returncode == 0
    def live(rev): return {"publishRequestedAt":"", "publishRevision":rev}
    assert verify_fence(1103, live(1103), 1103) and verify_fence(0, live(0), 0)
    for approved, state, rev in [(1103,live(1104),1103),(1103,live(1102),1103),(1102,live(1103),1103),
        (0,{},0),(0,live(False),0),(1,live(1),True),(1,live("1"),1),(1,live(1),"1"),
        (2**53,live(2**53),2**53),(-1,live(-1),-1),(1,{"publishRequestedAt":12,"publishRevision":1},1)]:
        assert not verify_fence(approved,state,rev), (approved,state,rev)
    assert not verify_fence(1, live(1), 1, sha="another-source")
    assert not verify_fence(1, live(1), 1, project="another-site")
    if shutil.which("sha256sum"):
        directory = base / "_local_ops"
        directory.mkdir()
        payload = base / snapshot
        payload.write_bytes(b'{"fixture":1}')
        checksum = subprocess.check_output(["sha256sum",snapshot], cwd=base)
        def digest_ok():
            return subprocess.run(["sha256sum","--strict","--check","-"],input=checksum,cwd=base,capture_output=True).returncode == 0
        assert digest_ok()
        payload.write_bytes(b'{"fixture":2}')
        assert not digest_ok()
        payload.unlink()
        assert not digest_ok()
print("XUYI_SNAPSHOT_REBUILD_AND_REVISION_FENCE_PASSED")
