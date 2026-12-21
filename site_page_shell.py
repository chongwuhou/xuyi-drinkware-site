"""Compatibility facade for the shared site shell.

Canonical owners are ``site_shell_navigation``, ``site_shell_contact`` and
``site_shell_document``. Keep this import path for old tests and maintenance
tools only; production modules should import the owner they use.
"""

from build_context import BRAND_CONFIG, BUILD_STATE
from site_shell_contact import category_links, footer, whatsapp_display_number
from site_shell_document import ICONS, intro, page
from site_shell_navigation import MINI_MENUS, PRODUCT_COLUMNS
from site_shell_navigation import header as _canonical_header


def header(context=None):
    """Compatibility wrapper for callers that still patch facade globals in tests."""

    if context is not None:
        return _canonical_header(context)
    import site_shell_navigation as navigation
    previous_state, previous_brand = navigation.BUILD_STATE, navigation.BRAND_CONFIG
    navigation.BUILD_STATE, navigation.BRAND_CONFIG = BUILD_STATE, BRAND_CONFIG
    try:
        return _canonical_header()
    finally:
        navigation.BUILD_STATE, navigation.BRAND_CONFIG = previous_state, previous_brand

__all__ = [
    "BUILD_STATE", "BRAND_CONFIG", "ICONS", "MINI_MENUS", "PRODUCT_COLUMNS",
    "category_links", "footer", "header", "intro", "page", "whatsapp_display_number",
]

