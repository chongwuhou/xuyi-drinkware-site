#!/usr/bin/env python3
"""Verify that an authenticated build cannot silently fall back to JSON."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = json.loads((ROOT / "data/product-editorial-modules.json").read_text(encoding="utf-8"))


def run(snapshot: Path, pending: str = "") -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    env["XUYI_BUILD_SNAPSHOT"] = str(snapshot)
    if pending:
        env["XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING"] = pending
    else:
        env.pop("XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING", None)
    return subprocess.run(
        [sys.executable, "-c", "import product_editorial_source; print(len(product_editorial_source.BUNDLE))"],
        cwd=ROOT, env=env, text=True, capture_output=True, check=False,
    )


with tempfile.TemporaryDirectory(prefix="xuyi-editorial-authority-") as directory:
    snapshot = Path(directory) / "snapshot.json"
    snapshot.write_text(json.dumps({"site": "xuyi-drinkware-site", "schemaVersion": 1}), encoding="utf-8")
    rejected = run(snapshot)
    assert rejected.returncode != 0 and "missing productEditorial" in (rejected.stdout + rejected.stderr)

    bootstrap = run(snapshot, "true")
    assert bootstrap.returncode == 0, bootstrap.stdout + bootstrap.stderr

    snapshot.write_text(json.dumps({
        "site": "xuyi-drinkware-site", "schemaVersion": 1, "productEditorial": BUNDLE,
    }), encoding="utf-8")
    d1 = run(snapshot)
    assert d1.returncode == 0, d1.stdout + d1.stderr

print("XUYI_PRODUCT_EDITORIAL_D1_AUTHORITY_PASSED")

