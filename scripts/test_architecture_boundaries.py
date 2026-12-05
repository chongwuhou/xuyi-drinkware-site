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


def tree(path: str) -> ast.Module:
    return ast.parse(source(path), filename=path)


def imported_modules(path: str) -> set[str]:
    """Return module names from Python import syntax, not source substrings."""

    modules: set[str] = set()
    for node in ast.walk(tree(path)):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add("." * node.level + node.module)
    return modules


def has_function(path: str, name: str) -> bool:
    return any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name
        for node in ast.walk(tree(path))
    )


def top_level_calls(path: str) -> list[ast.Call]:
    """Return only calls executed while importing a module."""

    result: list[ast.Call] = []
    module = tree(path)
    for node in module.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        result.extend(child for child in ast.walk(node) if isinstance(child, ast.Call))
    return result


def assert_build_context_lifecycle() -> None:
    """The canonical context is lazy; compatibility projections are not loaders."""

    context_tree = tree("build_context.py")
    assert has_function("build_context.py", "get_build_context")
    assert not any(
        isinstance(call.func, ast.Attribute)
        and call.func.attr == "from_environment"
        for call in top_level_calls("build_context.py")
    ), "build_context.py must not construct a snapshot context during import"

    lazy_names = {
        target.id
        for node in context_tree.body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    }
    assert {"BUILD_CONTEXT", "BUILD_STATE", "BUILD_OUTPUT_DIR"}.issubset(lazy_names)
    assert any(
        isinstance(node, ast.FunctionDef) and node.name == "reset_build_context_for_tests"
        for node in context_tree.body
    )


def assert_locale_route_owners() -> None:
    """Locale route ownership is enforced through imports and public functions."""

    body_modules = imported_modules("scripts/locale_route_body.py")
    assert {
        "locale_route_blog",
        "locale_route_catalog",
        "locale_route_home",
        "locale_route_product",
        "locale_route_special",
    }.issubset(body_modules)
    assert has_function("scripts/locale_route_body.py", "prepare_localized_route")
    assert len(source("scripts/locale_route_body.py").splitlines()) < 120

    source_modules = imported_modules("scripts/locale_route_source.py")
    assert "locale_route_blog_source" in source_modules
    assert "locale_editorial_rules" in source_modules
    assert not {
        "blog_media_source",
        "blog_listing_layout",
        "locale_content_stages",
    }.intersection(source_modules)
    assert has_function("scripts/locale_route_blog_source.py", "prepare_blog_source_fields")
    assert has_function("scripts/locale_route_blog.py", "prepare_blog_route_body")
    assert has_function("scripts/locale_route_product.py", "apply_product_enrichment")
    assert has_function("scripts/locale_route_catalog.py", "prepare_catalog_route_body")
    assert has_function("scripts/locale_route_home.py", "apply_home_route")
    assert has_function("scripts/locale_route_special.py", "prepare_special_route_body")
    assert has_function("scripts/locale_editorial_rules.py", "apply_route_editorial_rules")


def assert_no_internal_renderer_imports() -> None:
    """Keep the public facade from becoming a hidden dependency bus."""
    forbidden = []
    for path in ROOT.rglob("*.py"):
        if ".git" in path.parts or ("data" in path.parts and "archive" in path.parts):
            continue
        if path.name.startswith("test_") or path.name in {"site_renderer.py", "site_page_pipeline.py"}:
            continue
        modules = imported_modules(path.relative_to(ROOT).as_posix())
        if "site_renderer" in modules:
            forbidden.append(path.relative_to(ROOT).as_posix())
    assert not forbidden, "production modules must import owner modules, not site_renderer facade: " + ", ".join(forbidden)


def assert_build_context_owner() -> None:
    """The mutable site_context name is a facade, not a production dependency."""
    forbidden = []
    for path in ROOT.rglob("*.py"):
        if ".git" in path.parts or path.name.startswith("test_"):
            continue
        if path.name in {"site_context.py", "site_renderer.py", "site_page_pipeline.py"}:
            continue
        modules = imported_modules(path.relative_to(ROOT).as_posix())
        if "site_context" in modules:
            forbidden.append(path.relative_to(ROOT).as_posix())
    assert not forbidden, "production code must import canonical build_context, not site_context facade: " + ", ".join(forbidden)


