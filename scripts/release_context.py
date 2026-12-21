"""Explicit inputs and safety checks for the static release builder.

This module does not build pages or deploy anything.  It only resolves the
repository, snapshot, output directory and project identity used by one
release.  Keeping that contract in one small object removes the old implicit
sequence from ``build_release.py`` where callers had to remember to set
environment variables before importing renderer modules.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ReleaseContext:
    root: Path
    config: dict[str, Any]
    dist: Path
    snapshot: Path
    state: dict[str, Any]

    @classmethod
    def load(cls, root: Path) -> "ReleaseContext":
        config = json.loads((root / "deployment/site.config.json").read_text(encoding="utf-8"))
        snapshot = root / "_local_ops" / "build-snapshot.json"
        state: dict[str, Any] = {}
        if snapshot.is_file():
            state = json.loads(snapshot.read_text(encoding="utf-8"))
        return cls(root=root, config=config, dist=root / "dist", snapshot=snapshot, state=state)

    def validate_identity(self) -> None:
        expected = {
            "cloudflare.pagesProjectName": "xuyi-drinkware-site",
            "cloudflare.d1Database": "xuyi-drinkware-d1",
            "cloudflare.r2Bucket": "xuyi-drinkware-r2",
            "site.origin": "https://xuyibottles.com",
        }
        for path, required in expected.items():
            value: Any = self.config
            for part in path.split("."):
                value = value.get(part) if isinstance(value, dict) else None
            if value != required:
                raise RuntimeError(f"Refusing unexpected {path}: {value!r}")
        if not self.snapshot.is_file():
            raise RuntimeError(
                "Refusing release without an authenticated D1 snapshot; "
                "run scripts/fetch_build_snapshot.py first"
            )
        if (not isinstance(self.state, dict)
                or self.state.get("site") != "xuyi-drinkware-site"
                or self.state.get("schemaVersion") != 1):
            raise RuntimeError("Refusing non-XUYI build snapshot")
        for key in ("pages", "products", "blogPosts", "languages"):
            if not isinstance(self.state.get(key), (list, dict)):
                raise RuntimeError("D1 build snapshot is missing " + key)

        self.publish_revision

    @property
    def publish_revision(self) -> int:
        """The explicit D1 revision; a missing value is not revision zero."""
        value = self.state.get("publishRevision")
        if type(value) is not int or value < 0:
            raise RuntimeError("D1 build snapshot requires a non-negative integer publishRevision")
        return value

    def build_environment(self) -> dict[str, str]:
        env = {
            **os.environ,
            "XUYI_OUTPUT_DIR": "dist",
            "PYTHONDONTWRITEBYTECODE": "1",
            "XUYI_REQUIRE_D1_CATALOG": "1",
        }
        env["XUYI_BUILD_SNAPSHOT"] = str(self.snapshot)
        env["XUYI_PUBLISH_REVISION"] = str(self.publish_revision)
        return env

