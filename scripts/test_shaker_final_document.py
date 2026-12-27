#!/usr/bin/env python3
"""Offline integration: the real route loop prepares, renders and writes a localized collection."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from locale_route_contract import LocaleRouteInputs
from locale_route_renderer import render_localized_routes
from shaker_category_editorial import LINKS, LINK_COPY, _render_links_block

ROUTE = "/collections/plastic-shaker-bottles/"
HREFS = [href for href, _ in LINKS]
SAMPLE_SERIES = {m: {"slug":m, "model":m, "capacity":cap, "category":"Plastic Shaker Bottles"}
                 for m,cap in (("501","500ml"),("502","700ml"),("509","400ml"))}
SECTION = re.compile(r'<section class="section section--soft shaker-wholesale-links">.*?</section>', re.S)
KNOWN_ES_SHA = "aa8b5939d48d3488c2adda44664b3307be66931e6996db9d9752ba85f6cc5863"

def old_block(hrefs):
    return _render_links_block(LINK_COPY["en"], zip(hrefs, [label for _, label in LINKS]))

def write_one(base, locale, owner, approved):
    origin = "https://xuyibottles.com"
    langs = [{"code":"en","pathPrefix":""},{"code":locale,"pathPrefix":locale}]
    live = {locale:langs[1]}
    src = base / ROUTE.strip("/") / "index.html"
    src.parent.mkdir(parents=True,exist_ok=True)
    src.write_text('<html lang="en"><head><title>Factory</title><meta name="description" content="Factory"></head><body><main id="main-content"><h1>Source</h1></main></body></html>',encoding="utf-8")
    fields = {"mainHtml":'<h1>Collection</h1>' + owner,"title":"Test","description":"Test"}
    data = {}
    inputs = LocaleRouteInputs(data,langs,langs,live,{(ROUTE,locale):fields},[],{},set(),{locale:set(approved)})
    context = SimpleNamespace(dist=base, origin=origin, runtime_ui_translations={}, ui_translations={}, product_overrides={},
                              catalog=SimpleNamespace(CATALOG_SOURCE="d1", SERIES=SAMPLE_SERIES, CAT={}))
    _, count = render_localized_routes(inputs,context=context)
    assert count == 1
    result = (base / locale / ROUTE.strip("/") / "index.html").read_text(encoding="utf-8")
    return SECTION.findall(result)

# Captured from the public ES page at #180. Mixed prefixes below model a source
# owner whose rendered hrefs converge to this result; we did not read private D1.
assert sha256(old_block(["/es"+p for p in HREFS]).encode()).hexdigest() == KNOWN_ES_SHA
with TemporaryDirectory() as tmp:
    base=Path(tmp)
    for locale in ("es","pt","ru","tr"):
        pref = "/"+locale
        mixed=[pref+p if i%2==0 else p for i,p in enumerate(HREFS)]
        fixture=old_block(mixed)
        for approved in (HREFS,HREFS[:-1]):
            expected_hrefs=[pref+p if p in approved else p for p in HREFS]
            out=write_one(base,locale,fixture,approved)
            assert len(out)==1 and LINK_COPY[locale]["title"] in out[0], (locale,"known recommendation still English on disk",out)
            assert re.findall(r'href="([^"]+)"',out[0])==expected_hrefs, (locale,"unapproved localized href")
            for english in ["NEXT STEPS","source-listed","Review custom logo options","Read wholesale purchasing FAQs"]:
                assert english not in out[0], (locale,english)
            assert write_one(base,locale,out[0],approved)==out, (locale,"non-idempotent")
            manual=fixture.replace("Plan a shaker bottle sample","OPS: keep this CTA &amp; note",1)
            assert write_one(base,locale,manual,approved)==[old_block(expected_hrefs).replace("Plan a shaker bottle sample","OPS: keep this CTA &amp; note",1)], (locale,"owner edit lost")
        assert write_one(base,locale,"<p>No module</p>",HREFS)==[]
        assert write_one(base,locale,fixture+fixture,HREFS)==[old_block([pref+p for p in HREFS])]*2
        edited_route=fixture.replace('/products/501/','/products/buyer-approved-sku/')
        edited=write_one(base,locale,edited_route,HREFS)
        assert len(edited)==1 and "NEXT STEPS" in edited[0] and "buyer-approved-sku" in edited[0]
print("XUYI_SHAKER_FINAL_DOCUMENT_PASSED: real prepare/render/write; 4 locales; 6 destinations; reviewed sample hash; locale fallback; owner preservation")


# Check known source-owned defaults in the actual build. A CMS editor may
# intentionally change or remove this module; that is not a deployment failure.
parser = ArgumentParser()
parser.add_argument("--dist", type=Path, help="also verify the final built collection pages")
dist = parser.parse_args().dist
if dist:
    active = json.loads((dist / "build-meta.json").read_text(encoding="utf-8"))["publishedLocales"]
    verified=0
    for locale in ("es","pt","ru","tr"):
        if locale not in active:
            continue
        folder=dist / locale / ROUTE.strip("/")
        blocks=SECTION.findall((folder / "index.html").read_text(encoding="utf-8"))
        if len(blocks)!=1:
            continue
        block=blocks[0]
        actual=re.findall(r'href="([^"]+)"',block)
        safe_targets=len(actual)==6 and all(
            target in (canonical, "/"+locale+canonical) for target,canonical in zip(actual,HREFS)
        )
        if not safe_targets:
            continue
        assert block != old_block(actual), (locale,"known default recommendation still English on disk")
        if LINK_COPY[locale]["title"] not in block:
            continue
        assert "source-listed" not in block, (locale,"English model labels")
        for target in actual:
            assert (dist / target.strip("/") / "index.html").is_file(), (locale,target,"no published target")
        verified+=1
    print("XUYI_SHAKER_DIST_VERIFIED",verified,"recognized source recommendation blocks; distinct CMS content not rewritten")
