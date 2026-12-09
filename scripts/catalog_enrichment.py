"""Visible product/catalog enrichment performed before source rendering."""
from __future__ import annotations
from html import escape, unescape
import re
from scripts.catalog_capacity import *
from scripts.catalog_source_facts import verified_source_material
from scripts.catalog_seo import PLASTIC_CATEGORIES

def material_panel(locale,row):
    category=row.get("category","")
    if category in PLASTIC_CATEGORIES:
        heading={"en":"Custom Plastic Materials for OEM Orders","es":"Materiales plásticos a medida para pedidos OEM","pt":"Materiais plásticos sob medida para pedidos OEM","ru":"Индивидуальные полимерные материалы для OEM-заказов","tr":"OEM siparişleri için özel plastik malzemeler"}[locale]
        body={
          "en":"For plastic models, ask about custom PP, PC, PETG, Tritan, PE or ABS options. Confirm the resin grade and the body, lid and seal components for the exact SKU. BPA-free status and food-contact suitability require model-specific evidence; this is a customization inquiry, not a certification claim.",
          "es":"Para modelos de plástico, consulte opciones PP, PC, PETG, Tritan, PE o ABS a medida. Confirme la resina y los componentes del cuerpo, la tapa y la junta del SKU exacto. El estado sin BPA y la aptitud alimentaria requieren pruebas del modelo; es una consulta de personalización, no una certificación.",
          "pt":"Para modelos de plástico, consulte opções PP, PC, PETG, Tritan, PE ou ABS sob medida. Confirme a resina e os componentes do corpo, da tampa e da vedação do SKU exato. A condição sem BPA e a adequação alimentar exigem evidências do modelo; trata-se de consulta de personalização, não de certificação.",
          "ru":"Для пластиковых моделей можно запросить варианты PP, PC, PETG, Tritan, PE или ABS. Уточните марку полимера и материалы корпуса, крышки и уплотнителя конкретного SKU. Статус BPA-free и пригодность для пищевого контакта требуют документов модели; это запрос на индивидуализацию, а не заявление о сертификации.",
          "tr":"Plastik modeller için özel PP, PC, PETG, Tritan, PE veya ABS seçeneklerini sorun. Kesin SKU için reçine sınıfını ve gövde, kapak, conta bileşenlerini doğrulayın. BPA içermeme ve gıda temas uygunluğu modele özel belge gerektirir; bu bir özelleştirme talebidir, sertifika iddiası değildir.",
        }[locale]
    elif category=="Titanium Vacuum Cups":
        heading={"en":"Titanium Grade and Component Options","es":"Grado de titanio y opciones de componentes","pt":"Grau de titânio e opções de componentes","ru":"Марка титана и варианты компонентов","tr":"Titanyum kalitesi ve bileşen seçenekleri"}[locale]
        body={
          "en":"For titanium models, request the exact grade and composition, lid and seal materials, vacuum construction details, finish options and test documents for the selected SKU. Do not infer purity or thermal performance from a family image.",
          "es":"Para modelos de titanio, solicite el grado y la composición exactos, los materiales de la tapa y la junta, la estructura de vacío, los acabados y los ensayos del SKU elegido. No deduzca pureza ni rendimiento térmico de una imagen de familia.",
          "pt":"Para modelos de titânio, solicite o grau e a composição exatos, os materiais da tampa e da vedação, a estrutura a vácuo, os acabamentos e os testes do SKU escolhido. Não presuma pureza ou desempenho térmico por uma imagem de família.",
          "ru":"Для титановых моделей запросите точную марку и состав титана, материалы крышки и уплотнителя, вакуумную конструкцию, отделку и протоколы испытаний выбранного SKU. Не делайте выводы о чистоте или теплоизоляции по общему фото серии.",
          "tr":"Titanyum modellerde seçilen SKU için kesin kaliteyi ve bileşimi, kapak ve conta malzemelerini, vakum yapısını, yüzey seçeneklerini ve test belgelerini isteyin. Seri görselinden saflık veya ısıl performans çıkarmayın.",
        }[locale]
    else:
        heading={"en":"Custom Body, Lid and Component Options","es":"Opciones de cuerpo, tapa y componentes a medida","pt":"Opções de corpo, tampa e componentes sob medida","ru":"Индивидуальные варианты корпуса, крышки и компонентов","tr":"Özel gövde, kapak ve bileşen seçenekleri"}[locale]
        body={
          "en":"Confirm body, lid, drinking valve and seal materials for the exact model. Custom component or material options can be reviewed against the project, sample and destination-market requirements.",
          "es":"Confirme los materiales del cuerpo, la tapa, la válvula y la junta del modelo exacto. Las opciones personalizadas se revisan según el proyecto, la muestra y los requisitos del mercado de destino.",
          "pt":"Confirme os materiais do corpo, da tampa, da válvula e da vedação do modelo exato. As opções personalizadas são avaliadas conforme o projeto, a amostra e os requisitos do mercado de destino.",
          "ru":"Уточните материалы корпуса, крышки, питьевого клапана и уплотнителя конкретной модели. Индивидуальные варианты рассматриваются с учётом проекта, образца и требований рынка.",
          "tr":"Kesin modelin gövde, kapak, içme valfi ve conta malzemelerini doğrulayın. Özel bileşen veya malzeme seçenekleri proje, numune ve hedef pazar gereksinimlerine göre değerlendirilir.",
        }[locale]
    return '<aside class="product-custom-material-options" data-model="'+escape(str(row.get("model","")),quote=True)+'"><h2>'+escape(heading)+'</h2><p>'+escape(body)+'</p></aside>'