def assert_no_legacy_owner_imports() -> None:
    """Compatibility facades must not become new production dependencies."""
    facades = {
        "source_catalog_capacity_oz.py",
        "sku_unique_openings.py",
        "sku_unique_openings_phase2.py",
        "sku_factual_sections.py",
    }
    forbidden = []
    needles = (
        "from scripts.source_catalog_capacity_oz import",
        "from source_catalog_capacity_oz import",
        "from sku_unique_openings import",
        "from sku_unique_openings_phase2 import",
        "from sku_factual_sections import",
        "from lo_catalog import",
        "from gallery_catalog import",
    )
    for path in ROOT.rglob("*.py"):
        if ".git" in path.parts or path.name.startswith("test_") or path.name in facades or path.name in {"catalog_legacy_compat.py", "catalog_legacy_adapter.py"}:
            continue
        modules = imported_modules(path.relative_to(ROOT).as_posix())
        if modules.intersection({
            "scripts.source_catalog_capacity_oz",
            "source_catalog_capacity_oz",
            "sku_unique_openings",
            "sku_unique_openings_phase2",
            "sku_factual_sections",
            "lo_catalog",
            "gallery_catalog",
        }):
            forbidden.append(path.relative_to(ROOT).as_posix())
    assert not forbidden, "production modules must import canonical owners, not compatibility facades: " + ", ".join(forbidden)
    adapter = source("catalog_legacy_compat.py")
    assert "from lo_catalog import" in adapter
    assert "from gallery_catalog import" in adapter
    for path in ROOT.rglob("*.py"):
        if ".git" in path.parts or path.name.startswith("test_") or path.name in {"catalog_legacy_compat.py", "catalog_legacy_adapter.py", "catalog_repository.py"}:
            continue
        text = path.read_text(encoding="utf-8")
        assert "from catalog_legacy_compat import" not in text, (
            "production modules must use catalog_repository for legacy catalog access: "
            + path.relative_to(ROOT).as_posix()
        )

    repository = source("catalog_repository.py")
    assert "load_d1_catalog(BUILD_STATE)" in repository
    legacy_adapter = source("catalog_legacy_adapter.py")
    assert "data/products.json" in legacy_adapter
    assert "load_legacy_catalog" in legacy_adapter
    assert "catalog_legacy_adapter" in repository
    assert "if _D1_CATALOG is not None:" in repository
    assert repository.index("if _D1_CATALOG is not None:") < repository.index("from catalog_legacy_adapter import (")
    assert "migration fallback" in repository or "legacy-migration" in repository
    view_model = source("catalog_view_model.py")
    assert "from catalog_repository import" in view_model
    assert "data/products.json" not in view_model


def assert_no_runtime_js_compat_imports() -> None:
    """Keep Cloudflare runtime code on canonical Blog/scheduler owners."""
    facades = {
        "blog-cms.js",
        "publish-scheduler.js",
        "legacy-catalog-compat.js",
    }
    forbidden = []
    for path in (ROOT / "functions").rglob("*.js"):
        if path.name in facades or path.name == "catalog-registry.js":
            continue
        text = path.read_text(encoding="utf-8")
        if ('blog-cms.js"' in text or "blog-cms.js'" in text or
            'publish-scheduler.js"' in text or "publish-scheduler.js'" in text or
            'legacy-catalog-compat.js"' in text or "legacy-catalog-compat.js'" in text):
            forbidden.append(path.relative_to(ROOT).as_posix())
    assert not forbidden, "runtime JS must import canonical owners, not compatibility facades: " + ", ".join(forbidden)


def assert_legacy_catalogs_are_isolated() -> None:
    """Keep first-install defaults out of the admin API implementation."""
    pages_api = source("functions/api/admin/pages.js")
    legacy_pages = source("functions/_shared/legacy-page-catalog.js")
    assert "const DEFAULT_PAGES =" not in pages_api
    assert "export const DEFAULT_PAGES =" in legacy_pages
    assert "legacy-page-catalog.js" in pages_api
    assert "legacy-catalog-compat.js" in source("functions/_shared/catalog-registry.js")
    registry = source("functions/_shared/catalog-registry.js")
    assert "refusing legacy catalog fallback" in registry
    assert "projection === null ? legacyCatalogRoutes()" not in registry
    assert "const models = legacyCatalogModels()" not in registry


