"""Route body assembly for the English static build.

This module owns route-family body transforms. Head metadata and final document
closure remain in the route pipeline and finalizer.
"""

import collections
import re

from site_template_render import render_template


def dedupe_catalog_cards(body):
    """Keep one card per href before locale/catalog enrichers append reviewed cards."""
    seen=set()
    pattern=re.compile(r'<a\b[^>]*\bdata-product-card\b[^>]*>[\s\S]*?</a>',re.I|re.S)
    def replace(match):
        card=match.group(0)
        opening=card.split(">",1)[0]
        href=re.search(r'\bhref=["\']([^"\']+)["\']',opening,re.I)
        if not href:
            return card
        url=href.group(1)
        if url in seen:
            return ""
        seen.add(url)
        return card
    return pattern.sub(replace,body)
 
 
def render_route_body(*, content, route, body_overrides, page_overrides, series):
 family="home" if route=="/" else "listing" if route=="/products/" or route.startswith("/collections/") else "content" if route.startswith(("/products/","/blog/")) else "static"
 marker='<main id="main-content">'
 if marker in content and "</main>" in content:
  start,tail=content.split(marker,1)
  main,end=tail.split("</main>",1)
  body_override=body_overrides.get(route)
  if isinstance(body_override,str) and len(body_override)>=100 and not re.search(
     r"<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:",
     body_override,re.I):
   main=body_override
  # Normalize the exact legacy English CMS Blog list section at the shared
  # render entry point. Never touch generated HTML or owner-rewritten titles.
  if route=="/blog/":
   from site_blog_view import render_d1_blog_index, sort_d1_blog_index
   from blog_listing_layout import single_blog_index_heading
   main=single_blog_index_heading(main,"en")
   main=sort_d1_blog_index(main)
   main=render_d1_blog_index(main)
   if route.startswith("/blog/"):
    from blog_editorial_relations import ensure_related_guides
    main=ensure_related_guides(route,main)
  if route=="/about/":
   from about_company_page import apply_body
   main=apply_body(main,'en')
  # Retain D1-edited body as the primary page, and append only distinct
  # source-checked supplements for selected company/quality pages.
  from editorial_support import for_route as reviewed_editorial_for_route
  if route!='/about/' or 'id="xuyi-about-company"' not in main:
   main+=reviewed_editorial_for_route(route,main)
  # Blog product links are now authored inside two different paragraphs
  # via blog_editorial.render_article; do not add the legacy auto callout.
  if route=='/why-us/':
   from why_us_source import augment as why_us_buyer_evidence
   main=why_us_buyer_evidence(main,'en',owner_override=bool(body_overrides.get(route)))
  # Owner-approved Blog content remains primary. Add a verified long-form
  # source supplement only while its exact baseline introduction survives.
  if route.startswith('/blog/'):
   from blog_editorial_sources import owner_safe_depth
   main+=owner_safe_depth(route,main)
  # Render reviewed buyer guidance at the CMS/template stage, not by
  # rewriting output HTML. D1-owned modules always take precedence.
  if route.startswith(("/applications/","/features/")):
   from scripts.curated_application_feature_answers import render_buyer_evidence
   main+=render_buyer_evidence(route,"en",main)
  if route=="/":
   # Replace only the low-resolution generic homepage marketing photograph.
   # Catalog-SKU photos and the blog thumbnails are intentionally unchanged.
   from media_quality_guard import upgrade_home_visual
   main=upgrade_home_visual(main,"en")
   from home_bpa_source import add_home_bpa_note
   main=add_home_bpa_note(main,"en")
   from home_intro_source_photo import reviewed_home_intro_photo
   main=reviewed_home_intro_photo(main)
   from home_source_image_geometry import source_image_geometry
   main=source_image_geometry(main,route,"en")
  if route=="/products/" or route.startswith("/collections/"):
   main=dedupe_catalog_cards(main)
   from catalog_repository import CATALOG_SOURCE
   if CATALOG_SOURCE!="d1":
    from catalog_repository import gallery_catalog_cards, lo_catalog_cards
    main=gallery_catalog_cards(main,"en",route)
    main=lo_catalog_cards(main,"en",route)
   from factory_catalog_locales import catalog_cards as factory_catalog_cards, _page_grid_bounds
   if _page_grid_bounds(main) is not None:
    main=factory_catalog_cards(main,"en",route)
  if route.startswith("/products/") and route!="/products/":
   from product_material_performance import inject
   product=next((obj for obj in series.values() if "/products/"+obj["slug"]+"/"==route),None)
   if product is None:raise ValueError("No material source for product route: "+route)
   # Per-model factual sections only replace exact untouched source modules;
   # an English D1/CMS body override is the authoritative editor version.
   if not body_overrides.get(route):
    from product_factual_sections import apply as verified_sku_sections
    main=verified_sku_sections(main,product,"en")
   main=inject(main,product,"en",route)
   from product_source_identity import source_product_identity
   # Never revise an English CMS-managed body after an editor replaces the
   # previously generated product template.
   if not body_overrides.get(route):
    main=source_product_identity(main,product,"en",collections.Counter(x["images"][0] for x in series.values()),allow_unbaselined=bool(product.get("sourceDocument") and product.get("manualNew")))
   from product_editorial_openings import editor_intro
   main=editor_intro(main,product,"en")
   from g_series_material_options import render_g_material_options
   main+=render_g_material_options(route,'en',main)
  # D1's English homepage body predates the five-language logo carousel.
  # Restore the same six-logo section already present in the four reviewed
  # translations, regardless of whether D1 overrides the English template.
   if route=="/" and 'id="customer-brands"' not in main:
    from home_enhancements import customer_logo_section
    logos=customer_logo_section()
    if not logos:
     raise ValueError("XUYI homepage customer-logo section has no complete assets")
    news='<section class="news-section"'
    if news not in main:
     raise ValueError("XUYI homepage missing the news section insertion point")
    main=main.replace(news,logos+news,1)
  # Some published blog bodies also come from D1 and may predate their
  # source-reviewed reference section. Never erase the approved article.
  if route.startswith("/blog/"):
   if 'id="primary-sources"' not in main:
    from blog_editorial_sources import render_primary_evidence
    slug=route.strip("/").split("/")[-1]
    sources_section=render_primary_evidence(slug)
    if sources_section:
     related_start='<section class="section section--soft blog-related">'
     if related_start in main:main=main.replace(related_start,sources_section+related_start,1)
     else:main+=sources_section
   # GEO evidence is rendered only from explicit, source-reviewed article
   # fields. Do not append the legacy heuristic block: it duplicated the
   # article and could cut numeric context in the middle of a sentence.
  # Capacity, oz-class, material options and model-specific comparison content
  # are rendered into product detail bodies before the page is written.
  from scripts.catalog_enrichment import enrich_catalog_body,source_body_enrichment
  main=enrich_catalog_body(main,"en",series)
  if route.startswith('/products/') and route!='/products/':
   product=next((obj for obj in series.values() if obj.get('slug')==route.strip('/').split('/')[-1]),None)
   if product:main=source_body_enrichment(main,'en',product)
  content=start+marker+render_template(family,CONTENT=main)+"</main>"+end

 return content



