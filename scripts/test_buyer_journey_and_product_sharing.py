#!/usr/bin/env python3
"""Five-language buyer paths, orphan checks and authentic product share images."""
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from buyer_journey_internal_links import PATHWAYS, LOCALES, TEXT
from product_share_images import ORIGIN

DIST = ROOT / "dist"
pages = {
    "/" + file.relative_to(DIST).as_posix().removesuffix("index.html"): file
    for file in DIST.rglob("index.html")
    if file.relative_to(DIST).as_posix() != "admin/index.html"
}
assert len(pages) >= 755, ("Published page baseline shrank",len(pages))


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.inbound = []

    def handle_starttag(self, tag, attrs):
        fi…3136 tokens truncated…strip('/')+"index.html"
  shell='<html><head><title>Approved D1 content</title></head><body><main id="main-content"><p>OLD ORIGINAL SOURCE BODY</p></main></body></html>'
  site.build_url(path,"QA",shell)
  result=captured[path]
  assert edited in result,(route,"CMS body discarded")
  if route.startswith("/blog/") and not isinstance(site.BLOG_POSTS.get(route.strip("/").split("/")[-1],{}).get("editorialEvidence"),dict):
   continue
  assert needle in result,(route,"verified supplement missing")
  assert marker in result,(route,"reviewed source module missing")
  # An editor may later save the supplemental text together with the body.
  # It must never be appended a second time.
  supplement=(render_primary_evidence(route.strip("/").split("/")[-1])
              if route.startswith("/blog/") else for_route(route,""))
  site.BODY_OVERRIDES[route]=edited+supplement
  site.build_url(path,"QA",shell)
  unique_marker=('class="section '+marker+'"' if route in ('/manufacturing/','/quality-control/')
                 else marker)
  assert captured[path].count(unique_marker)==1,(route,"duplicate editorial supplement")
finally:
 site.write=old_write
 site.BODY_OVERRIDES.clear()
 site.BODY_OVERRIDES.update(saved)
print("XUYI_EDITORIAL_D1_OVERLAY_PASSED",len(routes),"routes; original text retained, no duplicate references")
