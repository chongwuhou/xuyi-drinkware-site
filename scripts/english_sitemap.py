"""Build the English sitemap from the already-rendered release inventory."""

from pathlib import Path

from product_image_sitemap import xml_image_for_product
from sitemap_modification import review_change_dates, source_lastmod


def write_english_sitemap(dist, origin, urls, series, build_state, body_overrides, escape):
    """Write the canonical English sitemap without reading CMS or dist state."""

    sitemap = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
    ]
    reviewed_date_changes = review_change_dates(series, build_state.get("productReviews", []))
    page_rows = {
        str(row.get("route")): row
        for row in build_state.get("pages", [])
        if isinstance(row, dict) and row.get("route")
    }
    for file_path in sorted(path for path in urls if path.endswith("index.html")):
        route = "/" + file_path[: -len("index.html")]
        lastmod = source_lastmod(route, "en", page_rows.get(route), review_dates=reviewed_date_changes)
        body_owner = body_overrides.get(route) if route in body_overrides else None
        image_xml = xml_image_for_product(route, series, body_owner, origin)
        sitemap.append(
            " <url><loc>"
            + escape(origin + route)
            + "</loc>"
            + ("<lastmod>" + escape(lastmod) + "</lastmod>" if lastmod else "")
            + image_xml
            + "</url>"
        )
    sitemap.append("</urlset>")
    path = Path(dist) / "sitemap.xml"
    path.write_text("\n".join(sitemap) + "\n", encoding="utf-8")
