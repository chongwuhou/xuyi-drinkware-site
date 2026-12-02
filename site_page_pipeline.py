"""Compatibility facade for the route renderer.

New code imports ``site_route_pipeline`` directly. The old module name stays
stable for existing tests and small internal tools, but it owns no rendering
logic.
"""

import site_route_pipeline as _route
from site_template_render import write

URLS = _route.URLS
dedupe_catalog_cards = _route.dedupe_catalog_cards
BODY_OVERRIDES = _route.BODY_OVERRIDES
BLOG_POSTS = _route.BLOG_POSTS


def build_url(path, title, content):
    """Compatibility wrapper that preserves the historic test sink hook."""
    _route.write = write
    return _route.build_url(path, title, content)

__all__ = ["URLS", "build_url", "dedupe_catalog_cards", "BODY_OVERRIDES", "BLOG_POSTS"]
