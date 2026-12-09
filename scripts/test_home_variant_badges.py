"""Homepage badge contract: actual generated, English and localized render paths."""
from pathlib import Path
import sys
import re
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from site_page_builders import bottle_collection_tabs
from site_route_home import render_home
from scripts.locale_route_home import apply_home_route
from product_locale_seo import TRANSPARENT
from product_source_identity import LOCAL_MODEL
from product_slug_fix import ALIASES

def card(href, badge):
    return f'<a class="kreat-collections__item" href="{href}"><strong>Owner headline</strong><span class="kreat-collections__model">{badge}</span></a>'

def main():
    cat_names=("Plastic Sports Water Bottles","Kids Plastic Water Bottles","Large Capacity Water Jugs","Plastic Shaker Bottles")
    names={c:(c,"group","/media/excel/image.webp") for c in cat_names}
    def row(model,slug,name):
        return dict(model=model,slug=slug,name=name,images=[f"/media/excel/{slug}.webp"],category=cat_names[0])
    rows=[row("2400透明款","2400-transparent","Owner Model 7"),row("7","7","Owner Model 7")]
    generated=bottle_collection_tabs(SimpleNamespace(CAT=names,SERIES={r["slug"]:r for r in rows}))
    assert '<span class="kreat-collections__model">Model 2400 (Transparent Variant)</span>' in generated
    assert re.findall(r"<strong>(.*?)</strong>",generated)[:2]==["Owner Model 7","Owner"]
    for locale,label in TRANSPARENT.items():
        lead=LOCAL_MODEL[locale]
        prefix="" if locale=="en" else "/"+locale
        before=[];after=[]
        for legacy,slug in ALIASES.items():
            number=slug.split("-")[0]
            old=lead+" "+number+"透明款"
            href=prefix+"/products/"+slug+"/"
            before.append(card(href,old))
            after.append(card(href,f"{lead} {number} ({label})"))
        for slug,badge in [("2400","Model 2400透明款"),("2400-transparent","Owner badge for 2400透明款"),("other","Model 2400透明款")]:
            both=card(prefix+"/products/"+slug+"/",badge); before.append(both);after.append(both)
        body="".join(before)
        if locale=="en":
            result=render_home(body,"/")
            assert render_home(body,"/about/")==body
        else:
            result,_=apply_home_route(body,'<script type="application/json" id="xuyi-home-banners"></script>',data={"languages":{"languages":[{"code":code,"enabled":True,"publishReady":True} for code in TRANSPARENT]}},locale=locale,routes_by_locale={locale:set()},context=None)
        assert "".join(after) in result,locale
    print("XUYI_HOME_VARIANT_BADGES_PASS")
if __name__=="__main__": main()
