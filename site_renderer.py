"""Stable public compatibility facade for the English page renderer.

The route pipeline lives in site_page_pipeline.py. This module keeps the
long-standing imports used by build.py and locale tooling stable while making
the page transformation pipeline independently testable. New production code
must import the owner modules directly; this file is not a dependency bus.
"""
import json,html,re,collections,hashlib
from home_banner_config import tag as banner_tag,for_locale as banner_slides
from locale_registry import approved_locales
from build_context import (
    BODY_OVERRIDES,
    BRAND_CONFIG,
    BUILD_LANGUAGES,
    BUILD_OUTPUT_DIR,
    BUILD_STATE,
    PAGE_OVERRIDES,
    PRODUCT_OVERRIDES,
    ROOT,
)
from catalog_repository import CAT, NEW_PRODUCT_COUNT, SERIES
from blog_view_model import ARTICLES, BLOG_POSTS
from site_blog_view import render_d1_blog_index, sort_d1_blog_index
from site_template_render import e, photo, read_template, render_template, write
from site_shell_navigation import (
    ICONS,
    MINI_MENUS,
    PRODUCT_COLUMNS,
    category_links,
    header,
)
from site_shell_contact import footer, whatsapp_display_number
from site_shell_document import intro, page
from site_render_context import ASSET_VERSION, INDEXING_APPROVED, SITE_CONFIG, SITE_ORIGIN
from site_catalog_render import FAQS, category_card, faq_html, filters, model_label, pagination, product_card, product_grid, public_display_name
from site_page_pipeline import URLS, build_url, dedupe_catalog_cards

__all__ = [
    "URLS","build_url","dedupe_catalog_cards","CAT","NEW_PRODUCT_COUNT","SERIES",
    "ARTICLES","BLOG_POSTS","BODY_OVERRIDES","BRAND_CONFIG","BUILD_LANGUAGES",
    "BUILD_OUTPUT_DIR","BUILD_STATE","PAGE_OVERRIDES","PRODUCT_OVERRIDES","ROOT",
    "SITE_CONFIG","SITE_ORIGIN","ASSET_VERSION","INDEXING_APPROVED","e","photo",
    "read_template","render_template","write"
]


