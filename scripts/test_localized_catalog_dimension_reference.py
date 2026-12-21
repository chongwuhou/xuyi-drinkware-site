"""Test exact historical CMS cells via the real product route stage without a network."""
from copy import deepcopy
from html import escape
from pathlib import Path
import re
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/"scripts")]
from scripts.locale_route_product import apply_product_source_fields
from scripts.localized_catalog_dimension_reference import FIELDS, MODELS, project_dimension_reference
from product_editorial_openings import COPY
from catalog_repository import SERIES
SIZES={"501":"8.5*17.5cm","502":"8.5*23.5cm","507":"8.5*18.5cm","509":"8.5*18.5cm","510":"9*23.5cm"}
VOLUMES={"501":"500","502":"700","507":"500","509":"400","510":"400"}
def row(label,value):
    return '<tr><th scope="row">'+label+'</th><td>'+value+'</td></tr>'
def original(model,loc):
    identity,label,pending,_=FIELDS[loc]
    intro='<p class="copy-muted product-buyer-intro" data-pilot-intro="'+model+'">'+escape(COPY[model][loc])+'</p>'
    table='<table class="spec">'+row(identity,model)+row(label,pending)+row("Other","Do not edit")+"</table>"
    return '<section class="section product-overview"><h1>Model '+model+'</h1>'+intro+table+'</section>'
def fixture(model):
    product=deepcopy(SERIES[model])
    capacity=VOLUMES[model]+"ml product dimensions "+VOLUMES[model]+"ml "+SIZES[model]
    product.update(capacity=capacity,dimensions="")
    for var in product["variants"]: var.update(capacity=capacity,dimensions="")
    return product
class DimensionAudit(unittest.TestCase):
    def test_real_stage_four_locales_five_models(self):
        for loc,(ident,label,pending,pattern) in FIELDS.items():
            for model in MODELS:
                product=fixture(model)
                page=original(model,loc)
                route="/products/"+model+"/"
                changed=apply_product_source_fields(page,route=route,locale=loc,product_overrides={},series={**SERIES,model:product},context=None)
                val=re.search(r'<th scope="row">'+re.escape(label)+r'</th><td>([^<]+)</td>',changed).group(1)
                self.assertNotEqual(val,pending,(model,loc))
                self.assertIn(pattern.split("{size}")[0],val)
                self.assertIn(row("Other","Do not edit"),changed)
                self.assertEqual(project_dimension_reference(changed,route,loc,product),changed)
                for manual in [page.replace(row(label,pending),row(label,"Approved separately")),page.replace(row(ident,model),row(ident,"Other SKU")),page.replace('data-pilot-intro="'+model+'"','data-pilot-intro="x"'),page.replace('</p>',' OWNER</p>',1)]:
                    self.assertEqual(project_dimension_reference(manual,route,loc,product),manual)
                for bad in ("","11*99cm","maybe 8.5*18.5cm"):
                    altered=deepcopy(product);altered["capacity"]="500ml";altered["dimensions"]=bad
                    for v in altered["variants"]: v.update(dimensions=bad,capacity="500ml")
                    self.assertEqual(project_dimension_reference(page,route,loc,altered),page)
                if model=="501":
                    self.assertEqual(project_dimension_reference(page,"/products/5247/",loc,product),page)
    def test_variant_disagreement_preserves_owner(self):
        m,loc="501","es";product=fixture(m)
        product["variants"].append({"capacity":"500ml","dimensions":"10*20cm"})
        page=original(m,loc)
        self.assertEqual(project_dimension_reference(page,"/products/501/",loc,product),page)
if __name__=="__main__":unittest.main()

