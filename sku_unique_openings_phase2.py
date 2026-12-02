"""Second-wave reviewed-by-source SKU buyer introductions, before HTML output.

An exact historic D1 mainHtml hash is required for translated pages.
Any later admin edit wins. No invented lids, handling claims or certifications.
"""
from hashlib import sha256
from html import escape
import re

from product_editorial_source import opening_source

BASE=opening_source("phase2-6")
EN=BASE["en"]
LOCALES=BASE["locales"]
OWNER=BASE["owner"]
ADDENDA=BASE["addenda"]

# All reviewed cohorts are merged once from the versioned canonical bundle.
# D1/CMS owner content still wins at the exact-hash guard below.
for source_name in ("phase2-next14","phase3-next14","phase4-next14",
                    "phase5-next14","phase6-lo8","phase7-g8","phase8-last3"):
    source=opening_source(source_name)
    for group,models in source["en"].items():
        EN.setdefault(group,{})
        assert not set(models).intersection(EN[group]), "Product editorial opening overlap: "+source_name
        EN[group].update(models)
    for slug in (sku for group in source["en"].values() for sku in group):
        LOCALES[slug]={lang:source["locales"][lang][slug] for lang in source["locales"]}
    OWNER.update(source.get("owner",{}))
    ADDENDA.update(source.get("addenda",{}))

CATEGORY={"sports":"Plastic Sports Water Bottles","kids":"Kids Plastic Water Bottles",
          "jugs":"Large Capacity Water Jugs","shakers":"Plastic Shaker Bottles"}
SELECTED_GROUP={slug:group for group,items in EN.items() for slug in items}
COPY={slug:{"en":paragraph,**LOCALES[slug]} for group,items in EN.items() for slug,paragraph in items.items()}
for sku,extras in ADDENDA.items():
 for locale,extra in extras.items():
  COPY[sku][locale]=COPY[sku][locale].rstrip()+" "+extra.strip()

def editor_intro(body,row,locale,owner_edited=False):
 if owner_edited:return body
 slug=str(row.get("slug",""))
 paragraph=COPY.get(slug,{}).get(locale)
 if paragraph is None:return body
 if row.get("category")!=CATEGORY[SELECTED_GROUP[slug]]:
  raise ValueError("Second-wave SKU/category mismatch: "+slug)
 if 'data-pilot-intro="'+slug+'"' in body:return body
 if locale!="en":
  baseline=OWNER.get(slug,{}).get(locale)
  if not baseline or sha256(body.encode("utf8")).hexdigest()!=baseline:return body
 h1=re.search(r"<h1\b[^>]*>.*?</h1>",body,re.I|re.S)
 if not h1:return body
 remainder=body[h1.end():]
 original=re.match(r'\s*<p class="copy-muted">[\s\S]*?</p>',remainder)
 if not original:return body
 if slug.casefold() not in paragraph.casefold():raise ValueError("Reviewed model missing: "+slug+"/"+locale)
 rendered='<p class="copy-muted product-buyer-intro" data-pilot-intro="'+escape(slug)+'">'+escape(paragraph)+'</p>'
 return body[:h1.end()]+rendered+remainder[original.end():]