def assert_editorial_rules_use_canonical_names() -> None:
    """Historical filenames may remain as wrappers, never as runtime owners."""
    runtime = (
        source("site_route_enrichment.py")
        + source("scripts/locale_route_document.py")
        + source("scripts/locale_editorial_rules.py")
    )
    for legacy_name in (
        "scripts.reviewed_editorial_images",
        "scripts.reviewed_lowres_editorial_round2",
        "scripts.repair_mismatched_sports_category",
        "scripts.repair_remaining_category_cards",
        "scripts.apply_gpt_reviewed_shaker_hd",
        "scripts.curated_buyer_seo_round2",
        "scripts.reviewed_media_slot_guard",
    ):
        assert legacy_name not in runtime, f"runtime still imports historical enrichment name: {legacy_name}"
    assert "scripts.enrichment_editorial_images" in runtime
    assert "scripts.enrichment_buyer_seo" in runtime
    for legacy_name in (
        "turkish_bottle_cap_source",
        "spanish_reviewed_copy",
        "blog_editorial_inline",
        "blog_meta_description_overrides",
    ):
        assert legacy_name not in runtime, f"runtime still imports historical locale rule: {legacy_name}"
    assert "locale_rules_turkish" in runtime
    assert "locale_rules_spanish" in runtime
    assert "blog_locale_inline" in runtime
    assert "blog_locale_meta" in runtime


def assert_documentation_contract() -> None:
    """Keep the handoff docs describing the same boundaries as the code."""
    current = source("docs/CURRENT_STATE.md")
    test_suites = source("docs/TEST_SUITES.md")
    bible_index = source("项目圣经/目录.md")
    assert "TEST_SUITES.md" in current
    assert "catalog_repository.py" in current
    assert "唯一发布基线" in current
    assert "TEST_SUITES.md" in bible_index
    assert "XUYI_RESPONSIVE_REMOTE=1" in source("项目圣经/系统架构与数据真源.md")
    assert "python scripts/build_release.py" in test_suites
    assert "data/reviewed-blog-batch.json" not in test_suites
    handoff = source("docs/HANDOFF.md")
    assert "不能把本地构建或旧日志称作线上完成" in handoff
    assert "本次线上运行已从 D1 读取最新数据" not in handoff


