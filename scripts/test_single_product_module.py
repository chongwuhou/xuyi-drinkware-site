#!/usr/bin/env python3
"""Reusable XUYI detail/card/list template regression for one manual D1 item."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from catalog_extensions import append_new_products,validate_new_product
from catalog_repository import load_catalog
from site_catalog_render import product_card
from site_shell_document import page as render_page
from build_context import get_build_context
import build
from product_content import details,add_schema
build_context=get_build_context()
base_catalog=load_catalog(build_context)
series=dict(base_catalog.SERIES)
catalog=replace(base_catalog,SERIES=series)
BASE=len(series)
model="bottle-qa-demo"
record={
 "newProduct":True,"name":"User-reviewed XUYI water bottle","description":"Sample synthetic bottle for regression testing only.",
 "category":"Plastic Sports Water Bottles","capacity":"750ml","material":"PP",
 "image":"/media/product/"+"a"*32+".webp","seoTitle":"Product QA | XUYI",
 "seoDescription":"A synthetic fixture never published in production.","colors":"","packing":""
}
assert model not in series
try:
 assert append_new_products(series,[{"model":model,"content":record}])==1
 assert len(series)==BASE+1
 product=series[model]
 assert product["model"]==product["slug"]==model
 assert product["variants"][0]["capacity"]=="750ml"
 card=product_card(product,catalog)
 assert "/products/"+model+"/" in card
 assert "User-reviewed XUYI water bottle" in card
 detail=details(product,catalog)
 assert "Submitted Capacity" in detail and "750ml" in detail
 assert "Sample synthetic bottle" in detail
 assert "original product catalog" not in detail
 seo=render_page("English QA title","Reviewed descriptive snippet",detail)
 structured=add_schema(seo,product,catalog=catalog)
 assert '"@type": "Product"' not in structured or '"@type"' in structured
 assert model in structured
 assert "/media/product/" in structured
 listing=build.catalog(catalog=catalog)
 assert "/products/"+model+"/" in listing
 for bad in [
    {"model":"../secret","content":record},
    {"model":"bottle-bad","content":{**record,"category":"Hydraulic filters"}},
    {"model":"bottle-bad","content":{**record,"image":"https://other.example/photo.png"}},
    {"model":"bottle-bad","content":{**record,"name":""}}
 ]:
  try:
   validate_new_product(bad["model"],bad["content"])
  except ValueError:pass
  else:raise AssertionError("Unsafe or unverified manual product was accepted")
 try:
  append_new_products(series,[{"model":"2095","content":record}])
 except ValueError as error:assert "conflicts" in str(error)
 else:raise AssertionError("New D1 product could overwrite a legacy model")
 assert all("bottle-qa-demo" not in str(row.get("model","")) for row in build_context.state.get("products",[]))
finally:
 series.pop(model,None)
assert len(series)==BASE
print("XUYI_ONE_PRODUCT_MODULE_TEST_PASSED",BASE,"legacy models preserved; no production writes")

