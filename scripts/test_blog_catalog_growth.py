#!/usr/bin/env python3
"""Regression: the canonical Blog source grows without date-batch discovery."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from build_context import ROOT, BUILD_STATE
from blog_view_model import BLOG_POSTS, ARTICLES
from site_blog_view import render_d1_blog_index
from blog_editorial import GUIDES,BUYER_MATRICES
from build import blog_index,blog_index_rows
from sitemap_modification import source_lastmod

snapshot_path=Path(ROOT)/"_local_ops"/"build-snapshot.json"
snapshot_state=json.loads(snapshot_path.read_text(encoding="utf8")) if snapshot_path.is_file() else {}
snapshot_blog_rows=snapshot_state.get("blogPosts",[])

# The release workflow always supplies a D1 snapshot. A standalone checkout
# may intentionally have no snapshot; do not resurrect repository Blog JSON
# merely to make this acceptance test produce data.
if not BLOG_POSTS:
    print("XUYI_BLOG_D1_CATALOG_GROWTH_SKIPPED no D1 snapshot")
    raise SystemExit(0)

expected={str(row.get("slug")) for row in snapshot_blog_rows
          if isinstance(row,dict) and row.get("status")=="published"
          and str(row.get("slug") or "")}
if not expected:
    expected=set(BLOG_POSTS)
assert expected
assert expected.issubset(BLOG_POSTS)
assert expected.issubset(GUIDES)
assert set(BLOG_POSTS)==set(GUIDES)
assert set(BUYER_MATRICES).issubset(GUIDES)
published_source={str(row.get("slug")) for row in snapshot_blog_rows
                  if isinstance(row,dict) and row.get("status")=="published"
                  and str(row.get("slug")) in BLOG_POSTS}
loaded_published={str(row.get("slug")) for row in BUILD_STATE.get("blogPosts",[])
                  if isinstance(row,dict) and row.get("status")=="published"
                  and str(row.get("slug")) in BLOG_POSTS}
assert set(slug for slug,_,_ in ARTICLES)==(loaded_published or set(BLOG_POSTS))
body=blog_index()
for slug in list(expected)[:3]:
 assert '/blog/'+slug+'/' in body
 if (Path(ROOT)/"_local_ops"/"build-snapshot.json").is_file():
  d1_row=next((row for row in snapshot_blog_rows
               if isinstance(row,dict) and row.get("slug")==slug
               and row.get("status")=="published"),None)
  assert d1_row and BLOG_POSTS[slug].get("updated")==d1_row.get("updated"),slug
  expected_lastmod=str((d1_row or {}).get("updated") or BLOG_POSTS[slug].get("updated") or "")[:10]
  assert source_lastmod("/blog/"+slug+"/")==expected_lastmod,slug
  assert source_lastmod("/pt/blog/"+slug+"/")==expected_lastmod,slug
# A static build with a live D1 snapshot must render the full published D1
# catalogue, including CMS-only articles not yet in the source registry.
static_slug=ARTICLES[0][0]
static_post=BLOG_POSTS[static_slug]
previous=BUILD_STATE.get("blogPosts")
BUILD_STATE["blogPosts"]=[
 {"slug":"cms-only-published-guide","status":"published",
  "title":"CMS-only published buyer guide","description":"A complete CMS article description for the catalogue regression.",
  "cover":"/media/blog/cms-only-published-guide.webp","group":"BUYER RESOURCES"},
 {"slug":static_slug,"status":"published","title":static_post["title"],
  "description":static_post["description"],"cover":static_post["cover"],"group":static_post.get("group","BUYER RESOURCES")}
]
rows=blog_index_rows()
assert [row["slug"] for row in rows[:2]]==["cms-only-published-guide",static_slug]
assert len({row["slug"] for row in rows})==len(rows)
assert len(rows)==len(BUILD_STATE["blogPosts"])

# Owner-edited D1 page bodies may use a different wrapper. The renderer must
# still inject every published D1 card without replacing the owner content.
owner_body='<section class="owner-copy"><p>Owner-managed introduction.</p></section>'
owner_rendered=render_d1_blog_index(owner_body)
assert "Owner-managed introduction." in owner_rendered
assert owner_rendered.count('class="news-card"')==len(BUILD_STATE["blogPosts"])

legacy_body='<div class="owner-cards"><article class="news-card">stale card</article></div>'
legacy_rendered=render_d1_blog_index(legacy_body)
assert legacy_rendered.count('class="news-card"')==len(BUILD_STATE["blogPosts"])
assert "stale card" not in legacy_rendered

if previous is None:BUILD_STATE.pop("blogPosts",None)
else:BUILD_STATE["blogPosts"]=previous
print("XUYI_BLOG_D1_CATALOG_GROWTH_OK",len(BLOG_POSTS),"published D1 guides; D1 route boundary validated")

