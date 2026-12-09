#!/usr/bin/env python3
"""Source-of-truth acceptance: shaker wholesale landing depth + 16 FAQ rewrites.

Does not mutate dist/ or D1. D1 owner edits must replace fallback source bodies.
"""
import json
import re
import sys
from copy import deepcopy
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from catalog_repository import SERIES, load_catalog
from shaker_category_editorial import SECTIONS, LINKS, replace_links_block
from factory_catalog_locales import catalog_cards
from resource_pages import DATA, faq_page, schema_add
import build
import site_template_render
from build_context import get_build_context
import site_route_pipeline

class Text(HTMLParser):
    def __init__(self):
        super().__init__();self.words=[]
    def handle_data(self,data):
        self.words.append(data)

def word_count(text):
    parser=Text();parser.feed(text)
    return len(re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)?"," ".join(parser.words)))

def answer_words(text):
    return len(re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)?",text))

REVIEWED_16={
 "Is this website able to receive a live inquiry right now?",
 "How long does delivery to the United States or Europe take?",
 "How can a distributor avoid mixing model revisions in warehouse stock?",
 "Can my design files be treated as confidential?",
 "What happens if the prototype does not meet our requirements?",
 "Why can shipping cost be high for an empty large-capacity jug?",
 "Can a plastic bottle be used for boiling water or hot drinks?",
 "Does a custom water bottle require a new mold?",
 "Can I send a competitor-style reference bottle or design sketch?",
 "Can I appoint a third-party inspector?",
 "What shipping documents should accompany a bulk order?",
 "Can I reorder the same printed bottle design later?",
 "Can we source sports bottles, kids bottles, jugs and shakers together?",
 "What is the difference between a stock sample and a pre-production sample?",
 "What quality checks matter most for plastic drinking bottles?",
 "How are express, air freight and sea freight different?",
}
assert len(REVIEWED_16)==16
faq={q:(a,url) for c in DATA["categories"] for q,a,url in c["questions"]}
assert len(faq)>=54
for question in REVIEWED_16:
    assert question in faq,("missing FAQ",question)
    size=answer_words(faq[question][0])
    assert 40<=size<=65,(question,size)
assert len(SECTIONS)>=3 and all(len(x["items"])==3 for x in SECTIONS)
assert {x["slug"] for x in SERIES.values() if x["category"]=="Plastic Shaker Bottles"}
actual=build.catalog("Plastic Shaker Bottles")
assert word_count(actual)>=900,("Shaker landing still thin",word_count(actual))
build_context=get_build_context()
catalog_view=load_catalog(build_context)
for section in SECTIONS:
    assert '<h2 class="section__title">'+section["title"]+"</h2>" in actual
for url,label in LINKS:
    assert 'href="'+url+'"' in actual,(url,"missing contextual source link")
    if url.startswith("/products/"):
        slug=url.split("/")[2]
        assert any(x["slug"]==slug and x["category"]=="Plastic Shaker Bottles" for x in SERIES.values())

# The source-authored recommendation module is reused by localized routes,
# so its model labels, capacity classes, CTAs and links must localize at render
# time rather than being copied from the English source body.
for locale, marker, forbidden in (
    ("en", "Model 501 — source-listed 500ml (16.9 oz class) shaker", ""),
    ("es", "Modelo 501 — coctelera de catálogo de 500ml (clase 16.9 oz)", "Model 501 — source-listed"),
    ("pt", "Modelo 501 — coqueteleira de catálogo de 500ml (classe 16.9 oz)", "Model 501 — source-listed"),
    ("ru", "Модель 501 — шейкер из каталога, 500ml (класс 16.9 oz)", "Model 501 — source-listed"),
    ("tr", "Model 501 — katalogdaki 500ml (16.9 oz sınıfı) shaker", "Model 501 — source-listed"),
):
    localized = replace_links_block(actual, locale, catalog_view)
    localized_block = re.search(
        r'<section class="section section--soft shaker-wholesale-links">[\s\S]*?</section>',
        localized,
        re.I,
    ).group(0)
    assert marker in localized_block, (locale, "localized shaker link missing")
    if forbidden:
        assert forbidden not in localized_block, (locale, "English shaker link leaked")
        assert f' href="/{locale}/products/501/"' in localized_block
        assert f' href="/{locale}/faq/"' in localized_block
        assert "Review custom logo options" not in localized_block
        assert "Read wholesale purchasing FAQs" not in localized_block
        assert "16.9 oz class" not in localized_block

