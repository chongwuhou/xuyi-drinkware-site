"""English route rendering pipeline.

This module owns route content, product/blog source-stage transforms and
metadata assembly. Public compatibility imports remain in site_renderer and
site_page_pipeline; neither facade contains route logic.
"""

import re,collections,hashlib
from build_context import ROOT, BuildContext
from site_template_render import e, photo, read_template, render_template, write
from site_route_body import dedupe_catalog_cards, render_route_body
from product_slug_fix import ALIASES as LEGACY_PRODUCT_SLUGS

URLS={}
def build_url(path,title,content,*,context: BuildContext,catalog=None):
 if context is None:
  raise TypeError("site_route_pipeline.build_url requires an explicit BuildContext")
 if catalog is None:
  from catalog_repository import load_catalog
  catalog=load_catalog(context)
 page_overrides=context.page_overrides
 body_overrides=context.body_overrides
 product_overrides=context.product_overrides
 for _old,_new in LEGACY_PRODUCT_SLUGS.items():
  _old_route='/products/'+_old+'/'
  _new_route='/products/'+_new+'/'
  # Legacy D1 SEO/body records remain authoritative until the owner migrates
  # the CMS route. A later explicit new-route edit always wins.
  if _old_route in page_overrides:page_overrides.setdefault(_new_route,page_overrides[_old_route])
  if _old_route in body_overrides:body_overrides.setdefault(_new_route,body_overrides[_old_route])
 # Canonical URL for all generated static routes on the already-live production hostname.
 route="/"+path[:-len("index.html")] if path.endswith("index.html") else "/"+path
 canonical=context.site_origin+route
 override=page_overrides.get(route)
 if route.startswith("/products/"):
  model=route.strip("/").split("/")[-1]
  p=product_overrides.get(model,{})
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
  old=page_overrides.get(route) or {}
  original_body=body_overrides.get(route)
  if not original_body or baseline_body(original_body,'en'):
   content=replace_head_if_original(content,'en',old.get('seo_title',''),old.get('meta_description',''))
 content=render_route_body(content=content,route=route,body_overrides=body_overrides,page_overrides=page_overrides,series=catalog.SERIES,context=context,catalog=catalog)
 from site_route_finalize import finalize_route
 content=finalize_route(content,route,series=catalog.SERIES,build_state=context.state,build_languages=context.languages,site_origin=context.site_origin)
 URLS[path]=title
 write(path,content)



