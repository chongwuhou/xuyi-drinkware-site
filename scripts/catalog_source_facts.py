"""Source-confirmed catalog facts used by product SEO and cards."""
from __future__ import annotations
import re
from scripts.catalog_capacity import current_baseline
from scripts.cms_seo_curation_guard import current_field

def source_field_allowed(locale,row,field,data=None):
    """Allow source SEO when a D1 field is absent or still matches its owner baseline."""
    route="/products/"+str(row.get("slug") or "")+"/"
    value=current_field(locale,route,field,data)
    if not isinstance(value,str) or not value.strip():return True
    try:
        from scripts.cms_seo_curation_guard import may_curate
        return may_curate(locale,route,field,data)
    except (ImportError,KeyError,TypeError):
        return current_baseline(locale,row,data)

def verified_source_material(row):
    """Catalog/CMS component list, not an inferred single body resin."""
    raw=str(row.get("material") or "").strip()
    parts=[piece.strip().upper() for piece in raw.replace("/","+").split("+")]
    permitted={"PC","PP","ABS","PE","PETG","TRITAN"}
    if not parts or len(parts)>3 or any(part not in permitted for part in parts):
        return ""
    return "/".join(dict.fromkeys(parts))

_COLOR_TERMS = {
    "en": {"multi":"Multi-Color","gradient":"Gradient","light_blue":"Light Blue","blue":"Blue","black":"Black","white":"White","brown":"Brown","green":"Green","purple":"Purple","pink":"Pink","yellow":"Yellow","red":"Red","transparent":"Transparent","gray":"Gray"},
    "es": {"multi":"Multicolor","gradient":"Degradado","light_blue":"Azul claro","blue":"Azul","black":"Negro","white":"Blanco","brown":"Marrón","green":"Verde","purple":"Morado","pink":"Rosa","yellow":"Amarillo","red":"Rojo","transparent":"Transparente","gray":"Gris"},
    "pt": {"multi":"Multicolor","gradient":"Degradê","light_blue":"Azul-claro","blue":"Azul","black":"Preto","white":"Branco","brown":"Marrom","green":"Verde","purple":"Roxo","pink":"Rosa","yellow":"Amarelo","red":"Vermelho","transparent":"Transparente","gray":"Cinza"},
    "ru": {"multi":"Разноцветный","gradient":"Градиентный","light_blue":"Светло-синий","blue":"Синий","black":"Чёрный","white":"Белый","brown":"Коричневый","green":"Зелёный","purple":"Фиолетовый","pink":"Розовый","yellow":"Жёлтый","red":"Красный","transparent":"Прозрачный","gray":"Серый"},
    "tr": {"multi":"Çok Renkli","gradient":"Degrade","light_blue":"Açık Mavi","blue":"Mavi","black":"Siyah","white":"Beyaz","brown":"Kahverengi","green":"Yeşil","purple":"Mor","pink":"Pembe","yellow":"Sarı","red":"Kırmızı","transparent":"Şeffaf","gray":"Gri"},
}
_COLOR_TOKENS = (
    ("light blue","light_blue"),("浅蓝","light_blue"),
    ("gradient","gradient"),("渐变","gradient"),
    ("transparent","transparent"),("clear","transparent"),("透明","transparent"),
    ("blue","blue"),("蓝","blue"),("black","black"),("黑","black"),
    ("white","white"),("白","white"),("brown","brown"),("棕","brown"),
    ("green","green"),("绿","green"),("purple","purple"),("紫","purple"),
    ("pink","pink"),("粉","pink"),("yellow","yellow"),("黄","yellow"),
    ("red","red"),("红","red"),("gray","gray"),("grey","gray"),("灰","gray"),
)


def verified_source_color_term(locale,row):
    """Return one concise, source-confirmed color modifier; never infer missing colors."""
    raw=row.get("colors")
    if isinstance(raw,(list,tuple,set)):
        raw=" / ".join(str(value) for value in raw)
    text=str(raw or "").strip()
    if not text or re.search(r"not specified|not provided|unknown|tbd|to be confirmed|confirm|unspecified|待确认|待核对|未注明|未指定",text,re.I):
        return ""
    lowered=text.casefold()
    found=[]
    for token,key in _COLOR_TOKENS:
        matched=(token in text) if any(ord(char)>127 for char in token) else bool(re.search(r"\b"+re.escape(token)+r"\b",lowered))
        if matched and key not in found:
            found.append(key)
    if "light_blue" in found and "blue" in found:
        found.remove("blue")
    if not found:
        return ""
    if "gradient" in found:
        key="gradient"
    elif len(found)>1:
        key="multi"
    else:
        key=found[0]
    return _COLOR_TERMS.get(locale,_COLOR_TERMS["en"]).get(key,"")
