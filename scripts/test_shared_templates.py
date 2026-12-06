#!/usr/bin/env python3
"""Validate the managed-template contract; test XUYI navigation without D1 writes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from site_template_render import read_template, render_template
from site_shell_navigation import PRODUCT_COLUMNS, MINI_MENUS, header as render_header
from site_shell_document import intro
from site_catalog_render import filters, pagination, faq_html
from build_context import BUILD_STATE

names=("shell","header","footer","sidebar","home","listing","content","static","product-card","category-card","page-intro","catalog-filter","catalog-pagination","faq-list","product-spec","product-thumbnails","product-benefit","product-overview","head","contact-form","section-heading","process-step")
for name in names:
    template=read_template(name)
    assert template, name
    if name not in ("catalog-pagination","contact-form"):assert "{{" in template, name
    assert (Path("templates/site")/(name+".html")).exists()
import build
assert 'name="company"' in read_template("contact-form")
assert 'name="email"' in build.contact()
assert '<div class="section__head">' in build.sec("Test heading")
assert build.steps().count('class="step"')==5
assert build.features().count('class="benefit"')==4
assert len(PRODUCT_COLUMNS)==4 and len(MINI_MENUS)==2
assert '<section class="page-intro">' in intro("FAQ","FAQ","Questions")
assert '<div class="filterbar">' in filters()
assert '<div class="pagination">' in pagination()
assert '<div class="faq-list">' in faq_html([("Question?","Answer")])
assert '<table class="spec">' in render_template("product-spec",ROWS="<tr><th>Model</th></tr>")
assert 'class="product-detail__thumbs"' in render_template("product-thumbnails",ITEMS="test")
assert 'class="section product-overview"' in render_template("product-overview",BREADCRUMB="",MAIN_PHOTO="",THUMBNAILS="",MODEL="2095",NAME="Sample",LEAD="Test",SPECS="",SLUG="2095",INQUIRY_MODEL="2095",PHOTO_NOTE="Catalog imagery")
header_markup=render_header()
assert 'id="mobile-navigation"' in header_markup
assert 'id="menu-products"' in header_markup
assert 'data-language-switch' in header_markup
assert 'data-mega-toggle' in header_markup
original=BUILD_STATE.get("navigation")
try:
    BUILD_STATE["navigation"]=[
      {"id":"home","url":"/","label":"Home","parent_id":"","sort_order":10},
      {"id":"products","url":"/products/","label":"Products","parent_id":"","sort_order":20},
      {"id":"sample-extra","url":"/privacy-policy/","label":"Sample Options",
       "parent_id":"","sort_order":75,"new_window":False}
    ]
    changed=render_header()
    assert "Sample Options" not in header_markup_markup
    assert header_markup.count('href="/faq/"')==2, "FAQ must exist in primary desktop and mobile navigation"
    assert changed.count(">Sample Options</a>")==2, "Custom D1 nav must reach desktop and mobile"
    assert '<div class="mega" id="menu-products">' in changed
finally:
    if original is None: BUILD_STATE.pop("navigation",None)
    else: BUILD_STATE["navigation"]=original

head_template = read_template("head")
assert "{{ASSET_VERSION}}" in head_template
assert "/assets/site.css?v={{ASSET_VERSION}}" in head_template

print("XUYI_SHARED_TEMPLATES_NAV_REGRESSION_PASSED",len(names),"templates")
