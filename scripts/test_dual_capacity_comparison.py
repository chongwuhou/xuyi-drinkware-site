"""Offline regression against exact generated comparisons observed on 10 public #182 pages."""
from argparse import ArgumentParser
from copy import deepcopy
import hashlib
from html import unescape
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"scripts")]
from catalog_repository import SERIES
from product_content import details
from scripts.model_catalog_buyer_comparison import capacity_text, LANG, render_for_product
from scripts.catalog_enrichment import source_body_enrichment

MODELS=("5247","5248")
PUBLIC_HASHES={
    "en":("d5103e4c504dd5","bb7e4e0afcb7ac"),
    "es":("f1d00a7557f249","70ce9ce43e334c"),
    "pt":("9f538a358c2665","06d196a7ce130e"),
    "ru":("86fdc155e99300","042713fe860321"),
    "tr":("2e6cdbcabcd5a6","fc854eaaad7c60"),
}
SECTION=re.compile(r'<section class="section catalog-compare" id="catalog-comparison">.*?</section>',re.S)
def dimensions(html):
    m=re.search(r'<tr><th[^>]*>Catalog Dimensions</th><td[^>]*>(.*?)</td></tr>',html,re.S)
    if not m: raise AssertionError("Missing Catalog Dimensions row")
    return unescape(re.sub(r'<[^>]*>', '', m[1]))
def assert_capacity(block, model, locale):
    peer="5248" if model=="5247" else "5247"
    assert re.search(r'<a href="(?:/(?:es|pt|ru|tr))?/products/'+peer+r'/">'+peer+r'</a></th><td>450 mL / 700 mL</td>',block),(model,locale,"peer",block)
    brief=block.split('class="catalog-compare__brief">',1)[1].split("</div>",1)[0]
    assert LANG[locale]["capacityLabel"]+": 450 mL / 700 mL" in brief,(model,locale,"summary",brief)

class CapacityProjection(unittest.TestCase):
    def setUp(self):
        # Freeze the projection inputs, not live CMS data: a legitimate subsequent
        # owner edit is not a failure of the historical-block recognition test.
        self.rows={}
        for m,cap,material in (("5247","450 ml/700ml product dimensions 450ml 6.5*16.8cm","PP"),
                               ("5248","450 ml/700ml product dimensions 450ml 6.5*16.8cm","PP"),
                               ("509","400 ml","PP+PE"),("510","400 ml","PP"),
                               ("501","500 ml product dimensions 500ml 8.5*17.5cm","PP+PE")):
            row=deepcopy(SERIES[m])
            row.update(capacity=cap,dimensions="",material=material,
                       variants=[dict(capacity=cap,dimensions="",material=material,colors="",packing="",carton_quantity="")])
            self.rows[m]=row
        patcher=patch("scripts.model_catalog_buyer_comparison.SOURCE_MODELS",list(self.rows.values())[:4])
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_real_comparison_and_owner_precedence(self):
        for loc,hashes in PUBLIC_HASHES.items():
            for model,checksum in zip(MODELS,hashes):
                row=self.rows[model]; live_shape=render_for_product(row,loc).replace("450 mL / 700 mL","450 mL")
                # This also guards against accidentally matching or replacing an owner block by CSS.
                self.assertEqual(hashlib.sha256(live_shape.encode()).hexdigest()[:14],checksum)
                pim = "<table><tbody><tr><td>Primary specifications</td></tr></tbody></table>"
                for input_body in (pim,pim+live_shape):
                    generated=source_body_enrichment(input_body,loc,row)
                    blocks=SECTION.findall(generated); self.assertEqual(len(blocks),1)
                    assert_capacity(blocks[0],model,loc)
                    self.assertEqual(source_body_enrichment(generated,loc,row),generated)
                manual=live_shape.replace("450 mL","Special pack chosen by customer",1)
                self.assertIn(manual,source_body_enrichment(pim+manual,loc,row))
        self.assertEqual(capacity_text(self.rows["501"],LANG["en"]),"500 mL")
    def test_catalog_corrects_but_never_assigns_other_size(self):
        for m in MODELS:
            row=deepcopy(self.rows[m])
            table=dimensions(details(row))
            self.assertRegex(table,r"450\s*mL",msg=table)
            self.assertIn("6.5*16.8cm",table)
            self.assertIn("confirm",table.lower())
            self.assertIn("700",table)
            self.assertEqual(dimensions(details(self.rows["501"])),"8.5*17.5cm")
            for v in row["variants"]: v["dimensions"]="12*21cm"; v["capacity"]="450ml / 700ml"
            row.update(capacity="450ml / 700ml",dimensions="12*21cm")
            unassigned=dimensions(details(row))
            self.assertIn("12*21cm",unassigned)
            self.assertIn("selected capacity",unassigned.lower())
            self.assertNotIn("6.5",unassigned)
            self.assertNotIn("450 mL:",unassigned)
            # An explicit editor field is authoritative, even if the capacity note
            # contains an old size for a different sample.
            for v in row["variants"]: v["dimensions"]="700 mL: 12*21cm"
            row["dimensions"]="700 mL: 12*21cm"
            self.assertIn("700 mL: 12*21cm",dimensions(details(row)))

if __name__=="__main__":
    parser=ArgumentParser()
    parser.add_argument("--dist",type=Path)
    args=parser.parse_args()
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(CapacityProjection)
    if not unittest.TextTestRunner().run(suite).wasSuccessful(): raise SystemExit(1)
    if args.dist:
        for loc in PUBLIC_HASHES:
            for model in MODELS:
                path=args.dist / ("" if loc=="en" else loc) / "products" / model / "index.html"
                doc=path.read_text(encoding="utf-8")
                block,=SECTION.findall(doc);assert_capacity(block,model,loc)
                if loc=="en":
                    value=dimensions(doc)
                    assert "confirm" in value.lower() and ("selected capacity" in value.lower() or "450 mL" in value), (model,value)
        from scripts.localized_catalog_dimension_reference import MODELS as SINGLE_SKUS, FIELDS, SIZE
        from product_editorial_openings import COPY
        for loc,(_,label,_,pattern) in FIELDS.items():
            for model in SINGLE_SKUS:
                path=args.dist/loc/"products"/model/"index.html"
                doc=path.read_text(encoding="utf-8")
                reviewed=SIZE.search(COPY[model][loc])
                assert reviewed is not None, (loc,model,"missing reviewed evidence")
                expected=pattern.format(size=reviewed.group())
                assert '<th scope="row">'+label+'</th><td>'+expected+'</td>' in doc, (loc,model,"current catalogue/owner mismatch; inspect, never overwrite manually")
        print("REAL_DIST_VERIFIED: 10 dual-volume comparisons, 2 English scoped dimension rows, 20 localized references")

