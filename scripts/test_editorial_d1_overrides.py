#!/usr/bin/env python3
"""Verify D1-managed original text survives while source-verified notes appear.

No cloud requests, D1 mutations or generated-file writes.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import site_route_pipeline as site
from build_context import get_build_context
from blog_view_model import BLOG_POSTS
from editorial_support import for_route
from blog_editorial import render_primary_evidence

old_write=site.write
context=get_build_context()
saved=dict(context.body_overrides)
captured={}
site.write=lambda path,body:captured.__setitem__(path,body)
routes={
  "/about/":("Four Traceable Model References","rs-model-proof-section"),
  "/manufacturing/":("Part and Material Record","production-buyer-evidence"),
  "/quality-control/":("ISO 2859-1:2026","quality-buyer-evidence"),
  "/blog/plastic-bottle-material-selection/":("US FDA: Determining","id=\"primary-sources\""),
  "/blog/kids-water-bottle-procurement/":("bottle purchasing needs an end-use","id=\"primary-sources\"")
}
try:
 for route,(needle,marker) in routes.items():
  edited='<section class="cms-content"><h1>Approved D1 article body</h1><p>Private-label procurement text approved by the business editor; its original content must remain unchanged by source-based public supplements.</p></section>'
  assert len(edited)>=100
  context.body_overrides[route]=edited
  path=route.lstrip('/')+"index.html"
  shell='<html><head><title>Approved D1 content</title></head><body><main id="main-content"><p>OLD ORIGINAL SOURCE BODY</p></main></body></html>'
  site.build_url(path,"QA",shell,context=context)
  result=captured[path]
  assert edited in result,(route,"CMS body discarded")
  if route.startswith("/blog/") and not isinstance(BLOG_POSTS.get(route.strip("/").split("/")[-1],{}).get("editorialEvidence"),dict):
   continue
  assert needle in result,(route,"verified supplement missing")
  assert marker in result,(route,"reviewed source module missing")
  # An editor may later save the supplemental text together with the body.
  # It must never be appended a second time.
  supplement=(render_primary_evidence(route.strip("/").split("/")[-1])
              if route.startswith("/blog/") else for_route(route,""))
  context.body_overrides[route]=edited+supplement
  site.build_url(path,"QA",shell,context=context)
  unique_marker=('class="section '+marker+'"' if route in ('/manufacturing/','/quality-control/')
                 else marker)
  assert captured[path].count(unique_marker)==1,(route,"duplicate editorial supplement")
finally:
 site.write=old_write
 context.body_overrides.clear()
 context.body_overrides.update(saved)
print("XUYI_EDITORIAL_D1_OVERLAY_PASSED",len(routes),"routes; original text retained, no duplicate references")
