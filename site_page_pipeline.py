"""Compatibility facade for the route renderer.

New code imports ``site_route_pipeline`` directly. The old module name stays
stable for existing tests and small internal tools, but it owns no rendering
logic.
"""

import site_route_pipeline as _route
from site_template_render import write
from build_context import BODY_OVERRIDES, get_build_context
from blog_view_model import BLOG_POSTS

URLS = _route.URLS
dedupe_catalog_cards = _route.dedupe_catalog_cards
def build_url(path, title, content):
    """Compatibility wrapper that preserves the historic test sink hook."""
    _route.write = write
    return _route.build_url(path, title, content, context=get_build_context())

__all__ = ["URLS", "build_url", "dedupe_catalog_cards", "BODY_OVERRIDES", "BLOG_POSTS"]


