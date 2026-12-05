"""Compatibility facade for the split Blog editorial owners.

New runtime code must import from ``blog_editorial_sources``,
``blog_editorial_relations`` or ``blog_editorial_render`` directly. This file
remains only for older tests, migration scripts and third-party integrations.
"""

from blog_view_model import BLOG_POSTS as GUIDES
from blog_editorial_render import CONTEXT_LINKS, anchor, enrich_article_html, render_article, render_copy
from blog_editorial_relations import cover_path, ensure_related_guides, related_cover_path, resolve_related_cards
from blog_editorial_sources import (
    BLOG_DEPTH,
    BUYER_MATRICES,
    article_modified_date,
    owner_safe_depth,
    render_buyer_matrix,
    render_depth_evidence,
    render_primary_evidence,
    render_product_notes,
    render_reviewed_note,
)

__all__ = [
    "GUIDES", "BLOG_DEPTH", "BUYER_MATRICES", "CONTEXT_LINKS", "anchor",
    "article_modified_date", "cover_path", "enrich_article_html",
    "ensure_related_guides", "owner_safe_depth", "related_cover_path",
    "render_article", "render_buyer_matrix", "render_copy",
    "render_depth_evidence", "render_primary_evidence", "render_product_notes",
    "render_reviewed_note", "resolve_related_cards",
]

