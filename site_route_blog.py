"""Blog-list and Blog-article transforms for English routes."""


def render_blog(main: str, route: str, *, context=None) -> str:
    if route == "/blog/":
        from site_blog_view import render_d1_blog_index, sort_d1_blog_index
        from blog_listing_layout import single_blog_index_heading

        main = single_blog_index_heading(main, "en")
        main = sort_d1_blog_index(main, context=context)
        main = render_d1_blog_index(main, context=context)
    if route.startswith("/blog/"):
        from blog_editorial_relations import ensure_related_guides
        from blog_editorial_sources import owner_safe_depth, render_primary_evidence

        main = ensure_related_guides(route, main)
        main += owner_safe_depth(route, main)
        if 'id="primary-sources"' not in main:
            slug = route.strip("/").split("/")[-1]
            sources = render_primary_evidence(slug)
            if sources:
                marker = '<section class="section section--soft blog-related">'
                main = main.replace(marker, sources + marker, 1) if marker in main else main + sources
    return main


