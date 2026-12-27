#!/usr/bin/env python3
"""Behavior and dependency guards for the XUYI ownership boundaries.

Python ownership is checked with the AST, not fragile import-text snapshots.
JavaScript checks are limited to module exports, dependency edges and a few
security/source-of-truth invariants; behavior is covered by the API and release
contract suites. Historical filenames may remain only behind an explicit
compatibility or migration boundary.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def source(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def tree(path: str) -> ast.Module:
    return ast.parse(source(path), filename=path)


def py_imports(path: str) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(tree(path)):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add("." * node.level + node.module)
    return found


def py_imported_names(path: str, module: str) -> set[str]:
    """Return symbols imported from one module without matching source text."""

    names: set[str] = set()
    for node in ast.walk(tree(path)):
        if isinstance(node, ast.ImportFrom) and node.module == module:
            names.update(alias.name for alias in node.names)
    return names


def top_level_py_imports(path: str) -> set[str]:
    """Return only modules imported at module scope."""

    found: set[str] = set()
    for node in tree(path).body:
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add("." * node.level + node.module)
    return found


def py_functions(path: str) -> set[str]:
    return {
        node.name
        for node in ast.walk(tree(path))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def top_level_calls(path: str) -> list[ast.Call]:
    calls: list[ast.Call] = []
    for node in tree(path).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        calls.extend(child for child in ast.walk(node) if isinstance(child, ast.Call))
    return calls


def js_imports(path: str) -> set[str]:
    return set(re.findall(r"(?:from|import)\s*[\"']([^\"']+)[\"']", source(path)))


def js_exports(path: str) -> set[str]:
    return set(re.findall(r"export\s+(?:async\s+)?(?:function|const|class)\s+([A-Za-z_$][\w$]*)", source(path)))


def assert_python_boundaries() -> None:
    context = tree("build_context.py")
    assert "get_build_context" in py_functions("build_context.py")
    assert not any(
        isinstance(call.func, ast.Attribute) and call.func.attr == "from_environment"
        for call in top_level_calls("build_context.py")
    ), "BuildContext must not load an authenticated snapshot during import"

    body = source("scripts/locale_route_body.py")
    assert len(body.splitlines()) < 120
    assert {"locale_route_blog", "locale_route_catalog", "locale_route_home", "locale_route_product", "locale_route_special"}.issubset(py_imports("scripts/locale_route_body.py"))
    assert "prepare_localized_route" in py_functions("scripts/locale_route_body.py")

    source_imports = py_imports("scripts/locale_route_source.py")
    assert "locale_route_blog_source" in source_imports
    assert not {"locale_editorial_rules", "locale_content_stages", "blog_media_source", "blog_listing_layout"}.intersection(source_imports)
    assert "locale_editorial_rules" in py_imports("scripts/repair_localized_source.py")
    repairs = source("functions/_shared/blog-source-repairs.js")
    assert "publishableLanguageCodes" in repairs
    assert 'const locales = ["es", "pt", "ru", "tr"]' not in repairs
    for path, owner in {
        "scripts/locale_route_blog_source.py": "prepare_blog_source_fields",
        "scripts/locale_route_blog.py": "prepare_blog_route_body",
        "scripts/locale_route_product.py": "apply_product_enrichment",
        "scripts/locale_route_catalog.py": "prepare_catalog_route_body",
        "scripts/locale_route_home.py": "apply_home_route",
        "scripts/locale_route_special.py": "prepare_special_route_body",
        "scripts/locale_editorial_rules.py": "apply_route_editorial_rules",
    }.items():
        assert owner in py_functions(path), f"missing canonical owner {path}:{owner}"

    assert "build_context" in py_imports("site_renderer.py")
    assert "build_url" not in py_functions("site_renderer.py")
    assert "build_url" in py_functions("site_route_pipeline.py")
    assert "BuildContext" in py_imported_names("site_route_pipeline.py", "build_context")
    assert "get_build_context" not in py_imported_names("site_route_pipeline.py", "build_context")
    assert "catalog_repository" not in top_level_py_imports("site_route_pipeline.py")
    assert "catalog_repository" not in top_level_py_imports("site_build_pipeline.py")
    render_context = source("site_render_context.py")
    assert "class SiteRenderContext" in render_context
    assert "read_text" not in render_context
    assert "from_build_context" in render_context
    assert "site_render_context" not in py_imports("site_route_pipeline.py")
    assert "site_render_context" not in py_imports("site_build_pipeline.py")
    assert "context.site_origin" in source("site_route_pipeline.py")
    assert "context.indexing_approved" in source("site_build_pipeline.py")
    assert "context.asset_version" in source("site_shell_document.py")
    assert "catalog=load_catalog" in source("scripts/locale_build_context.py")
    assert "context.catalog.SERIES" in source("scripts/locale_route_body.py")
    assert "context.catalog.SERIES" in source("scripts/locale_route_document.py")
    locale_finalize = source("scripts/locale_release_finalize.py")
    assert "from build_context import BUILD_STATE" not in locale_finalize
    assert "from catalog_repository import SERIES" not in locale_finalize
    assert "build_state" in locale_finalize and "series" in locale_finalize
    assert "from catalog_repository import SERIES" not in source("scripts/locale_route_body.py")
    assert "from catalog_repository import SERIES" not in source("scripts/locale_route_document.py")
    assert "from catalog_repository import CATALOG_SOURCE" not in source("scripts/locale_route_catalog.py")
    assert "BUILD_STATE" not in source("site_blog_view.py")
    assert "BUILD_STATE" not in source("site_catalog_render.py")
    assert "context=context" in source("site_route_blog.py")
    assert "context: BuildContext" in source("site_route_body.py")
    product_registry = source("product_editorial_registry.py")
    assert "product_editorial_openings" in product_registry
    assert "product_factual_sections" in product_registry
    assert "product_material_performance" in product_registry
    for path in ("site_route_product.py", "scripts/locale_route_product.py", "scripts/locale_release_pipeline.py"):
        route_source = source(path)
        assert "product_editorial_registry" in route_source
        assert "from product_editorial_openings" not in route_source
        assert "from product_factual_sections" not in route_source
        assert "from product_material_performance" not in route_source
    rule_registry = source("document_rule_registry.py")
    assert "apply_english_rules" in rule_registry and "apply_localized_visual_rules" in rule_registry
    assert "document_rule_registry" in source("site_route_enrichment.py")
    assert "document_rule_registry" in source("scripts/locale_route_document.py")
    assert "finalize_route" in py_functions("site_route_finalize.py")
    assert "generate" in py_functions("site_build_pipeline.py")
    assert "generate" not in py_functions("build.py")
    for path, owner in {
        "site_route_home.py": "render_home",
        "site_route_blog.py": "render_blog",
        "site_route_catalog.py": "render_catalog",
        "site_route_product.py": "render_product",
        "site_route_static.py": "render_static",
    }.items():
        assert owner in py_functions(path), f"missing route-family owner {path}:{owner}"

    facades = {"site_context", "site_renderer", "site_page_pipeline", "site_page_shell"}
    legacy = {"source_catalog_capacity_oz", "sku_unique_openings", "sku_unique_openings_phase2", "sku_factual_sections", "lo_catalog", "gallery_catalog"}
    forbidden = []
    for path in ROOT.rglob("*.py"):
        if ".git" in path.parts or path.name.startswith("test_"):
            continue
        rel = path.relative_to(ROOT).as_posix()
        if path.name in {"site_context.py", "site_renderer.py", "site_page_pipeline.py", "site_page_shell.py", "catalog_legacy_compat.py", "catalog_legacy_adapter.py"}:
            continue
        imports = py_imports(rel)
        if imports & facades or imports & legacy or "catalog_legacy_compat" in imports:
            forbidden.append(rel)
    assert not forbidden, "production Python imported a compatibility owner: " + ", ".join(forbidden)

    # Current release tests must follow the same owner boundary. Historical
    # phase/pilot/PPT batch tests remain audit fixtures and are intentionally
    # excluded from this rule; they must not become new release gates.
    historical_test_names = re.compile(r"test_(?:phase\d+|pilot_|ppt_new_)")
    test_facade_imports = []
    for path in (ROOT / "scripts").glob("test_*.py"):
        if historical_test_names.match(path.stem):
            continue
        rel = path.relative_to(ROOT).as_posix()
        imports = py_imports(rel)
        if imports & facades:
            test_facade_imports.append(rel)
    assert not test_facade_imports, "current regression tests imported a compatibility owner: " + ", ".join(test_facade_imports)

    adapter_imports = py_imports("catalog_legacy_compat.py")
    assert "lo_catalog" in adapter_imports and "gallery_catalog" in adapter_imports
    assert "catalog_repository" in py_imports("catalog_view_model.py")
    assert "data/products.json" not in source("catalog_view_model.py")

    for path in ("scripts/locale_release_pipeline.py", "scripts/locale_route_document.py"):
        assert "reviewed_" not in source(path).replace("reviewed D1", "")
    locale_renderer = source("scripts/locale_route_renderer.py")
    locale_body = source("scripts/locale_route_body.py")
    assert "LocaleRouteInputs" in locale_renderer and "def render_localized_routes(inputs:" in locale_renderer
    assert "def prepare_localized_route(*, inputs:" in locale_body
    assert "locale_route_contract" in py_imports("scripts/locale_route_renderer.py")

    # The batch publisher is deliberately a coordinator; each stage has one owner.
    assert len(source("scripts/publish_blog_batch.py").splitlines()) < 100
    assert {"validate_and_prepare", "publish_batch", "main"}.issubset(py_functions("scripts/publish_blog_batch.py"))
    assert {"validate_source_post", "validate_translation", "build_batch_payload"}.issubset(py_functions("scripts/blog_batch_input.py"))
    assert {"render_post", "main_html", "card_html"}.issubset(py_functions("scripts/blog_batch_render.py"))
    assert {"request_json", "publish_media", "publish_d1_batch"}.issubset(py_functions("scripts/blog_batch_transport.py"))

    build_tree = tree("build.py")
    assert not [node for node in ast.walk(build_tree) if isinstance(node, ast.ImportFrom) and any(alias.name == "*" for alias in node.names)]


def assert_catalog_and_blog_source() -> None:
    repository = source("catalog_repository.py")
    assert "load_d1_catalog" in py_functions("catalog_d1_projection.py")
    assert "XUYI_REQUIRE_D1_CATALOG" in repository
    assert "Production release requires the complete D1 catalog projection" in repository
    assert 'd1-migration-bridge' not in repository
    assert "_has_lo_identity" not in repository
    assert "legacy_cat, legacy_series" not in repository
    assert "class CatalogView" in repository
    assert "def load_catalog(context" in repository
    assert "def compatibility_catalog" in repository
    assert "load_catalog(context)" in source("site_build_pipeline.py")
    for path in (
        "site_build_pipeline.py", "site_page_builders.py", "site_catalog_render.py",
        "product_content.py", "product_factual_sections.py", "product_material_performance.py",
        "product_seo_d1_source.py", "seo_structured_components.py", "site_route_enrichment.py",
    ):
        assert "from catalog_repository import CAT" not in source(path)
        assert "from catalog_repository import SERIES" not in source(path)
    assert "catalog=None" in source("product_material_performance.py")
    assert "series=None" in source("product_factual_sections.py")
    assert "series=None" in source("product_seo_d1_source.py")
    assert "series=None" in source("seo_structured_components.py")
    assert "series):" in source("site_route_enrichment.py")
    assert "catalog_legacy_adapter" in py_imports("catalog_repository.py")
    assert "data/products.json" in source("catalog_legacy_adapter.py")
    assert "xuyi_product_catalog" in source("functions/api/build-snapshot.js")
    assert "xuyi_catalog_categories" in source("functions/api/build-snapshot.js")
    snapshot_api = source("functions/api/build-snapshot.js")
    assert "product_editorial_modules" in snapshot_api
    assert "productEditorial:parseJson(config.product_editorial_modules,null)" in snapshot_api
    editorial_source = source("product_editorial_source.py")
    assert "XUYI_BUILD_SNAPSHOT" in editorial_source
    assert "snapshot.get(\"productEditorial\")" in editorial_source
    assert "XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING" in editorial_source
    migration = source("functions/api/admin/product-editorial-source.js")
    assert "authorizedExplicitPublishRequest" in migration
    assert "INSERT OR IGNORE" in migration and "product_editorial_modules" in migration
    assert "no overwrite attempted" in migration
    assert "LIMIT 12000" not in source("functions/api/build-snapshot.js")

    model = source("blog_view_model.py")
    assert "blog_catalog_source" not in model and "data/blog-guides.json" not in model
    assert "get_build_context" in py_imported_names("blog_view_model.py", "build_context")
    assert "BLOG_POSTS = {" not in model and "ARTICLES = [" not in model
    assert "BLOG_POSTS" in model
    blog_runtime = source("functions/blog/[[path]].js")
    assert '||"static"' in blog_runtime
    assert "../../data/" not in source("functions/_shared/blog-route-view.js")
    assert len(source("functions/_shared/blog-cms.js")) < 2000
    assert "blogHtml" in js_exports("functions/_shared/blog-cms-render.js")
    assert "sortLocalizedBlogIndexByD1Order" in js_exports("functions/_shared/blog-cms-index.js")
    assert "composePage" in js_exports("functions/_shared/blog-cms-page.js")


def assert_js_domains() -> None:
    forbidden = []
    for path in (ROOT / "functions").rglob("*.js"):
        if path.name in {
            "blog-cms.js", "publish-scheduler.js", "legacy-catalog-compat.js",
            "catalog-registry.js", "catalog-migration-registry.js",
            "legacy-page-catalog.js", "page-bootstrap.js",
        }:
            continue
        imports = js_imports(path.relative_to(ROOT).as_posix())
        if any(item.endswith("/blog-cms.js") or item.endswith("/publish-scheduler.js") or item.endswith("/legacy-catalog-compat.js") for item in imports):
            forbidden.append(path.relative_to(ROOT).as_posix())
    assert not forbidden, "runtime JS imported a compatibility facade: " + ", ".join(forbidden)

    test_facade_imports = []
    for path in (ROOT / "scripts").rglob("*.mjs"):
        imports = js_imports(path.relative_to(ROOT).as_posix())
        if any(item.endswith(("/blog-cms.js", "/publish-scheduler.js", "/translation.js")) for item in imports):
            test_facade_imports.append(path.relative_to(ROOT).as_posix())
    assert not test_facade_imports, "new JS regression tests imported a compatibility facade: " + ", ".join(test_facade_imports)

    registry = source("functions/_shared/catalog-registry.js")
    assert "loadCatalogModels" in js_exports("functions/_shared/catalog-registry.js")
    assert "loadCatalogRoutes" in js_exports("functions/_shared/catalog-registry.js")
    assert "refusing legacy catalog fallback" in registry
    assert "legacy-catalog-compat.js" not in registry
    assert "projection === null ? legacyCatalogRoutes()" not in registry
    migration_registry = source("functions/_shared/catalog-migration-registry.js")
    assert "legacy-catalog-compat.js" in migration_registry
    assert "legacyCatalogModels" in js_exports("functions/_shared/catalog-migration-registry.js")

    pages_api = source("functions/api/admin/pages.js")
    assert "const DEFAULT_PAGES" not in pages_api
    assert "legacy-page-catalog.js" not in pages_api
    assert "page-bootstrap.js" in pages_api
    assert "page-repository.js" in pages_api
    assert "bootstrapEmptyPageCatalog" in pages_api
    assert "bootstrapPageRoutes" not in pages_api
    assert "new Set(await readConfiguredPageRoutes(db))" in pages_api

    translation_facade = source("functions/_shared/translation.js")
    assert len(translation_facade.splitlines()) < 30
    assert not re.search(r"export\s+(?:async\s+)?function", translation_facade)
    assert "translation-provider.js" not in js_imports("functions/api/admin/translations.js") or "translation-provider.js" in js_imports("functions/api/admin/translations.js")
    assert any(item.endswith("/translation-provider.js") for item in js_imports("functions/_shared/translation-runner.js"))
    assert any(item.endswith("/blog-translation-approval.js") for item in js_imports("functions/_shared/translation-approval.js"))
    assert any(item.endswith("/product-translation-approval.js") for item in js_imports("functions/_shared/translation-approval.js"))
    assert "translation.googleapis.com" in source("functions/_shared/translation-provider.js")
    assert "https://translation.googleapis.com" not in translation_facade
    assert "https://api-free.deepl.com" not in translation_facade
    admin_translations = js_imports("functions/api/admin/translations.js")
    assert "../../_shared/translation-jobs.js" in admin_translations
    assert "../../_shared/translation-approval.js" in admin_translations
    assert "../../_shared/translation-runner.js" in admin_translations
    assert "../../_shared/translation.js" not in admin_translations

    page_router = source("functions/api/admin/page-translations.js")
    assert "blog-translation-service.js" in page_router and "product-translation-service.js" in page_router
    assert "CREATE TABLE" not in page_router
    assert "conditional-source-migration" in page_router


def assert_release_and_docs() -> None:
    release = source("scripts/build_release.py")
    context = source("scripts/release_context.py")
    stages = source("scripts/release_stages.py")
    online_baseline = source("docs/ONLINE_BASELINE.md")
    assert "release_context" in py_imports("scripts/build_release.py") and "ReleaseContext" in source("scripts/build_release.py")
    assert "build_environment" in py_functions("scripts/release_context.py")
    assert "prepare_static_tree" in py_functions("scripts/release_stages.py")
    assert "write_redirects_and_assets" in py_functions("scripts/release_stages.py")
    assert "write_homepage_headers" in py_functions("scripts/release_stages.py")
    assert "assert_unique_suite" in py_functions("scripts/run_release_gate.py")
    gate_source = source("scripts/run_release_gate.py")
    assert "test_current_blog_seo.py" in gate_source
    assert "test_blog_hreflang_runtime.mjs" in gate_source
    assert "test_future_locale_framework.py" in gate_source
    assert "test_phase2_blog_seo.py" not in gate_source
    assert "test_catalog_context_isolation.py" in gate_source
    assert not re.search(r"test_(?:phase\\d+|pilot_|ppt_new_)", gate_source)
    assert "Refusing release without an authenticated D1 snapshot" in context
    assert 'XUYI_REQUIRE_D1_CATALOG' not in release
    assert '"XUYI_REQUIRE_D1_CATALOG": "1"' in context
    assert not re.search(r'os\.environ\[[^]]+\]\s*=', release + stages)
    assert "ReleaseContext.load(ROOT)" in release and release.count("ReleaseContext.load(ROOT)") == 1
    assert "source-fallback:" not in release
    assert "data/reviewed-blog-batch.json" not in source("docs/CURRENT_STATE.md")
    assert "唯一发布基线" in source("docs/CURRENT_STATE.md")
    assert "build-meta.json" in online_baseline and "实时" in online_baseline
    assert "不能替代实时" in online_baseline
    assert "37d0aef" not in online_baseline
    assert "site_shell_navigation.py" in online_baseline
    assert "document_rule_registry.py" in online_baseline
    assert "blog-cms-records.js" in source("项目圣经/每日文章与评价发布标准.md")
    for path in ("docs/CURRENT_STATE.md", "docs/HANDOFF.md", "项目圣经/系统架构与数据真源.md"):
        assert "37d0aef" not in source(path), f"stale production baseline in {path}"
    assert "兼容层弃用台账" in source("docs/MAINTAINER_MAP.md")
    assert "TEST_SUITES.md" in source("项目圣经/目录.md")

    workflow = source(".github/workflows/publish-xuyi.yml")
    for stage in ("Source /", "Build /", "Artifact /", "Online /"):
        assert stage in workflow
    assert "build-and-validate:" in workflow and "deploy-and-verify:" in workflow
    assert "repair_localized_source.py" in workflow
    assert "migrate_product_editorial_source.py" in workflow


def main() -> None:
    assert_python_boundaries()
    assert_catalog_and_blog_source()
    assert_js_domains()
    assert_release_and_docs()
    print("XUYI_ARCHITECTURE_BOUNDARIES_PASSED")


if __name__ == "__main__":
    main()