# Existing D1 page HTML may contain a generated English card outside the
# source-priority set. Refresh only the known generated shape; authored copy
# remains untouched.
old_card = (
    '<div class="grid grid--4 product-grid">'
    '<a class="product-card" data-product-card href="/es/products/501/">'
    '<div class="product-card__body"><span class="product-card__small">MODEL 501</span>'
    '<h3>Wholesale B2B PP/PE Protein Shaker Manufacturer — Model 501</h3>'
    '<span class="product-card__capacity">500ml (16.9 oz class)</span></div></a></div>'
)
refreshed = catalog_cards(
    old_card, "es", "/collections/plastic-shaker-bottles/",
    translated_routes={"/es/products/501/"},
    series=catalog_view.SERIES,
    catalog=catalog_view,
)
assert "MODELO 501" in refreshed
assert "500ml (clase 16.9 oz)" in refreshed
assert "16.9 oz class" not in refreshed
# A pre-existing V01001 card comes FIRST: no earlier product can initialize
# its capacity accidentally. Use the reviewed import record rather than inventing a size.
two_way_import = json.loads((ROOT / "scripts/fixtures/factory-catalog-import-2026-11-03.json").read_text(encoding="utf8"))
two_way = dict(next(p["content"] for p in two_way_import["records"] if p["model"] == "v01001"), slug="v01001")
approved_two_way = deepcopy(two_way)
two_way_source = (
    '<div class="grid grid--4 product-grid">'
    '<a class="product-card" data-product-card data-search="owner-keyword" href="/es/products/v01001/">'
    '<div class="product-card__body"><span class="product-card__small">MODEL V01001</span>'
    '<h3>V01001</h3><span class="product-card__capacity">Old size badge</span>'
    '<p data-owner="yes">Keep approved notes.</p></div></a></div>'
)
two_way_output = catalog_cards(
    two_way_source, "es", "/collections/two-way-drinking-cups/",
    translated_routes={"/es/products/v01001/"}, series={"v01001": two_way}, catalog=catalog_view,
)
assert two_way == approved_two_way
assert "600ml" in two_way_output and two_way["capacity"] == "600ml"
assert two_way_output.count('href="/es/products/v01001/"') == 1
assert '<span class="product-card__small">MODELO V01001</span>' in two_way_output
assert 'product-card__capacity' not in two_way_output and 'Old size badge' not in two_way_output
assert 'owner-keyword' in two_way_output and '<p data-owner="yes">Keep approved notes.</p>' in two_way_output

assert "Compare Protein Shaker Bottle Models Before Requesting Bulk Pricing" not in build.catalog("Plastic Sports Water Bottles")
faq_source=faq_page()
for question in REVIEWED_16:
    assert faq_source.count(question)==1
    assert unescape(faq[question][0]) in unescape(faq_source)
faq_document=schema_add("<html><head></head><body></body></html>","faq","FAQ procurement answers",DATA["categories"])
assert '"@type":"FAQPage"' in faq_document
for question in REVIEWED_16:
    assert json.dumps(faq[question][0],ensure_ascii=False)[1:-1] in faq_document

# Emulate a later D1/CMS editor replacing the English body, rather than
# letting an old shaker source module or old FAQ dataset override their text.
context=get_build_context()
source_write=site_template_render.write
pipeline_write=site_route_pipeline.write
original=dict(context.body_overrides)
captured={}
try:
    capture=lambda path,html:captured.__setitem__(path,html)
    # build_url is intentionally owned by site_route_pipeline after the
    # renderer split; patch the pipeline sink rather than relying on a compatibility facade.
    site_template_render.write=capture
    site_route_pipeline.write=capture
    for route in ("/collections/plastic-shaker-bottles/","/faq/"):
        owner='<section class="cms-approved"><h1>Edited in D1</h1><p>'+(
              "A site owner replaced the page with approved material, including "
              "new sales terms and precise product facts, which must survive "
              "any future complete source rebuild without old editorial copying."
              )+'</p></section>'
        context.body_overrides[route]=owner
        shell='<html><head><title>CMS page</title><meta name="description" content="CMS page"><meta property="og:description" content="CMS page"></head><body><main id="main-content">'+(
            actual if route.startswith("/collections/") else faq_source
        )+'</main></body></html>'
        path=route.lstrip("/")+"index.html"
        site_route_pipeline.build_url(path,"CMS page",shell,context=context)
        html=captured[path]
        assert owner in html,(route,"CMS owner body lost")
        assert "Compare Protein Shaker Bottle Models Before Requesting Bulk Pricing" not in html,(route,"shaker source overwrote D1")
        if route=="/faq/":
            assert "How long does delivery to the United States or Europe take?" not in html
finally:
    site_template_render.write=source_write
    site_route_pipeline.write=pipeline_write
    context.body_overrides.clear()
    context.body_overrides.update(original)

if (ROOT/"dist/collections/plastic-shaker-bottles/index.html").is_file():
    release=(ROOT/"dist/collections/plastic-shaker-bottles/index.html").read_text(encoding="utf8")
    main=release.split('<main id="main-content">',1)[1].split('</main>',1)[0]
    assert word_count(main)>=900
    assert "Compare Protein Shaker Bottle Models Before Requesting Bulk Pricing" in main
if (ROOT/"dist/faq/index.html").is_file():
    release=(ROOT/"dist/faq/index.html").read_text(encoding="utf8")
    for question in REVIEWED_16:
        assert question in release
        assert unescape(faq[question][0]) in unescape(release)
print("XUYI_SHAKER_900_WORDS_AND_16_FAQ_40_TO_65_WORDS_CMS_OWNER_FIRST_PASSED",
      "shaker_source_words",word_count(actual),"updated_answers",len(REVIEWED_16))
