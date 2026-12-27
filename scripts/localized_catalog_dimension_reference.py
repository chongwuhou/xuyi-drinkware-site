"""Align only five reviewed SKU/locale defaults with an independently matching, visible catalogue reference."""
from html import escape, unescape
import re

from product_content import _effective_variants
from product_editorial_openings import COPY as REVIEWED_INTROS

MODELS = {"501", "502", "507", "509", "510"}
# Existing labels and pending defaults are the exact public CMS template,
# not substitutes for owner-authored wording.
FIELDS = {
    "es": ("Modelo","Dimensiones del catálogo","Confirmar con ventas","Referencia de catálogo: {size}; confirme las medidas con la muestra antes de pedir."),
    "pt": ("Modelo","Dimensões do catálogo","Confirmar com vendas","Referência de catálogo: {size}; confirme as medidas na amostra antes do pedido."),
    "ru": ("Модель","Размеры каталога","Подтвердить в отделе продаж","Ориентир по каталогу: {size}; перед заказом сверьте размеры с образцом."),
    "tr": ("Model","Katalog Boyutlar","Satış departmanıyla onaylayın","Katalog referansı: {size}; siparişten önce ölçüleri numune üzerinden doğrulayın."),
}
SIZE = re.compile(r'(?<![\d.,])([0-9]{1,3}(?:[.,][0-9]{1,3})?)\s*[×*x]\s*([0-9]{1,3}(?:[.,][0-9]{1,3})?)\s*(?:cm|см)\b',re.I)
def numbers(match):
    return tuple(v.replace(",",".") for v in match.groups())

def project_dimension_reference(body, route, locale, product):
    model=str(product.get("model") or "")
    if model not in MODELS or route!="/products/"+model+"/" or str(product.get("slug"))!=model or locale not in FIELDS:
        return body
    # Real current effective SKU rows only; reject missing units, conflicting
    # owner/model/variant fields, unknown values or unsupported shapes.
    raw={str(v.get("dimensions") or "").strip() for v in _effective_variants(product)}
    if product.get("dimensions"):
        raw.add(str(product["dimensions"]).strip())
    if len(raw)!=1:
        return body
    value=SIZE.fullmatch(raw.pop())
    if not value: return body
    # Only accept independent facts already reported by THIS SKU's visible buyer
    # intro, not generic capsule text, another model's example, attributes or code.
    intro_tag='<p class="copy-muted product-buyer-intro" data-pilot-intro="'+model+'">'
    intros=re.findall(re.escape(intro_tag)+r"([^<>]*)</p>",body)
    if len(intros)!=1:
        return body
    intro=unescape(intros[0])
    if intro != REVIEWED_INTROS.get(model,{}).get(locale):
        return body
    match=SIZE.search(intro)
    if not match or numbers(match)!=numbers(value):
        return body
    mentioned=set(re.findall(r'(?<!\d)(?:501|502|507|509|510|5247|5248)(?!\d)',intro[:match.start()]))
    if mentioned!={model}:
        return body
    if body.count('<table class="spec">')!=1:
        return body
    start=body.index('<table class="spec">')
    stop=body.find('</table>',start)
    if stop<0: return body
    table=body[start:stop]
    identity,label,pending,pattern=FIELDS[locale]
    def row(a,b):
        return '<tr><th scope="row">'+escape(a)+'</th><td>'+escape(b)+'</td></tr>'
    old=row(label,pending)
    if table.count(old)!=1 or table.count(row(identity,model))!=1:
        return body
    rendered=pattern.format(size=match.group(0))  # user's locale, unit and punctuation
    return body[:start]+table.replace(old,row(label,rendered),1)+body[stop:]