DISPUTED_CAPACITY_WARNING={
 "en":"The original catalog lists 60ml for model 2506; this unusual capacity needs factory confirmation before ordering. No overseas oz class is claimed.",
 "es":"El catálogo indica 60ml para 2506; confirme este dato inusual con fábrica antes del pedido. No se declara una clase oz.",
 "pt":"O catálogo indica 60ml para 2506; confirme este dado invulgar com a fábrica antes do pedido. Nenhuma classe oz é declarada.",
 "ru":"В каталоге для модели 2506 указано 60 мл. Просим подтвердить нестандартный объём на заводе; класс oz не заявлен.",
 "tr":"2506 modeli için katalogda 60ml yazıyor. Siparişten önce bu olağandışı hacmi fabrikayla doğrulayın; oz sınıfı belirtilmez.",
}

def capacity_summary(locale,row):
    numbers=catalog_volume_numbers(row)
    if numbers:
        label={"en":"Overseas retail size class","es":"Clase comercial aproximada","pt":"Classe comercial aproximada","ru":"Примерный торговый размер","tr":"Yaklaşık satış boyutu"}[locale]
        return ('<p class="product-capacity-summary" data-volume-us="verified"><strong>'+escape(label)+':</strong> '
            +escape(volume_terms(numbers,locale))+'<small class="product-capacity-disclaimer">'+escape(SIZE_NOTE[locale])+'</small></p>')
    if str(row.get("model"))=="2506":
        return '<p class="product-capacity-warning">'+escape(DISPUTED_CAPACITY_WARNING[locale])+'</p>'
    return ""

def source_body_enrichment(body,locale,row):
    """In-memory source renderer for visible capacity, material and gradient facts."""
    summary=capacity_summary(locale,row)
    if summary and ('class="product-capacity-summary"' not in body and 'class="product-capacity-warning"' not in body):
        if "</table>" in body:body=body.replace("</table>","</table>"+summary,1)
        else:body+=summary
    try:
        from scripts.verified_capacity_gradient_en import render_note
        note=render_note(row,locale)
    except (ImportError,AttributeError):
        note=""
    if note and 'class="product-gradient-finish"' not in body:
        if "</table>" in body:body=body.replace("</table>","</table>"+note,1)
        else:body+=note
    if 'class="product-custom-material-options"' not in body:
        body+=material_panel(locale,row)
    try:
        from scripts.model_catalog_buyer_comparison import render_for_product
        comparison=render_for_product(row,locale)
    except (ImportError,AttributeError):
        comparison=""
    if comparison and 'id="catalog-comparison"' not in body:
        body+=comparison
    elif comparison and body.count('id="catalog-comparison"') == 1 and comparison not in body:
        # Full historical source signature only; preserve independently authored
        # rows, text, attributes, choices of peers, and links byte-for-byte.
        prior = render_for_product(row,locale,prior=True)
        if prior and prior != comparison and prior in body:
            body = body.replace(prior, comparison, 1)
    return body

CARD_LINK=re.compile(r'(<a\b(?=[^>]*class="product-card\b)[^>]*\bhref="(?P<href>/(?:en/|es/|pt/|ru/|tr/)?products/[^"]+/)"[^>]*>)(?P<body>.*?)</a>',re.S)
def enrich_catalog_body(body,locale,rows):
    """Add capacity and procurement search terms before the source page is written."""
    iterable=rows.values() if isinstance(rows,dict) else rows
    by_slug={str(r.get("slug") or "").strip("/"):r for r in iterable if r.get("slug")}
    def card(match):
        href=match.group("href")
        slug=href.strip("/").split("/")[-1]
        row=by_slug.get(slug)
        if row is None:return match.group(0)
        outer=match.group(1);inner=match.group("body")
        numbers=catalog_volume_numbers(row)
        if numbers and row.get("category")!="Two-Way Drinking Cups" and 'class="product-card__capacity"' not in inner:
            badge='<span class="product-card__capacity">'+escape(volume_terms(numbers,locale))+'</span>'
            inner,n=re.subn(r'(</h3>)',lambda m:m.group(1)+badge,inner,count=1)
        find=re.search(r'\bdata-search="([^"]*)"',outer)
        material=verified_source_material(row)
        terms=volume_terms(numbers,locale) if numbers else str(row.get("capacity") or "")
        procurement={
          "en":"wholesale B2B OEM factory manufacturer custom plastic material options",
          "es":"mayorista B2B fabricante OEM fábrica materiales plásticos a medida",
          "pt":"atacado B2B fabricante OEM fábrica materiais plásticos sob medida",
          "ru":"оптом B2B OEM производитель завод индивидуальные полимерные материалы",
          "tr":"toptan B2B OEM üretici fabrika özel plastik malzeme seçenekleri",
        }[locale]
        add=" "+terms+" "+material+" "+procurement
        if find:
            existing=unescape(find.group(1))
            if procurement not in existing:
                outer=outer[:find.start(1)]+escape((existing+add).strip(),quote=True)+outer[find.end(1):]
        else:
            outer=outer[:-1]+' data-search="' + escape((terms+" "+material+" "+procurement).strip(),quote=True) + '">' 
        return outer+inner+"</a>"
    return CARD_LINK.sub(card,body)

def add_to_heading(heading,numbers,locale="en"):
    if not numbers:return heading
    body=heading;found=set()
    def add(match):
        size=float(match.group(1))
        if size not in numbers or size in found:return match.group(0)
        found.add(size)
        return format_ml(size)+" ("+format_oz(size,locale)+")"
    modified=re.sub(r"(?<!\d)(\d+(?:\.\d+)?)\s*(?:ml|мл)\b",add,body,flags=re.I)
    if found==set(numbers):return modified
    return modified+' <small class="volume-heading-extra">('+escape(volume_terms(numbers,locale))+')</small>'
