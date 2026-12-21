#!/usr/bin/env python3
"""Exercise the real localized collection route with synthetic public content, no network."""
from html import unescape
from pathlib import Path
import re
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from locale_route_catalog import prepare_catalog_route_body
from site_template_render import e
from shaker_category_editorial import LINKS, SECTIONS, render, render_links

route = "/collections/plastic-shaker-bottles/"
context = SimpleNamespace(catalog=SimpleNamespace(CATALOG_SOURCE="d1", SERIES={}, CAT={}), ui_translations={})
guides = re.compile(r'<section class="section shaker-wholesale-guide">.*?</section>', re.S)
raw = render()
source = guides.findall(raw)
assert len(source) == 3
owner = '<aside data-owner="manual">Owner HTML – keep &amp; do not rewrite.</aside>'
titles = {
    "es": ["Cómo comparar modelos", "Planifique la impresión", "Lista de aprobación"],
    "pt": ["Compare os modelos", "Planeje a aplicação", "Use uma lista"],
    "ru": ["Как сравнить модели", "Согласуйте нанесение", "Составьте лист"],
    "tr": ["Toptan fiyat istemeden", "Logo baskısını", "Her shaker modeli"],
}

def via_route(body, locale, target=route):
    return prepare_catalog_route_body(body, route=target, locale=locale,
        live={locale:{"pathPrefix":locale}}, routes_by_locale={locale:set()}, context=context)

for loc, expected in titles.items():
    output = via_route(owner + raw + owner, loc)
    blocks = guides.findall(output)
    assert len(blocks) == 3 and output.count(owner) == 2, loc
    assert via_route(output, loc) == output, (loc, "repeat rendering must not change or duplicate guides")
    for i, (section, block) in enumerate(zip(SECTIONS, blocks)):
        assert expected[i] in block, (loc, i, "localized heading not found")
        assert len(re.findall(r"<h3>.*?</h3>", block)) == 3, (loc, i, "buyer check count")
        paragraphs = re.findall(r"<p(?: [^>]*)?>(.*?)</p>", block)
        assert len(paragraphs) == 4 and all(len(t.strip()) > 80 for t in paragraphs), (loc, i, "thin/missing guidance")
        plain = unescape(block)
        for english in [section["eyebrow"], section["title"], section["lead"],
                        *(x for pair in section["items"] for x in pair)]:
            assert english not in plain, (loc, i, "English source residue", english)
        assert sorted(re.findall(r"\d+", unescape(source[i]))) == sorted(re.findall(r"\d+", plain)), (loc, i, "numeric facts changed")

    # A CMS editor changed only a paragraph, keeping the original classes and H2.
    # Do not undo it or insert a replacement guide; the other two still localize.
    modified = source[0].replace("</p>", " " + owner + "</p>", 1)
    partially_authored = via_route(modified + source[1] + source[2], loc)
    assert modified in partially_authored and expected[0] not in partially_authored, loc
    assert expected[1] in partially_authored and expected[2] in partially_authored, loc
    current_links = render_links()
    legacy_links = current_links
    for (_, label), compact in zip(LINKS[:3], ("500ml", "700ml", "400ml")):
        prior_label = label.replace(compact[:-2] + " ml", compact)
        assert e(prior_label) in legacy_links
        legacy_links = legacy_links.replace(e(prior_label), e(label), 1)
    # Recommendation ownership is decided after published href projection by
    # the document renderer; only the three buying guides belong to this stage.
    assert via_route(legacy_links, loc) == legacy_links, (loc, "early recommendation rewrite")
    prefixed_legacy = legacy_links.replace('href="/', f'href="/{loc}/')
    assert via_route(prefixed_legacy, loc) == prefixed_legacy, (loc, "early prefixed rewrite")
    authored_prefixed = prefixed_legacy.replace("Plan a shaker bottle sample", "OWNER-APPROVED-CTA", 1)
    assert via_route(authored_prefixed, loc) == authored_prefixed, (loc, "authored published variant replaced")

    authored_links = current_links.replace("Plan a shaker bottle sample", "OWNER-APPROVED-CTA", 1)
    assert via_route(authored_links, loc) == authored_links, (loc, "owner CTA replaced")
    owned_current_locale = render_links(loc).replace('class="benefit"', 'class="benefit" data-owner="yes"', 1)
    assert via_route(owned_current_locale, loc) == owned_current_locale, (loc, "authored locale block replaced")
    assert via_route(owner, loc) == owner, (loc, "must not inject absent modules")
    assert via_route("".join(source), loc, "/collections/unrelated/") == "".join(source)
    assert guides.findall(render(loc)) == blocks, (loc, "direct source and localized route must agree")
assert guides.findall(render("en")) == source
print("XUYI_SHAKER_WHOLESALE_EDITORIAL_LOCALES_PASSED: four locales x three guides; authored HTML preserved")
