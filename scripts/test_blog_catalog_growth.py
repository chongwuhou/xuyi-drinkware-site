#!/usr/bin/env python3
"""Regression: the canonical Blog source grows without date-batch discovery."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from blog_catalog_source import load_guides
from site_renderer import ROOT,BLOG_POSTS,ARTICLES,BUILD_STATE,render_d1_blog_index
from blog_editorial import GUIDES,BUYER_MATRICES
from build import blog_index,blog_index_rows
from sitemap_modification import source_lastmod

snapshot_path=Path(ROOT)/"_local_ops"/"build-snapshot.json"
snapshot_state=json.loads(snapshot_path.read_text(encoding="utf8")) if snapshot_path.is_file() else {}
snapshot_blog_rows=snapshot_state.get("blogPosts",[])

expected={
 "homeware-store-reusable-water-bottles-wholesale",
 "tennis-club-team-water-bottles-bulk-buying",
 "functional-training-gym-member-bottles-wholesale"
}
assert expected.issubset(BLOG_POSTS)
assert expected.issubset(GUIDES)
assert expected.issubset(BUYER_MATRICES)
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
for slug in expected:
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
with TemporaryDirectory() as tmp:
 root=Path(tmp);data=root/"data";data.mkdir()
 base={"slug":"baseline","title":"Baseline title","description":"A validated source"}
 future={"slug":"new-future-topic","title":"New future buyer title","description":"A future approved source"}
 (data/"blog-guides.json").write_text(json.dumps([base,future]),encoding="utf8")
 (data/"blog-guides-20261102-not-approved.json").write_text("invalid",encoding="utf8")
 (data/"blog-scheduled-draft.json").write_text(json.dumps({"slug":"scheduled-draft","title":"Scheduled draft","description":"Must stay out of the static catalog until D1 publishes it."}),encoding="utf8")
 assert [p["slug"] for p in load_guides(root)]==["baseline","new-future-topic"],"Only the canonical source may feed the static Blog catalogue"
 (data/"blog-guides.json").write_text(json.dumps([base,future,future]),encoding="utf8")
 try:
  load_guides(root)
 except ValueError as exc:
  assert "Duplicate Blog slug" in str(exc)
 else:
  raise AssertionError("Duplicate future slug not rejected")
print("XUYI_BLOG_SOURCE_CANONICAL_GROWTH_OK",len(BLOG_POSTS),"compatibility guides; D1 route boundary and duplicate rejection validated")

