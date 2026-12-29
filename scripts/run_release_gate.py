#!/usr/bin/env python3
"""Run one named release verification suite.

The workflow owns credentials, snapshot creation and deployment. This module
owns the deterministic test inventory so the primary build, clean rebuild and
post-migration rebuild cannot silently drift or repeat a test by copy/paste.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


def py(path: str) -> tuple[str, ...]:
    return (PYTHON, path)


def node(path: str) -> tuple[str, ...]:
    return ("node", path)


PENDING = {"XUYI_ALLOW_REVIEWED_MIGRATION_PENDING": "1"}


POST_MIGRATION_CORE: tuple[tuple[tuple[str, ...], dict[str, str]], ...] = (
    (py("scripts/test_release.py"), {}),
    (py("scripts/test_catalog_context_isolation.py"), {}),
    (py("scripts/test_shared_templates.py"), {}),
    (py("scripts/test_navigation_d1_source.py"), {}),
    (node("scripts/test_page_bootstrap.mjs"), {}),
    (py("scripts/test_source_of_truth_policy.py"), {}),
    (py("scripts/test_blog_source_migrations.py"), {}),
    (py("scripts/test_d1_blog_field_authority.py"), {}),
    (py("scripts/test_blog_d1_contract.py"), {}),
    (py("scripts/test_blog_d1_route_boundary.py"), {}),
    (py("scripts/test_blog_d1_related_fallback.py"), {}),
    (py("scripts/test_localized_blog_related_routes.py"), {}),
    (py("scripts/test_current_blog_seo_logic.py"), {}),
    (py("scripts/test_current_blog_seo.py"), {}),
    (node("scripts/test_pages_editor_contract.mjs"), {}),
    (py("scripts/test_turkish_bottle_cap_terminology.py"), {}),
    (py("scripts/test_blog_html_contract.py"), {}),
        (node("scripts/test_blog_batch_content_contract.mjs"), {}),
)


SUITES: dict[str, tuple[tuple[tuple[str, ...], dict[str, str]], ...]] = {
    "primary": (
        (py("scripts/test_release.py"), {}),
        (py("scripts/test_catalog_context_isolation.py"), {}),
        (py("scripts/test_sitemap_lastmod_coverage.py"), {}),
        (py("scripts/test_shared_templates.py"), {}),
        (py("scripts/test_navigation_d1_source.py"), {}),
        (node("scripts/test_page_bootstrap.mjs"), {}),
        (py("scripts/test_responsive_images.py"), {}),
        (py("scripts/test_faq_access.py"), {}),
        (py("scripts/test_shaker_wholesale_faq_source.py"), {}),
        (py("scripts/test_home_banners.py"), {}),
        (py("scripts/test_home_brand_logos.py"), {}),
        (node("scripts/test_home_banners_api.mjs"), {}),
        (py("scripts/test_single_product_module.py"), {}),
    (py("scripts/test_catalog_seo_consistency.py"), {}),
        (node("scripts/test_single_product_api.mjs"), {}),
        (py("scripts/test_product_reviews_source.py"), {}),
        (node("scripts/test_product_reviews_api.mjs"), {}),
        (py("scripts/test_daily_product_reviews.py"), {}),
        (py("scripts/test_product_components.py"), {}),
        (py("scripts/test_buyer_content.py"), {}),
        (py("scripts/test_model_catalog_buyer_comparison.py"), {}),
        (py("scripts/test_curated_application_feature_answers.py"), {}),
        (py("scripts/test_source_buyer_decision_content.py"), {}),
        (py("scripts/test_d1_blog_field_authority.py"), PENDING),
        (py("scripts/test_blog_d1_contract.py"), {}),
        (py("scripts/test_blog_d1_route_boundary.py"), {}),
        (py("scripts/test_blog_d1_related_fallback.py"), {}),
        (py("scripts/test_localized_blog_related_routes.py"), {}),
        (py("scripts/test_about_company_source.py"), {}),
        (py("scripts/test_visible_catalog_schemas.py"), {}),
        (py("scripts/test_editorial_evidence.py"), {}),
        (node("scripts/test_blog_primary_reference_origins.mjs"), {}),
        (py("scripts/test_blog_batch_readback.py"), {}),
        (py("scripts/test_blog_html_contract.py"), {}),
        (node("scripts/test_blog_batch_content_contract.mjs"), {}),
        (py("scripts/test_editorial_d1_overrides.py"), {}),
        (py("scripts/test_blog_source_migrations.py"), {}),
        (py("scripts/test_blog_catalog_growth.py"), {}),
        (node("scripts/test_blog_dynamic_evidence.mjs"), {}),
        (node("scripts/test_blog_hreflang_runtime.mjs"), {}),
        (node("scripts/test_blog16_live_d1_render.mjs"), {}),
        (py("scripts/test_blog_listing_single_header.py"), {}),
        (py("scripts/test_blog_pagination_source.py"), {}),
        (py("scripts/test_blog_card_contract.py"), {}),
        (node("scripts/test_blog_pagination_runtime.mjs"), {}),
        (node("scripts/test_blog_route_view.mjs"), {}),
        (py("scripts/test_seo_multilingual_launch.py"), {}),
        (py("scripts/test_future_locale_framework.py"), {}),
        (py("scripts/test_current_blog_seo_logic.py"), {}),
        (py("scripts/test_current_blog_seo.py"), {}),
        (node("scripts/test_pages_editor_contract.mjs"), {}),
        (py("scripts/test_turkish_bottle_cap_terminology.py"), {}),
        (py("scripts/test_priority_seo.py"), {}),
        (py("scripts/test_cms_seo_rebuild_policy.py"), {}),
        (py("scripts/test_source_of_truth_policy.py"), {}),
        (py("scripts/test_verified_trust_technical_seo.py"), {}),
        (py("scripts/test_contextual_share_metadata.py"), {}),
        (py("scripts/test_owner_contextual_links_survive_rebuild.py"), {}),
        (py("scripts/test_source_modules_survive_owner_rebuild.py"), {}),
        (py("scripts/test_verified_capacity_gradient.py"), {}),
        (py("scripts/test_operating_runbook.py"), {}),
        (py("scripts/test_build_context_lifecycle.py"), {}),
    ),
    "rebuild": (
        POST_MIGRATION_CORE[0],
        (py("scripts/test_sitemap_lastmod_coverage.py"), {}),
        *POST_MIGRATION_CORE[1:4],
        (py("scripts/test_d1_blog_field_authority.py"), PENDING),
        *POST_MIGRATION_CORE[5:8],
        (py("scripts/test_current_blog_seo.py"), {}),
        (py("scripts/test_cms_seo_rebuild_policy.py"), {}),
        (py("scripts/test_seo_multilingual_launch.py"), {}),
        (py("scripts/test_blog_listing_single_header.py"), {}),
        (py("scripts/test_blog_pagination_source.py"), {}),
        (py("scripts/test_blog_card_contract.py"), {}),
        (node("scripts/test_blog_pagination_runtime.mjs"), {}),
        (node("scripts/test_blog_hreflang_runtime.mjs"), {}),
        (py("scripts/test_future_locale_framework.py"), {}),
    ),
    "post-migration": POST_MIGRATION_CORE,
}


def assert_unique_suite(suite: str) -> None:
    """Fail before execution if a gate was copied into one suite twice."""

    seen: set[tuple[tuple[str, ...], tuple[tuple[str, str], ...]]] = set()
    duplicates = []
    for command, overrides in SUITES[suite]:
        key = (command, tuple(sorted(overrides.items())))
        if key in seen:
            duplicates.append(" ".join(command))
        seen.add(key)
    if duplicates:
        raise RuntimeError(f"duplicate release gates in {suite}: {duplicates}")


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in SUITES:
        print("usage: run_release_gate.py " + "|".join(SUITES), file=sys.stderr)
        return 2
    suite = sys.argv[1]
    assert_unique_suite(suite)
    for index, (command, overrides) in enumerate(SUITES[suite], 1):
        environment = os.environ.copy()
        environment.update(overrides)
        print(f"XUYI_RELEASE_GATE {suite} {index}/{len(SUITES[suite])}: {' '.join(command)}", flush=True)
        result = subprocess.run(command, cwd=ROOT, env=environment)
        if result.returncode:
            print(f"XUYI_RELEASE_GATE_FAILED {suite} index={index} exit={result.returncode}", file=sys.stderr)
            return result.returncode
    print(f"XUYI_RELEASE_GATE_PASSED {suite} count={len(SUITES[suite])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())







