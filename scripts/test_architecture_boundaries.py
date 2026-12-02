#!/usr/bin/env python3
"""Small, deterministic guards for the XUYI module ownership boundaries.

This is intentionally a source check rather than a style linter. It protects
the few decisions that keep the build understandable: one build-context
loader, no wildcard import in the root orchestrator, stable project identity,
and static Blog output as the default.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def main() -> None:
    build_tree = ast.parse(source("build.py"), filename="build.py")
    wildcard_imports = [
        node
        for node in ast.walk(build_tree)
        if isinstance(node, ast.ImportFrom)
        and any(alias.name == "*" for alias in node.names)
    ]
    assert not wildcard_imports, "build.py must use explicit imports"

    renderer = source("site_renderer.py")
    context_import = "from site_context import ("
    assert context_import in renderer, "site_renderer.py must consume site_context"
    assert "XUYI_BUILD_SNAPSHOT" not in renderer, (
        "snapshot loading belongs to site_context.py, not the HTML renderer"
    )

    editorial = source("blog_editorial.py")
    assert "from site_context import BUILD_STATE, ROOT" in editorial
    assert "from site_renderer import BUILD_STATE" not in editorial

    mapping = json.loads(source("project-mapping.json"))
    forbidden_runtime_status = {
        "localProjectPath",
        "githubStatus",
        "cloudflareStatus",
        "launchStatus",
        "domainStatus",
    }
    assert not forbidden_runtime_status.intersection(mapping), (
        "project-mapping.json must not be treated as a stale deployment diary"
    )
    assert mapping["authority"] == {
        "businessData": "Cloudflare D1/CMS",
        "media": "Cloudflare R2",
        "sourceCode": "GitHub",
        "publicOutput": "Cloudflare Pages",
    }

    runtime = source("functions/blog/[[path]].js")
    assert '||"static"' in runtime, "Blog runtime must remain static by default"

    translation_queue = source("functions/_shared/translation.js")
    translation_provider = source("functions/_shared/translation-provider.js")
    assert 'from "./translation-provider.js"' in translation_queue
    assert "https://translation.googleapis.com" not in translation_queue
    assert "https://api-free.deepl.com" not in translation_queue
    assert "translation.googleapis.com" in translation_provider

    print("XUYI_ARCHITECTURE_BOUNDARIES_PASSED")


if __name__ == "__main__":
    main()
