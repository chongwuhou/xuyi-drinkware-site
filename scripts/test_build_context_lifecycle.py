"""Verify that importing build_context has no snapshot I/O side effect."""

from __future__ import annotations

import os
import subprocess
import sys


ROOT = os.path.dirname(os.path.dirname(__file__))
environment = dict(os.environ)
environment["XUYI_BUILD_SNAPSHOT"] = os.path.join(ROOT, "_missing_snapshot_for_import_test.json")

import_only = subprocess.run(
    [
        sys.executable,
        "-c",
        "import build_context, site_route_pipeline, site_build_pipeline; print(build_context.BUILD_OUTPUT_DIR)",
    ],
    cwd=ROOT,
    env=environment,
    capture_output=True,
    text=True,
)
assert import_only.returncode == 0, import_only.stderr

explicit_load = subprocess.run(
    [sys.executable, "-c", "import build_context; build_context.get_build_context()"],
    cwd=ROOT,
    env=environment,
    capture_output=True,
    text=True,
)
assert explicit_load.returncode != 0, "explicit context loading must validate the snapshot"

print("XUYI_BUILD_CONTEXT_LIFECYCLE_PASSED")

