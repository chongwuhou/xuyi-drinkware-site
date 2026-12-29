#!/usr/bin/env python3
"""Verify a reviewed Blog batch through live locale, list, detail and media URLs."""
from __future__ import annotations
import json,os,sys,time
from pathlib import Path
from urllib.error import HTTPError,URLError
from urllib.parse import quote
from urllib.request import Request,urlopen
from blog_html_contract import (
    extract_checklist_items,
    extract_faq_pairs,
    validate_localized_blocks,
    validate_blog_html_contract,
)
ORIGIN=os.environ.get("SITE_ORIGIN","https://xuyibottles.com").rstrip("/")
def get(path,attempts=4):
 last=None
 for n in range(attempts):
  try:
   req=Request(ORIGIN+path,headers={"Accept":"text/html,application/json,image/webp,*/*;q=.8","Cache-Control":"no-cache","User-Agent":"XUYI-Live-Blog-Batch-Verify/1.0"})
   with urlopen(req,timeout=30) as r:return r.status,r.headers.get("content-type",""),r.read()
  except (HTTPError,URLError,TimeoutError) as e:
   last=e
   if n+1<attempts:time.sleep(3)
 raise RuntimeError(f"GET failed: {ORIGIN+path}: {last}")
def prefixes():
 status,_,raw=get("/api/site-settings")
 if status!=200:raise RuntimeError(f"site-settings HTTP {status}")
 lang=(json.loads(raw.decode()) or {}).get("languages") or {}; source=str(lang.get("sourceLocale") or "en"); result=[]
 for item in lang.get("items") or []:
  if item.get("public") is False:continue
  code=str(item.get("code") or "").strip()
  if not code:continue
  p=str(item.get("pathPrefix") or ""); result.append((code, "" if code==source else (p if p.startswith("/") else "/"+(p or code))))
 if not result:raise RuntimeError("D1/config returned no public languages")
 return source, [(code, prefix.rstrip("/")) for code, prefix in result]
def path_for(prefix,route):return prefix+route if prefix else route
def faq_details(html):
 start=html.find('<section class="blog-faq">')
 if start<0:return 0
 end=html.find("</section>",start)
 return html[start:end if end>=0 else len(html)].count("<details>")
def main():
 if len(sys.argv)!=2:raise SystemExit("usage: verify_blog_batch_live.py <reviewed-batch.json>")
 data=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); posts=data.get("posts",[]) if isinstance(data,dict) else data; media=data.get("media",[]) if isinstance(data,dict) else []
 if not posts:raise SystemExit("empty Blog batch")
 checked={"media":0,"lists":0,"details":0}; source_locale, langs=prefixes()
 for item in media:
  path=str(item.get("path","")); status,ctype,raw=get(path)
  if status!=200 or "image/" not in ctype.lower() or len(raw)<30000:raise RuntimeError(f"Blog media live contract failed: {path} HTTP {status} {ctype} {len(raw)}")
  checked["media"]+=1
 for post in posts:
  slug=quote(str(post.get("slug","")).strip(),safe="-_"); cover=str(post.get("cover",""))
  if not slug:raise RuntimeError("Blog batch post has no slug")
  source_prefix=dict(langs).get(source_locale, "")
  source_path=path_for(source_prefix, "/blog/"+slug+"/")
  source_status,_,source_raw=get(source_path)
  if source_status!=200:
   raise RuntimeError(f"Blog source detail unavailable: {source_path} HTTP {source_status}")
  source_html=source_raw.decode("utf-8","replace")
  source_faq=extract_faq_pairs(source_html)
  source_checklist=extract_checklist_items(source_html)
  for locale,prefix in langs:
   list_path=path_for(prefix,"/blog/"); status,_,raw=get(list_path); html=raw.decode("utf-8","replace"); link=path_for(prefix,"/blog/"+slug+"/")
   if status!=200 or link not in html:raise RuntimeError(f"Blog list missing new slug: {list_path} -> {link}")
   checked["lists"]+=1; status,ctype,raw=get(link); html=raw.decode("utf-8","replace")
   if status!=200 or "text/html" not in ctype.lower():raise RuntimeError(f"Blog detail HTTP contract failed: {link} HTTP {status}")
   if html.count('class="blog-section"')!=7 or faq_details(html)!=4:raise RuntimeError(f"Blog detail content contract failed: {link}")
   reviewed_evidence=post.get("editorialEvidence") or post.get("evidence") or {}
   expected_primary_sources=[str(item.get("url") or "").strip() for item in (reviewed_evidence.get("sources") or []) if isinstance(item,dict) and str(item.get("url") or "").strip()]
   if len(expected_primary_sources)!=3: raise RuntimeError(f"Blog post has no 3 reviewed primary sources: {slug}")
   validate_blog_html_contract(html,slug=str(post.get("slug","")).strip(),locale=locale,locale_prefix=prefix,expected_related_slugs=post.get("related") or [],expected_primary_source_urls=expected_primary_sources,expected_product_skus=[note.get("sku") for note in (post.get("product_notes") or [])])
   if locale != source_locale:
    try:
     validate_localized_blocks(source_faq, extract_faq_pairs(html), source_checklist, extract_checklist_items(html), slug=slug, locale=locale)
    except ValueError as exc:
     raise RuntimeError(str(exc) + ": " + link) from exc
   if "BreadcrumbList" not in html or 'rel="canonical"' not in html:raise RuntimeError(f"Blog detail SEO contract failed: {link}")
   if cover and cover not in html:raise RuntimeError(f"Blog detail cover mismatch: {link} -> {cover}")
   checked["details"]+=1
 print("XUYI_LIVE_BLOG_BATCH_VERIFY_PASS",json.dumps(checked,sort_keys=True))
if __name__=="__main__":main()

