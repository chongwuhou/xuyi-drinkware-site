"""Side-effect stages for the local static release build.

The release entry point only coordinates these stages. Each stage owns one
kind of filesystem work and receives the already validated ReleaseContext; it
does not read D1, deploy Pages, or edit tracked source data.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from admin_route import admin_path as resolve_admin_path
from home_banner_config import config_for, for_locale
from locale_registry import approved_locales
from plan_model_overflow import plan as plan_model_overflow
from product_slug_fix import source_redirects
from site_redirects import redirect_lines


def fail(message: str) -> None:
    raise SystemExit(message)


def prepare_static_tree(release):
    """Build English/localized pages and stage approved static assets."""
    config = release.config
    dist = release.dist
    state = release.state
    snapshot = release.snapshot
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)
    env = release.build_environment()
    if snapshot.is_file():
        os.environ["XUYI_BUILD_SNAPSHOT"] = str(snapshot)
        os.environ["XUYI_PUBLISH_REVISION"] = env["XUYI_PUBLISH_REVISION"]
    from prepare_responsive_images import prepare as prepare_responsive
    image_manifest, image_stage = prepare_responsive(snapshot)
    env["XUYI_RESPONSIVE_MANIFEST"] = str(image_manifest)
    subprocess.run([sys.executable, "build.py"], cwd=ROOT, env=env, check=True)
    shutil.copytree(
        ROOT / "assets",
        dist / "assets",
        ignore=shutil.ignore_patterns("*.md"),
        dirs_exist_ok=True,
    )
    admin_slug = resolve_admin_path(state.get("adminPath", "admin") if snapshot.is_file() else "admin")
    shutil.copytree(ROOT / "admin", dist / admin_slug, dirs_exist_ok=True)
    subprocess.run([sys.executable, "scripts/render_locales.py"], cwd=ROOT, env=env, check=True)
    shutil.copytree(image_stage, dist / "assets" / "responsive", dirs_exist_ok=True)
    return env, image_manifest, image_stage, admin_slug


def write_redirects_and_assets(dist: Path, state: dict) -> None:
    """Write redirects and immutable root assets from source-controlled inputs."""
    valid = redirect_lines(state.get("redirects", []))
    prefixes = [entry["pathPrefix"] for entry in approved_locales(state)]
    seen = {line.split(" ", 1)[0] for line in valid}
    valid += [line for line in source_redirects(prefixes) if line.split(" ", 1)[0] not in seen]
    if valid:
        (dist / "_redirects").write_text("\n".join(valid) + "\n", encoding="utf-8")
    for name in (
        "favicon.svg", "favicon.ico", "favicon-16.png", "favicon-32.png",
        "apple-touch-icon.png", "icon-192.png", "icon-512.png",
        "site.webmanifest", "_headers",
    ):
        shutil.copy2(ROOT / name, dist / name)


def plan_overflow(release, dist: Path):
    """Validate the static file budget without deleting published models."""
    overflow_dir = ROOT / "_local_ops" / "model-overflow"
    if overflow_dir.exists():
        shutil.rmtree(overflow_dir)
    config = release.config
    return plan_model_overflow(
        dist,
        overflow_dir,
        switch_at=int(config["build"]["warningFiles"]),
        target=int(config["build"].get("overflowTargetFiles", 15500)),
        hard_stop=int(config["build"]["hardLimitFiles"]),
    ), overflow_dir


def write_homepage_headers(dist: Path, state: dict, image_manifest: Path) -> None:
    """Write preload/cache headers and verify D1-selected banner assets."""
    home_headers = []
    for language in approved_locales(state):
        prefix = language["pathPrefix"]
        home_url = "/" + prefix + "/" if prefix else "/"
        first = for_locale(state, language["code"])[0]
        image = first["img"]
        if not image.startswith(("/media/", "/assets/")) or ".." in image:
            fail("Unsafe homepage preload image: " + image)
        prepared = json.loads(image_manifest.read_text(encoding="utf-8")).get(image)
        variants = (prepared or {}).get("variants") or []
        if variants:
            srcset = ", ".join(v["url"] + " " + str(v["w"]) + "w" for v in variants)
            home_headers.extend([
                home_url,
                '  Link: <' + variants[-1]["url"] + '>; rel="preload"; as="image"; imagesrcset="' + srcset + '"; imagesizes="(max-width: 760px) 92vw, 48vw"',
            ])
        else:
            home_headers.extend([home_url, '  Link: <' + image + '>; rel="preload"; as="image"'])
    home_headers.extend([
        "/admin/*", "  Cache-Control: no-store, max-age=0, must-revalidate",
        "/assets/admin-*", "  Cache-Control: no-store, max-age=0, must-revalidate",
        "/assets/xuyi-admin-bridge.js", "  Cache-Control: no-store, max-age=0, must-revalidate",
        "/assets/responsive/*", "  Cache-Control: public, max-age=31536000, immutable",
    ])
    (dist / "_headers").write_text("\n".join(home_headers) + "\n", encoding="utf-8")
    for slide in config_for(state)["slides"]:
        path = slide["img"]
        if path.startswith("/assets/") and not (dist / path.lstrip("/")).is_file():
            fail("Missing homepage banner asset: " + path)
