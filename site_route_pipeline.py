"""English route rendering pipeline.

This module owns route content, product/blog source-stage transforms and
metadata assembly. Public compatibility imports remain in site_renderer and
site_page_pipeline; neither facade contains route logic.
"""

import re,collections,hashlib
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
from site_route_body import dedupe_catalog_cards, render_route_body
from site_page_shell import (
    ICONS,
    MINI_MENUS,
    PRODUCT_COLUMNS,
    category_links,
    footer,
    header,
    intro,
    page,
    whatsapp_display_number,
)
from site_render_context import ASSET_VERSION, INDEXING_APPROVED, SITE_CONFIG, SITE_ORIGIN
from site_catalog_render import FAQS, category_card, faq_html, filters, model_label, pagination, product_card, product_grid, public_display_name
from product_slug_fix import ALIASES as LEGACY_PRODUCT_SLUGS
for _old,_new in LEGACY_PRODUCT_SLUGS.items():
 _old_route='/products/'+_old+'/'
 _new_route='/products/'+_new+'/'
 # Legacy D1 SEO/body records remain authoritative until the owner migrates
 # the CMS route. A later explicit new-route edit always wins.
 if _old_route in PAGE_OVERRIDES:PAGE_OVERRIDES.setdefault(_new_route,PAGE_OVERRIDES[_old_route])
 if _old_route in BODY_OVERRIDES:BODY_OVERRIDES.setdefault(_new_route,BODY_OVERRIDES[_old_route])

URLS={}
def build_url(path,title,content):
 # Canonical URL for all generated static routes on the already-live production hostname.
 route="/"+path[:-len("index.html")] if path.endswith("index.html") else "/"+path
 canonical=SITE_ORIGIN+route
 override=PAGE_OVERRIDES.get(route)
 if route.startswith("/products/"):
  model=route.strip("/").split("/")[-1]
  p=PRODUCT_OVERRIDES.get(model,{})
  if isinstance(p,dict):
   override={**(override or {}),"seo_title":p.get("seoTitle") or (override or {}).get("seo_title"),
             "meta_description":p.get("seoDescription") or (override or {}).get("meta_description")}
 if override:
  if override.get("seo_title"):
   content=re.sub(r"<title>.*?</title>","<title>"+e(str(override["seo_title"])[:90])+"</title>",content,count=1,flags=re.S)
  if override.get("meta_description"):
   content=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+e(str(override["meta_description"])[:240])+'">',content,count=1)
 if route=="/about/":
  from about_company_page import replace_head_if_original,baseline_body
  old=PAGE_OVERRIDES.get(route) or {}
  original_body=BODY_OVERRIDES.get(route)
  if not original_body or baseline_body(original_body,'en'):
   content=replace_head_if_original(content,'en',old.get('seo_title',''),old.get('meta_description',''))
 content=render_route_body(content=content,route=route,body_overrides=BODY_OVERRIDES,page_overrides=PAGE_OVERRIDES,series=SERIES)
 from site_route_finalize import finalize_route
 content=finalize_route(content,route,series=SERIES,build_state=BUILD_STATE,build_languages=BUILD_LANGUAGES,site_origin=SITE_ORIGIN)
 URLS[path]=title
 write(path,content)
