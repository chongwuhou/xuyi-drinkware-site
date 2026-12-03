"""Small five-language material block, sourced from the actual SKU catalog.

No backend fields, prices, heat limits, food-contact or BPA certifications are
inferred. A combined PC+PP+ABS material list is NOT a bill of materials.
"""
import html
import re
from urllib.parse import quote
from product_factual_sections import material_annotation, PEERS, FOCUS, MATERIAL_VARIATION, facts as sku_facts

GUIDE="/blog/plastic-bottle-material-selection/"
TEXT={
 "en":("MATERIALS & PERFORMANCE","Materials and practical use",
 "Catalog-listed materials","Listed polymers do not identify which material forms the bottle body, lid or seal.",
 "Material characteristics to discuss","General resin-family characteristics, not verified performance claims for this finished bottle.",
 "Component and safety checks","Confirm body, lid and gasket materials; BPA-free status, temperature limits, dishwasher suitability and destination-market food-contact documents for the exact SKU.",
 "Request materials & samples","Material comparison guide"),
 "es":("MATERIALES Y RENDIMIENTO","Materiales y uso práctico",
 "Materiales del catálogo","La lista no identifica el material del cuerpo, la tapa o la junta.",
 "Propiedades de materiales a consultar","Características generales de las resinas; no son prestaciones verificadas de esta botella.",
 "Componentes y seguridad","Confirme cuerpo, tapa y junta; ausencia de BPA, límites térmicos, lavavajillas y documentos de contacto alimentario del modelo exacto.",
 "Consultar materiales y muestras","Guía comparativa de materiales"),
 "pt":("MATERIAIS E DESEMPENHO","Materiais e uso prático",
 "Materiais do catálogo","A lista não identifica o material do corpo, da tampa ou da vedação.",
 "Características dos materiais","Características gerais das resinas; não são desempenho verificado desta garrafa.",
 "Componentes e segurança","Confirme corpo, tampa e vedação; estado livre de BPA, limites térmicos, lavagem na máquina e documentos de contacto alimentar do modelo exato.",
 "Consultar materiais e amostras","Guia de comparação de materiais"),
 "ru":("МАТЕРИАЛЫ И СВОЙСТВА","Материалы и применение",
 "Материалы по каталогу","Общий список материалов не показывает состав корпуса, крышки и уплотнителя.",
 "Особенности материалов","Общие свойства полимеров, а не подтверждённые характеристики готовой бутылки.",
 "Состав и безопасность","Уточните материалы корпуса, крышки и уплотнителя, отсутствие BPA, температуру, посудомоечную машину и документы для пищевого контакта именно этой модели.",
 "Запросить материалы и образцы","Сравнение материалов"),
 "tr":("MALZEMELER VE PERFORMANS","Malzemeler ve kullanım",
 "Katalog malzemeleri","Birleşik liste gövdenin, kapağın veya contanın malzemesini belirtmez.",
 "Malzeme özellikleri","Genel polimer özellikleridir; bu şişenin doğrulanmış performansı değildir.",
 "Bileşenler ve güvenlik","Bu model için gövde, kapak ve contayı; BPA durumunu, sıcaklık sınırını, bulaşık makinesini ve gıda temas belgelerini doğrulayın.",
 "Malzeme ve numune iste","Malzeme karşılaştırma rehberi")
}
TRAITS={
 "PC":{
  "en":"PC: often chosen for clarity and toughness; check BPA-related resin chemistry.",
  "es":"PC: transparencia y tenacidad; compruebe la composición relacionada con BPA.",
  "pt":"PC: transparência e resistência; confirme a composição relacionada com BPA.",
  "ru":"PC: прозрачность и прочность; уточните состав с учётом BPA.",
  "tr":"PC: şeffaflık ve tokluk; BPA ile ilgili reçine bileşimini kontrol edin."},
 "PP":{
  "en":"PP: a lightweight polyolefin; grade and component use must be confirmed.",
  "es":"PP: poliolefina ligera; confirme el grado y la pieza.",
  "pt":"PP: poliolefina leve; confirme o grau e a peça.",
  "ru":"PP: лёгкий полиолефин; уточните марку и применяемую деталь.",
  "tr":"PP: hafif poliolefin; reçine sınıfını ve kullanıldığı parçayı doğrulayın."},
 "ABS":{
  "en":"ABS: often used for rigid molded parts; do not assume food-contact suitability.",
  "es":"ABS: habitual en piezas rígidas; no presuponga aptitud alimentaria.",
  "pt":"ABS: comum em peças rígidas; não presuma aptidão alimentar.",
  "ru":"ABS: для жёстких деталей; пригодность для пищевого контакта не подразумевается.",
  "tr":"ABS: sert kalıplanmış parçalar için; gıda temas uygunluğunu varsaymayın."},
 "PE":{
  "en":"PE: a polyolefin family whose flexibility and use depend on grade.",
  "es":"PE: poliolefina con propiedades según el grado.",
  "pt":"PE: poliolefina com propriedades conforme o grau.",
  "ru":"PE: свойства полиолефина зависят от марки.",
  "tr":"PE: özellikleri reçine sınıfına bağlı poliolefin."},
 "silicone":{
  "en":"Silicone: may be used in flexible parts; verify the actual component.",
  "es":"Silicona: posible material flexible; confirme la pieza real.",
  "pt":"Silicone: possível material flexível; confirme a peça.",
  "ru":"Силикон: для гибких деталей; уточните компонент.",
  "tr":"Silikon: esnek parçalarda kullanılabilir; bileşeni doğrulayın."},
 "PETG":{
  "en":"PETG: clear copolyester; verify grade-specific temperature limits.",
  "es":"PETG: copoliéster transparente; confirme límites térmicos del grado.",
  "pt":"PETG: copoliéster transparente; confirme os limites térmicos do grau.",
  "ru":"PETG: прозрачный сополиэфир; уточните температурный предел марки.",
  "tr":"PETG: şeffaf kopolyester; re…25965 tokens truncated… model {model}. Confirm titanium grade, lid, finish and thermal tests; ask about OEM branding.",
          "es":f"Fabricante B2B mayorista de vasos de titanio. {volume}; modelo {model}. Confirme grado, tapa y pruebas térmicas; consulte marca OEM.",
          "pt":f"Fabricante B2B de copos de titânio para atacado. {volume}; modelo {model}. Confirme grau, tampa e testes térmicos; consulte marca OEM.",
          "ru":f"Производитель титановых термокружек для оптовых B2B-поставок. {volume}; модель {model}. Уточните марку, крышку и испытания; запросите OEM.",
          "tr":f"B2B toptan titanyum bardak üreticisi. {volume}; model {model}. Titanyum kalitesini, kapağı ve testleri doğrulayın; OEM markalamayı sorun.",
        }
    elif category=="Two-Way Drinking Cups":
        angle=_two_way_seo_kind(locale,row)
        templates={
          "en":f"Wholesale {angle.lower()} manufacturer for B2B buyers. {volume}; model {model}. Confirm body, lid and seal materials; ask about OEM logo and bulk packing.",
          "es":f"Fabricante B2B mayorista de {angle.lower()}. {volume}; modelo {model}. Confirme cuerpo, tapa y junta; consulte logotipo OEM y embalaje.",
          "pt":f"Fabricante B2B de {angle.lower()} para atacado. {volume}; modelo {model}. Confirme corpo, tampa e vedação; consulte logotipo OEM e embalagem.",
          "ru":f"Оптовый B2B-производитель: {angle.lower()}. {volume}; модель {model}. Уточните материалы корпуса и крышки, уплотнение и OEM-логотип.",
          "tr":f"B2B toptan {angle.lower()} üreticisi. {volume}; model {model}. Gövde, kapak ve conta malzemelerini doğrulayın; OEM logo ve koli seçeneklerini sorun.",
        }
    else:
        templates={
          "en":f"Wholesale {kind.lower()} manufacturer for B2B buyers. {volume}; model {model}. Ask about OEM logo, custom plastic materials, colors and bulk packing; confirm resin by SKU.",
          "es":f"Fabricante de {kind.lower()} para mayoristas B2B. {volume}; modelo {model}. Consulte plástico a medida, logo OEM, colores y embalaje; confirme resina por SKU.",
          "pt":f"Fabricante de {kind.lower()} para atacado B2B. {volume}; modelo {model}. Consulte plástico sob medida, logo OEM, cores e embalagem; confirme resina por SKU.",
          "ru":f"Производитель {kind.lower()} для оптовых B2B-поставок. {volume}; модель {model}. Уточните полимеры, OEM-логотип, цвета и упаковку по SKU.",
          "tr":f"B2B toptan {kind.lower()} üreticisi. {volume}; model {model}. Özel plastik, OEM logo, renk ve koli seçeneklerini sorun; reçineyi SKU bazında doğrulayın.",
        }
    result=templates[locale]
    if material and category not in {"Titanium Vacuum Cups","Two-Way Drinking Cups"}:
        # The exact component list remains visible on-page; metadata only adds
        # the verified short resin codes when they fit naturally.
        result=result.replace("Ask about OEM logo",f"Listed {material}; ask about OEM logo") if locale=="en" else result
    if len(result)>180:
        # Shorten only the buyer-language lead; preserve model and mL/oz facts.
        buyer_kind=_two_way_seo_kind(locale,row) if category=="Two-Way Drinking Cups" else kind
        result={
          "en":f"B2B wholesale {buyer_kind.lower()} OEM factory. {volume}; model {model}. Ask about custom materials, logo and bulk packing; confirm components by SKU.",
          "es":f"Fabricante B2B OEM de {buyer_kind.lower()}. {volume}; modelo {model}. Consulte material, logo y embalaje; confirme piezas por SKU.",
          "pt":f"Fabricante B2B OEM de {buyer_kind.lower()} para atacado. {volume}; modelo {model}. Consulte materiais, logo e embalagem; confirme componentes por SKU.",
          "ru":f"Оптовый B2B OEM-производитель: {buyer_kind.lower()}. {volume}; модель {model}. Уточните материалы, логотип и упаковку по SKU.",
          "tr":f"B2B {buyer_kind.lower()} için OEM toptan üretici. {volume}; model {model}. Malzeme, logo ve koli seçeneklerini SKU bazında doğrulayın.",
        }[locale]
    assert len(result)<=180,(locale,row.get("slug"),len(result),result)
    return result

def new_seo(locale,row,numbers):
    kind=_seo_kind(locale,row)
    model=_short_model(row,locale)
    volume=_title_volume(numbers[:1],locale)
    material=title_material(locale,row)
    base_kind=_two_way_seo_kind(locale,row) if row.get("category")=="Two-Way Drinking Cups" else TITLE_KIND[locale].get(row.get("category",""),kind)
    color=verified_source_color_term(locale,row)
    color_kind=base_kind
    if color and color.casefold() not in base_kind.casefold():
        color_kind=color+" "+base_kind
    # Keep OEM in every candidate; use the source-confirmed color only when
    # the 60-character title limit permits it. The H1 retains the full facts.
    options=[
        f"{volume} {material+' ' if material else ''}{color_kind} OEM {model} | XUYI",
        f"{volume} {color_kind} OEM {model} | XUYI",
        f"{volume} {material+' ' if material else ''}{base_kind} OEM {model} | XUYI",
        f"{volume} {base_kind} OEM {model} | XUYI",
        f"{volume} {model} OEM | XUYI",
    ]
    title=next((candidate for candidate in options if len(candidate)<=60),None)
    if title is None:
        first=seo_title_volume((numbers[0],),locale)
        title=f"{first} {model} OEM | XUYI"
    assert len(title)<=60,(locale,row.get("slug"),title)
    return title,_description(locale,row,numbers)

def new_seo_without_capacity(locale,row):
    kind=_seo_kind(locale,row)
    model=_short_model(row,locale)
    material=title_material(locale,row)
    base_kind=_two_way_seo_kind(locale,row) if row.get("category")=="Two-Way Drinking Cups" else TITLE_KIND[locale].get(row.get("category",""),kind)
    color=verified_source_color_term(locale,row)
    color_kind=base_kind
    if color and color.casefold() not in base_kind.casefold():
        color_kind=color+" "+base_kind
    options=[
        f"{material+' ' if material else ''}{color_kind} OEM {model} | XUYI",
        f"{color_kind} OEM {model} | XUYI",
        f"{material+' ' if material else ''}{base_kind} OEM {model} | XUYI",
        f"{base_kind} OEM {model} | XUYI",
        f"{model} OEM drinkware | XUYI",
    ]
    title=next((candidate for candidate in options if len(candidate)<=60),options[-1])
    desc=_description(locale,row,())
    assert len(title)<=60 and len(desc)<=180,(locale,row.get("slug"),title,desc)
    return title,desc

def social_meta(head,key,previous,replacement,kind="property"):
    pattern=r'(<meta '+kind+'="'+re.escape(key)+r'" content=")([^"]*)(")'
    def change(m):
        val=unescape(m.group(2))
        return m.group(1)+(escape(replacement,quote=True) if val==previous else m.group(2))+m.group(3)
    return re.sub(pattern,change,head,count=1)

def seo_head(head,locale,row,numbers,owner_override=None):
    allow_title=source_field_allowed(locale,row,"title",owner_override)
    allow_desc=source_field_allowed(locale,row,"description",owner_override)
    if not (allow_title or allow_desc):return head,False
    old=re.search(r"<title>([^<]*)</title>",head,re.S)
    desc=re.search(r'<meta name="description" content="([^"]*)"',head)
    if not old or not desc:return head,False
    current_title=unescape(old.group(1));current_desc=unescape(desc.group(1))
    suggested_title,suggested_desc=new_seo(locale,row,numbers)
    changed=False
    if allow_title:
        head=social_meta(head,"og:title",current_title,suggested_title)
        head=head[:old.start(1)]+escape(suggested_title)+head[old.end(1):]
        changed=changed or current_title!=suggested_title
    if allow_desc:
        head=social_meta(head,"og:description",current_desc,suggested_desc)
        desc=re.search(r'<meta name="description" content="([^"]*)"',head)
        head=head[:desc.start(1)]+escape(suggested_desc,quote=True)+head[desc.end(1):]
        changed=changed or current_desc!=suggested_desc
    return head,changed

def seo_head_without_capacity(head,locale,row,owner_override=None):
    allow_title=source_field_allowed(locale,row,"title",owner_override)
    allow_desc=source_field_allowed(locale,row,"description",owner_override)
    if not (allow_title or allow_desc):return head,False
    old=re.search(r"<title>([^<]*)</title>",head,re.S)
    desc=re.search(r'<meta name="description" content="([^"]*)"',head)
    if not old or not desc:return head,False
    current_title=unescape(old.group(1));current_desc=unescape(desc.group(1))
    suggested_title,suggested_desc=new_seo_without_capacity(locale,row)
    changed=False
    if allow_title:
        head=social_meta(head,"og:title",current_title,suggested_title)
        head=head[:old.start(1)]+escape(suggested_title)+head[old.end(1):]
        changed=changed or current_title!=suggested_title
    if allow_desc:
        head=social_meta(head,"og:description",current_desc,suggested_desc)
        desc=re.search(r'<meta name="description" content="([^"]*)"',head)
        head=head[:desc.start(1)]+escape(suggested_desc,quote=True)+head[desc.end(1):]
        changed=changed or current_desc!=suggested_desc
    return head,changed

def product_h1_text(locale,row):
    category=row.get("category","")
    kind=_seo_kind(locale,row)
    color=verified_source_color_term(locale,row)
    if color and color.casefold() not in kind.casefold():
        kind=color+" "+kind
    model=slug_label(row,locale)
    material=verified_source_material(row)
    if not material and category in PLASTIC_CATEGORIES:material=CUSTOM_PLASTIC_H1[locale]
    if category=="Titanium Vacuum Cups":material=""
    numbers=catalog_volume_numbers(row)
    volume=volume_terms(numbers,locale) if numbers else ""
    if category=="Two-Way Drinking Cups":
        # Reuse the exact per-SKU feature/size angle shown on the category card.
        # This keeps the H1 distinct without inventing colors or materials.
        from factory_catalog_locales import _card_title
        card_title=_card_title(row,locale)
        variant,buyer=card_title.split(" | ",1)
        if volume and variant.startswith(volume+" "):
            variant=variant[len(volume)+1:]
        if color and color.casefold() not in variant.casefold():
            variant=color+" "+variant
        if locale=="en":
            lead="Wholesale B2B "+(material+" " if material else "")+variant+" Manufacturer — Model "+model
        elif locale=="es":
            lead="Fabricante B2B mayorista de "+(material+" " if material else "")+variant+" — Modelo "+model
        elif locale=="pt":
            lead="Fabricante B2B de "+(material+" " if material else "")+variant+" para atacado — Modelo "+model
        elif locale=="ru":
            lead="Оптовый B2B-производитель "+(material+" " if material else "")+variant+" — модель "+model
        else:
            lead="Toptan B2B "+(material+" " if material else "")+variant+" üreticisi — Model "+model
        suffix={"en":" · custom material options","es":" · materiales a medida",
                "pt":" · materiais sob medida","ru":" · материалы на заказ",
                "tr":" · özel malzeme seçenekleri"}[locale]
        return lead+(" | "+volume if volume else "")+suffix+" | "+buyer
    if locale=="en":
        lead="Wholesale B2B "+(material+" " if material else "")+kind+" Manufacturer — Model "+model
    elif locale=="es":
        lead="Fabricante B2B mayorista de "+(material+" " if material else "")+kind+" — Modelo "+model
    elif locale=="pt":
        lead="Fabricante B2B de "+(material+" " if material else "")+kind+" para atacado — Modelo "+model
    elif locale=="ru":
        lead="Оптовый B2B-производитель "+(material+" " if material else "")+kind+" — модель "+model
    else:
        lead="Toptan B2B "+(material+" " if material else "")+kind+" üreticisi — Model "+model
    return lead+(" | "+volume if volume else "")
