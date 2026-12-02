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
    page_pipeline = source("site_route_pipeline.py")
    assert "def build_url" in page_pipeline
    assert "from site_page_pipeline import URLS, build_url, dedupe_catalog_cards" in renderer
    assert "import site_route_pipeline as _route" in source("site_page_pipeline.py")
    assert "def build_url" not in renderer, "site_renderer.py must remain a public facade, not the route pipeline"

    editorial = source("blog_editorial.py")
    assert "from blog_view_model import BLOG_POSTS as GUIDES" in editorial
    assert "data/blog-guides.json" not in editorial
    assert "blog_editorial_inline" not in editorial
    assert "data/" not in editorial
    blog_model = source("blog_view_model.py")
    assert "blog_catalog_source" not in blog_model
    assert "data/blog-guides.json" not in blog_model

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
    route_view = source("functions/_shared/blog-route-view.js")
    assert "export function prepareBlogPost" in route_view
    assert "export function renderBlogListing" in route_view
    assert "prepareBlogPost" in runtime and "renderBlogListing" in runtime
    assert "ORIGINAL_COVERS" not in runtime
    assert "SEARCH_ROLES" not in runtime
    assert "../../data/" not in route_view
    blog_cms = source("functions/_shared/blog-cms.js")
    assert "../../data/" not in blog_cms
    assert "SOURCE_BLOG_GUIDES" not in blog_cms

    translation_queue = source("functions/_shared/translation.js")
    translation_provider = source("functions/_shared/translation-provider.js")
    assert 'from "./translation-provider.js"' in translation_queue
    assert "https://translation.googleapis.com" not in translation_queue
    assert "https://api-free.deepl.com" not in translation_queue
    assert "translation.googleapis.com" in translation_provider

    page_router = source("functions/api/admin/page-translations.js")
    assert 'from "../../_shared/blog-translation-service.js"' in page_router
    assert 'from "../../_shared/product-translation-service.js"' in page_router
    assert "sortLocalizedBlogIndexByD1Order" not in page_router
    assert "canonicalProductSlug" not in page_router
    assert "page:/blog/" not in page_router
    assert "CREATE TABLE" not in page_router

    locale_renderer = source("scripts/render_locales.py")
    locale_pipeline = source("scripts/locale_release_pipeline.py")
    locale_routes = source("scripts/locale_route_renderer.py")
    locale_context = source("scripts/locale_build_context.py")
    assert "from locale_build_context import load_reviewed_snapshot" in locale_renderer
    assert "from locale_release_pipeline import (" in locale_renderer
    assert "def render_locales(data)" in locale_pipeline
    assert "from locale_route_renderer import render_localized_routes" in locale_pipeline
    assert "def render_localized_routes" in locale_routes
    assert "from locale_build_context import (" in locale_pipeline
    assert "SNAPSHOT=ROOT" not in locale_renderer
    assert "def load_reviewed_snapshot" in locale_context
    assert "def live_locales" in locale_context
    assert "from locale_content_stages import (" in locale_pipeline
    assert "from locale_metadata_stages import (" in locale_pipeline
    assert "from locale_media_stages import ensure_blog_image_geometry" in locale_pipeline
    for moved in ("def localize_structured_data", "def translate_chrome", "def ensure_blog_image_geometry"):
        assert moved not in locale_pipeline

    english_build = source("build.py")
    english_sitemap = source("scripts/english_sitemap.py")
    assert "from scripts.english_sitemap import write_english_sitemap" in english_build
    assert "write_english_sitemap(" in english_build
    assert "<urlset" not in english_build
    assert "def write_english_sitemap" in english_sitemap
    assert "def write_english_sitemap" not in english_build
    catalog_renderer = source("site_renderer.py")
    catalog_model = source("catalog_view_model.py")
    assert "from catalog_view_model import CAT, NEW_PRODUCT_COUNT, SERIES" in catalog_renderer
    assert "data/products.json" not in catalog_renderer
    assert "data/excel-images.json" not in catalog_renderer
    assert "def append_new_products" not in catalog_renderer
    assert "from blog_view_model import ARTICLES, BLOG_POSTS" in catalog_renderer
    assert "def render_d1_blog_index" not in catalog_renderer
    assert "def sort_d1_blog_index" not in catalog_renderer
    assert "from site_template_render import" in catalog_renderer
    assert "def read_template" not in catalog_renderer
    assert "from site_page_shell import" in catalog_renderer
    assert "from site_catalog_render import" in catalog_renderer
    assert "from site_renderer" not in catalog_model
    assert "D1 product-field overrides" in catalog_model
    locale_finalize = source("scripts/locale_release_finalize.py")
    assert "def finalize_locale_release" in locale_finalize
    assert "finalize_locale_release(DIST, ORIGIN, ready, live, translated, created)" in locale_pipeline
    assert "XUYI_REVIEWED_LOCALIZED_PAGES" not in locale_renderer
    legacy_map = source("docs/LEGACY_SOURCE_MAP.md")
    assert "Cloudflare D1/CMS" in legacy_map
    assert "禁止创建新的日期批次文件" in legacy_map

    release_builder = source("scripts/build_release.py")
    assert 'shutil.copytree(ROOT/"assets",DIST/"assets",ignore=shutil.ignore_patterns("*.md"),dirs_exist_ok=True)' in release_builder
    assert 'shutil.copytree(ROOT/"admin",DIST/admin_slug,dirs_exist_ok=True)' in release_builder

    print("XUYI_ARCHITECTURE_BOUNDARIES_PASSED")


if __name__ == "__main__":
    main()
