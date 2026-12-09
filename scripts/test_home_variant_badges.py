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
    from home_variant_badges import product_photo_label
    from media_alt_render import apply_media_alts
    assert product_photo_label("Owner Model 7","7")=="Owner Model 7"
    assert product_photo_label("Owner Model 70","7")=="Owner Model 70 Model 7"
    assert product_photo_label("Model 7","7")=="Model 7"
    assert 'alt="Owner Model 7"' in generated and "Model 7 Model 7" not in generated
    models={"501":"091","502":"092","507":"093","509":"094","510":"095","5247":"096","5248":"096"}
    def fixture(model, slide, label):
        return f'<a class="kreat-collections__item" href="/products/{model}/"><span class="kreat-collections__photo"><img src="/media/ppt/slide-{slide}.webp" alt="{label}" loading="lazy"></span></a>'
    for model, slide in models.items():
        clean="Plastic Protein Shaker Bottle Model "+model
        bad=clean+" Model "+model
        old=fixture(model,slide,bad)
        result=render_home(old,"/")
        assert f'alt="{clean}"' in result and f'alt="{bad}"' not in result
        assert result==render_home(result,"/")
        assert render_home(old,"/contact/")==old
        for other in (fixture(model,slide,"Owner caption Model "+model),fixture(model,"999",bad),fixture("999",slide,bad)):
            assert re.search(r'alt="[^"]*"',other)[0] in render_home(other,"/")
        state={"mediaAlts":[{"path":"/media/ppt/slide-"+slide+".webp","translations":{"en":"Owner-approved shaker photo"}}]}
        assert 'alt="Owner-approved shaker photo"' in apply_media_alts(result,state,"en")
    # Original 2026-12-09 static release: 7 exact legacy captions on each localized homepage.
    import hashlib, json
    from home_variant_badges import repair_localized_home_photo_labels
    data_dir=Path(__file__).resolve().parents[1]/"data"
    signatures=json.loads((data_dir/"home-shaker-photo-alt-signatures.json").read_text(encoding="utf-8"))
    expected_hashes={'es': 'ca46ac7d11426048b6c7347f94831a1dbfd0671a215e8329a54c4dafaf77511e', 'pt': '15746393d5233fa2ef0237e621d4d3aeeeab679f8f6ae1564e12ca5f243ab84e', 'ru': '887c289cbc76dd28110ae32d1981abf94a4e9ed928d6d461e5bf089401de83a7', 'tr': '0cd789c1f3b13c994568853f1caada28316a5eb4e34b2423977b8f9fdf798f44'}
    for loc,digest in expected_hashes.items():
        cases=signatures[loc]["legacy"]
        assert set(cases)==set(models)
        assert hashlib.sha256(json.dumps(sorted(cases.items()),ensure_ascii=False,separators=(",",":")).encode()).hexdigest()==digest
        for model,old in cases.items():
            slide=models[model]
            good=signatures[loc]["label"].format(model=model)
            assert old.count(model)==2 and good.count(model)==1
            # Both the D1 source path and the approved published HD alias are valid.
            raw=fixture(model,slide,old)
            source_src="/media/ppt/slide-"+slide+".webp"
            public_src="/assets/sku-hd/slide-"+slide+"-gpt-reviewed-20261013.webp"
            for src in (source_src,public_src):
                for locale_prefix in ("","/"+loc):
                    original=raw.replace(source_src,src).replace('href="/products/',f'href="{locale_prefix}/products/')
                    fixed=repair_localized_home_photo_labels(original,loc)
                    assert fixed==original.replace('alt="'+old+'"','alt="'+good+'"')
                    assert repair_localized_home_photo_labels(fixed,loc)==fixed
                    for changed in (original.replace(src,"/media/shared/owner.webp"),original.replace(old,"Owner "+old),
                                    original.replace("/products/"+model+"/","/products/000/"),
                                    original.replace('class="kreat-collections__item"','class="owner-card"')):
                        assert repair_localized_home_photo_labels(changed,loc)==changed
                    state={"mediaAlts":[{"path":source_src,"translations":{"en":"Owner-approved English",loc:"Owner-approved "+loc}}]}
                    if src==source_src: assert 'alt="Owner-approved '+loc+'"' in apply_media_alts(fixed,state,loc)
            mismatched=raw.replace('href="/products/','href="/'+("ru" if loc!="ru" else "tr")+'/products/')
            assert repair_localized_home_photo_labels(mismatched,loc)==mismatched
            routed,_=apply_home_route(raw,'<script type="application/json" id="xuyi-home-banners"></script>',data={"languages":{"languages":[{"code":code,"enabled":True,"publishReady":True} for code in TRANSPARENT]}},locale=loc,routes_by_locale={loc:set()},context=None)
            assert 'alt="'+good+'"' in routed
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
