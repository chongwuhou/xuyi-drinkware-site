"""Offline integration: keep an editor's contextual Blog hero ALT for the same asset."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from blog_media_source import blog_cover_from_cms_source
from media_alt_render import apply_media_alts

path = "/media/blog/approved-cover.webp"
other = "/media/blog/other-cover.webp"
route = "/blog/sample-guide/"
source = {"slug":"sample-guide", "title":"English title", "cover":path, "coverAlt":"English description of the approved asset"}

def hero(src, alt, addition=""):
    return '<div class="blog-detail__cover"><img loading="eager" src="' + src + '"' + addition + alt + '></div>'

contextual = {
    "es":"Dos botellas &amp; una caja.",
    "pt":"Duas garrafas na caixa.",
    "ru":"Бутылки рядом с коробкой.",
    "tr":"Kutunun yanında iki şişe.",
}
for locale, label in contextual.items():
    owner = hero(path, ' alt="' + label + '"', ' data-alt="editor metadata"')
    assert blog_cover_from_cms_source(owner, route, locale, source) == owner, (locale, "owner ALT overwritten")
    # Unknown editorial copy, a deliberate empty ALT, and missing ALT must not be
    # replaced with a guessed translation merely because no media-library row exists.
    for alt in [' alt="SKU OK"', ' alt=""', '']:
        custom = hero(path, alt)
        assert blog_cover_from_cms_source(custom, route, locale, source) == custom

    changed = hero(other, ' alt="Describes only the old image."')
    intermediate = blog_cover_from_cms_source(changed, route, locale, source)
    assert other not in intermediate and "Describes only the old image" not in intermediate
    assert source["coverAlt"] in intermediate, "do not assign the old context to a changed picture"

    row = {"path":path,"translations":{"en":"Approved original",locale:"Approved media text for " + locale}}
    explicit = {"mediaAlts":[row]}
    # Same final media-override pass as scripts/locale_route_document.py.
    assert 'alt="Approved media text for ' + locale + '"' in apply_media_alts(intermediate,explicit,locale)
    basic = hero(path, ' alt="' + label + '"')
    assert 'alt="Approved media text for ' + locale + '"' in apply_media_alts(
        blog_cover_from_cms_source(basic,route,locale,source), explicit,locale)
    assert apply_media_alts(basic, {"mediaAlts":[{"path":path,"translations":{"en":"English only"}}]}, locale) == basic
    assert apply_media_alts(basic, {"mediaAlts":[{"path":other,"translations":{"en":"English",locale:"Unrelated"}}]}, locale) == basic
# This one handover cover was visually inspected. Only its confirmed source
# fallback is eligible, for this exact article, same asset, and language.
handover = "/blog/how-can-distributors-build-a-water-bottle-supplier-handover-pack-for-repeat-orders/"
asset = "/media/blog/supplier-handover-pack-repeat-order.webp"
legacy = "Distributor and logistics coordinator reviewing water bottle cartons and supplier handover records"
record = {"cover":asset, "coverAlt":legacy}
known = {
    "es": "Dos personas revisan una botella y un documento junto a cajas etiquetadas en un almacén.",
    "pt": "Duas pessoas conferem uma garrafa e um documento ao lado de caixas etiquetadas em um armazém.",
    "ru": "Два человека сверяют бутылку с документом рядом с промаркированными коробками на складе.",
    "tr": "Depoda etiketli kolilerin yanında iki kişi bir su şişesini ve belgeyi inceliyor."
}
for loc, expected in known.items():
    baseline = hero(asset, ' alt="' + legacy + '"')
    corrected = blog_cover_from_cms_source(baseline,handover,loc,record)
    assert ('alt="' + expected + '"') in corrected and legacy not in corrected, loc
    assert blog_cover_from_cms_source(corrected,handover,loc,record) == corrected
    assert blog_cover_from_cms_source(baseline,route,loc,record) == baseline, "same picture on another page"
    assert blog_cover_from_cms_source(baseline,handover,'en',record) == baseline
    off_asset = hero(other, ' alt="' + legacy + '"')
    assert blog_cover_from_cms_source(off_asset,handover,loc,{"cover":other,"coverAlt":legacy}) == off_asset
    for keep in ["", "Written by owner", legacy+".", legacy+" ", contextual[loc]]:
        authored = hero(asset, ' alt="' + keep + '"')
        assert blog_cover_from_cms_source(authored,handover,loc,record) == authored, loc
    state = {"mediaAlts":[{"path":asset,"translations":{"en":"Approved English",loc:"Owner-reviewed media ALT"}}]}
    assert 'alt="Owner-reviewed media ALT"' in apply_media_alts(corrected,state,loc)

print("XUYI_LOCALIZED_BLOG_HERO_OWNER_ALT_PASSED")