def main() -> None:
    assert_no_internal_renderer_imports()
    assert_build_context_owner()
    assert_build_context_lifecycle()
    assert_locale_route_owners()
    assert_no_legacy_owner_imports()
    assert_no_runtime_js_compat_imports()
    assert_legacy_catalogs_are_isolated()
    assert_editorial_rules_use_canonical_names()
    assert_documentation_contract()
    build_tree = ast.parse(source("build.py"), filename="build.py")
    wildcard_imports = [
        node
        for node in ast.walk(build_tree)
        if isinstance(node, ast.ImportFrom)
        and any(alias.name == "*" for alias in node.names)
    ]
    assert not wildcard_imports, "build.py must use explicit imports"

    renderer = source("site_renderer.py")
    assert "build_context" in imported_modules("site_renderer.py"), (
        "site_renderer.py must consume canonical build_context"
    )
    assert "XUYI_BUILD_SNAPSHOT" not in renderer, (
        "snapshot loading belongs to site_context.py, not the HTML renderer"
    )
    page_pipeline = source("site_route_pipeline.py")
    assert "def build_url" in page_pipeline
    assert "from site_route_finalize import finalize_route" in page_pipeline
    assert "def finalize_route" in source("site_route_finalize.py")
    enrichment = source("site_route_enrichment.py")
    assert "def apply_route_enrichments" in enrichment
    assert "ordered_rules" in enrichment
    assert "site_route_enrichment" in source("site_route_finalize.py")
    assert "from site_page_pipeline import URLS, build_url, dedupe_catalog_cards" in renderer
    assert "import site_route_pipeline as _route" in source("site_page_pipeline.py")
    assert "def build_url" not in renderer, "site_renderer.py must remain a public facade, not the route pipeline"

    editorial = source("blog_editorial.py")
    assert "from blog_view_model import BLOG_POSTS as GUIDES" in editorial
    assert "data/blog-guides.json" not in editorial
    assert "blog_editorial_inline" not in editorial
    assert "data/" not in editorial
    editorial_sources = source("blog_editorial_sources.py")
    editorial_relations = source("blog_editorial_relations.py")
    editorial_render = source("blog_editorial_render.py")
    assert "def render_primary_evidence" in editorial_sources
    assert "def resolve_related_cards" in editorial_relations
    assert "def render_article" in editorial_render
    assert "from blog_editorial_sources import" in editorial_render
    assert "from blog_editorial_relations import" in editorial_render
    for runtime_file in ("site_build_pipeline.py", "site_page_builders.py", "site_blog_view.py", "site_route_body.py"):
        runtime_source = source(runtime_file)
        assert "from blog_editorial import" not in runtime_source, runtime_file + " must use canonical Blog owners"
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
    assert len(blog_cms) < 2000, "blog-cms.js must remain a compatibility facade"
    assert "export function blogHtml" in source("functions/_shared/blog-cms-render.js")
    assert "export function sortLocalizedBlogIndexByD1Order" not in source("functions/_shared/blog-cms-render.js")
    assert "export function composePage" not in source("functions/_shared/blog-cms-index.js")
    assert "export async function ensureBlogSchema" in source("functions/_shared/blog-cms-records.js")
    assert "export function sortLocalizedBlogIndexByD1Order" in source("functions/_shared/blog-cms-index.js")
    assert "export function composePage" in source("functions/_shared/blog-cms-page.js")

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
    locale_source = source("scripts/locale_route_source.py")
    locale_body = source("scripts/locale_route_body.py")
    locale_editorial_rules = source("scripts/locale_editorial_rules.py")
    locale_context = source("scripts/locale_build_context.py")
    assert "from locale_build_context import load_reviewed_snapshot" in locale_renderer
    assert "from locale_release_pipeline import (" in locale_renderer
    assert "def render_locales(data)" in locale_pipeline
    assert "from locale_route_renderer import render_localized_routes" in locale_pipeline
    assert "from locale_translation_sources import (" in locale_pipeline
    assert "def collect_d1_page_translations" in source("scripts/locale_translation_sources.py")
    assert "def add_generated_product_translations" in source("scripts/locale_translation_sources.py")
    assert "def render_localized_routes" in locale_routes
    assert "from locale_route_body import prepare_localized_route" in locale_routes
    assert "def prepare_localized_route" in locale_body
    assert has_function("scripts/locale_editorial_rules.py", "apply_route_editorial_rules")
    assert "locale_editorial_rules" in imported_modules("scripts/locale_route_source.py")
    assert len(locale_routes.splitlines()) < 140, "locale_route_renderer must remain an orchestration boundary"
    assert "from locale_build_context import (" in locale_pipeline
    assert "SNAPSHOT=ROOT" not in locale_renderer
    assert "def load_reviewed_snapshot" in locale_context
    assert "def live_locales" in locale_context
    assert "class LocaleRenderContext" in locale_context
    assert "LocaleRenderContext.from_snapshot(data)" in locale_pipeline
    assert "context: LocaleRenderContext" in source("scripts/locale_route_document.py")
    assert "from locale_content_stages import (" in locale_pipeline
    assert "from locale_metadata_stages import (" in locale_pipeline
    assert "from locale_media_stages import ensure_blog_image_geometry" in locale_pipeline
    for moved in ("def localize_structured_data", "def translate_chrome", "def ensure_blog_image_geometry"):
        assert moved not in locale_pipeline

    english_build = source("site_build_pipeline.py")
    english_entrypoint = source("build.py")
    english_sitemap = source("scripts/english_sitemap.py")
    assert "from scripts.english_sitemap import write_english_sitemap" in english_build
    assert "write_english_sitemap(" in english_build
    assert "<urlset" not in english_build
    assert "def write_english_sitemap" in english_sitemap
    assert "def write_english_sitemap" not in english_build
    assert "from site_build_pipeline import generate" in english_entrypoint
    assert "def generate" not in english_entrypoint
    catalog_renderer = source("site_renderer.py")
    catalog_model = source("catalog_repository.py")
    catalog_legacy_adapter = source("catalog_legacy_adapter.py")
    catalog_projection = source("catalog_d1_projection.py")
    assert "from catalog_repository import CAT, NEW_PRODUCT_COUNT, SERIES" in catalog_renderer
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
    assert "D1" in catalog_model and "legacy-migration" in catalog_model
    assert "d1-migration-bridge" in catalog_model
    assert "if BUILD_STATE:" in catalog_model
    assert "D1 catalog projection is incomplete" in catalog_model
    assert "_has_lo_identity" in catalog_model and "_has_gallery_identity" in catalog_model
    assert "if model not in SERIES" in catalog_model
    assert "load_d1_catalog(BUILD_STATE)" in catalog_model
    assert "from catalog_d1_projection import load_d1_catalog" in catalog_model
    assert "XUYI_REQUIRE_D1_CATALOG" in catalog_model
    release_builder = source("scripts/build_release.py")
    assert 'os.environ["XUYI_REQUIRE_D1_CATALOG"] = "1"' in release_builder
    assert "data/products.json" in catalog_legacy_adapter, "legacy catalog must remain visible only in the named migration adapter"
    assert "CATALOG_SOURCE" in catalog_model
    assert "xuyi_product_catalog" in source("functions/api/build-snapshot.js")
    assert "xuyi_catalog_categories" in source("functions/api/build-snapshot.js")
    assert "ORDER BY sort_order,model" in source("functions/api/build-snapshot.js")
    assert "LIMIT 12000" not in source("functions/api/build-snapshot.js")
    assert "catalogProducts" in catalog_projection or "D1-owned product catalog" in catalog_projection
    migration = source("functions/api/admin/catalog-migration.js")
    assert "INSERT OR IGNORE INTO xuyi_product_catalog" in migration
    assert "no overwrite attempted" in migration
    assert "UPDATE xuyi_product_catalog" not in migration
    assert "/assets/lo" in migration, "catalog migration must accept the reviewed LO asset namespace"
    assert "api/admin/catalog-migration" in source("scripts/export_d1_catalog_migration.py") or "catalog migration payload" in source("scripts/export_d1_catalog_migration.py")
    locale_finalize = source("scripts/locale_release_finalize.py")
    assert "def finalize_locale_release" in locale_finalize
    assert "finalize_locale_release(DIST, ORIGIN, ready, live, translated, created)" in locale_pipeline
    assert "XUYI_REVIEWED_LOCALIZED_PAGES" not in locale_renderer
    legacy_map = source("docs/LEGACY_SOURCE_MAP.md")
    assert "Cloudflare D1/CMS" in legacy_map
    assert "禁止创建新的日期批次文件" in legacy_map
    current_state = source("docs/CURRENT_STATE.md")
    assert "catalog_repository.py" in current_state
    assert "唯一发布基线" in current_state
    assert "data/reviewed-blog-batch.json" not in current_state

    release_builder = source("scripts/build_release.py")
    release_context = source("scripts/release_context.py")
    release_stages = source("scripts/release_stages.py")
    assert "from release_context import ReleaseContext" in release_builder
    assert "from release_stages import" in release_builder
    assert "release.validate_identity()" in release_builder
    assert "def build_environment" in release_context
    assert "class ReleaseContext" in release_context
    assert "Refusing release without an authenticated D1 snapshot" in release_context
    assert "def prepare_static_tree" in release_stages
    assert "def write_redirects_and_assets" in release_stages
    assert "def write_homepage_headers" in release_stages
    assert "shutil.copytree(" in release_stages

    # Release builds must fail closed instead of silently switching to local
    # JSON/source fallbacks when the D1 snapshot fetch was skipped.
    release_builder_text = source("scripts/build_release.py")
    assert '"cloudflare-d1:xuyi_blog_posts"' in release_builder_text
    assert "explicit-catalog-migration-bridge" in release_builder_text
    assert "source-fallback:" not in release_builder_text

    # CMS list endpoints must return the complete D1-owned set. Fixed caps on
    # these editor/catalog reads silently recreate the old 100/101/254 bugs.
    for path, forbidden in {
        "functions/api/admin/page-content.js": ("LIMIT 200",),
        "functions/api/admin/page-translations.js": ("LIMIT 12000",),
        "functions/api/admin/product-content.js": ("LIMIT 1000",),
        "functions/api/admin/product-seo.js": ("LIMIT 2000",),
        "functions/_shared/blog-translation-service.js": ("LIMIT 5000",),
        "functions/_shared/page-translation-common.js": ("LIMIT 500",),
        "functions/_shared/catalog-registry.js": ("LIMIT 500",),
    }.items():
        current = source(path)
        for needle in forbidden:
            assert needle not in current, f"{path} must not truncate D1 editor data: {needle}"
    product_api = source("functions/api/admin/product-content.js")
    assert "loadProductAdminConfig" in product_api
    assert "categories:productConfig.config.categories" in product_api

    catalog_registry = source("functions/_shared/catalog-registry.js")
    assert "export async function loadCatalogModels" in catalog_registry
    assert "export async function loadCatalogRoutes" in catalog_registry
    assert 'from "./legacy-catalog-compat.js"' in catalog_registry

    scheduler_facade = source("functions/_shared/publish-scheduler.js")
    assert "CREATE TABLE" not in scheduler_facade
    assert "publish-scheduler-schema.js" in scheduler_facade
    assert "publish-scheduler-tasks.js" in scheduler_facade
    assert "publish-scheduler-blog.js" in scheduler_facade
    assert "export async function ensurePublishScheduler" in source("functions/_shared/publish-scheduler-schema.js")
    assert "export async function publishDueBlogPosts" in source("functions/_shared/publish-scheduler-blog.js")

    print("XUYI_ARCHITECTURE_BOUNDARIES_PASSED")


if __name__ == "__main__":
    main()




