"""Product title, description, H1 and metadata rendering rules."""
from __future__ import annotations
from html import escape, unescape
import re
from scripts.catalog_capacity import *
from scripts.catalog_source_facts import *

def pre_render_verified_meta(page,locale,row,owner_override=None):
    """Run BEFORE writing a CMS-reviewed template page; no dist HTML edit."""
    volumes=catalog_volume_numbers(row)
    if "</head>" not in page:return page
    head,body=page.split("</head>",1)
    if volumes:
        head,_=seo_head(head,locale,row,volumes,owner_override)
    else:
        # The prior postrender summary pass used to replace 2506's meta
        # description AFTER D1/source rendering. Move that fallback here so
        # a CMS SEO owner cannot be overwritten by later release steps.
        head,_=seo_head_without_capacity(head,locale,row,owner_override)
    return head+"</head>"+body

def seo_title_volume(numbers,locale):
    """The same reviewed ml/approximate-oz sizes as the visible H1, condensed
    for search-title width. For dual-size shakers pair both size classes in
    order, never imply an exact milliliter-to-fluid-ounce conversion.
    """
    if len(numbers)==1:
        return volume_terms(numbers,locale)
    ml="/".join(format_ml(n) for n in numbers)
    oz="/".join(oz_number(n) for n in numbers)
    approximate=any(market_record(n)["kind"]=="approx" for n in numbers)
    if approximate:
        qualifier={
            "en":f"approx. {oz} oz","es":f"aprox. {oz} oz",
            "pt":f"aprox. {oz} oz","ru":f"около {oz} oz",
            "tr":f"yaklaşık {oz} oz"
        }[locale]
    else:
        qualifier={
            "en":f"{oz} oz class","es":f"clase {oz} oz",
            "pt":f"classe {oz} oz","ru":f"класс {oz} oz",
            "tr":f"{oz} oz sınıfı"
        }[locale]
    return f"{ml} ({qualifier})"

def _seo_kind(locale,row):
    category=row.get("category","")
    if (re.search(r"gradient|渐变",str(row.get("colors",""))+" "+str(row.get("name","")),re.I)
            and category=="Plastic Sports Water Bottles"):
        return {"en":"Gradient Sports Bottle","es":"Botella degradada","pt":"Garrafa degradê","ru":"Градиентная бутылка","tr":"Degrade spor şişesi"}[locale]
    return KIND[locale].get(category,{"en":"Drinkware","es":"Botella","pt":"Garrafa","ru":"Посуда","tr":"Matara"}[locale])

TITLE_KIND={
 "en":{"Plastic Sports Water Bottles":"Sports Bottle","Kids Plastic Water Bottles":"Kids Bottle","Large Capacity Water Jugs":"Water Jug","Plastic Shaker Bottles":"Shaker","Spray Water Bottles":"Spray Bottle","Two-Way Drinking Cups":"Two-Way Cup","Titanium Vacuum Cups":"Titanium Cup"},
 "es":{"Plastic Sports Water Bottles":"Botella","Kids Plastic Water Bottles":"Botella infantil","Large Capacity Water Jugs":"Garrafa","Plastic Shaker Bottles":"Shaker","Spray Water Bottles":"Botella spray","Two-Way Drinking Cups":"Vaso doble","Titanium Vacuum Cups":"Vaso titanio"},
 "pt":{"Plastic Sports Water Bottles":"Garrafa","Kids Plastic Water Bottles":"Garrafa infantil","Large Capacity Water Jugs":"Garrafão","Plastic Shaker Bottles":"Coqueteleira","Spray Water Bottles":"Garrafa spray","Two-Way Drinking Cups":"Copo duplo","Titanium Vacuum Cups":"Copo titânio"},
 "ru":{"Plastic Sports Water Bottles":"Спортбутылка","Kids Plastic Water Bottles":"Детская бутылка","Large Capacity Water Jugs":"Большая бутылка","Plastic Shaker Bottles":"Шейкер","Spray Water Bottles":"Бутылка-распылитель","Two-Way Drinking Cups":"Кружка 2-в-1","Titanium Vacuum Cups":"Титановая кружка"},
 "tr":{"Plastic Sports Water Bottles":"Spor matara","Kids Plastic Water Bottles":"Çocuk matara","Large Capacity Water Jugs":"Büyük matara","Plastic Shaker Bottles":"Shaker","Spray Water Bottles":"Spreyli matara","Two-Way Drinking Cups":"Çift içimli bardak","Titanium Vacuum Cups":"Titanyum bardak"},
}
TWO_WAY_SEO_KIND={
 "en":("Dual-Mode Cup","Travel Cup","Seal-Design Cup","Daily-Use Cup","Dual-Drink Cup"),
 "es":("Vaso doble","Vaso de viaje","Vaso con sello","Vaso diario","Vaso de doble uso"),
 "pt":("Copo duplo","Copo de viagem","Copo com vedação","Copo diário","Copo de dupla função"),
 "ru":("Кружка 2-в-1","Дорожная кружка","Кружка с уплотнением","Повседневная кружка","Кружка с двумя режимами"),
 "tr":("Çift içimli bardak","Seyahat bardağı","Contalı bardak","Günlük bardak","İki içimli bardak"),
}

def _two_way_seo_kind(locale,row):
    model=str(row.get("factoryModel") or row.get("model") or row.get("slug") or "")
    match=re.search(r"(\d+)$",model)
    ordinal=int(match.group(1)) if match else 1
    options=TWO_WAY_SEO_KIND[locale]
    return options[(ordinal-1)%len(options)]

PLASTIC_CATEGORIES={"Plastic Sports Water Bottles","Kids Plastic Water Bottles","Large Capacity Water Jugs","Plastic Shaker Bottles","Spray Water Bottles"}
PLASTIC_LABEL={"en":"Plastic","es":"Plástico","pt":"Plástico","ru":"Пластик","tr":"Plastik"}
CUSTOM_PLASTIC_H1={"en":"Custom Plastic","es":"Plástico personalizable","pt":"Plástico personalizável","ru":"Пластик с индивидуальным подбором","tr":"Özelleştirilebilir plastik"}
TITANIUM_LABEL={"en":"Titanium","es":"Titanio","pt":"Titânio","ru":"Титан","tr":"Titanyum"}
CUSTOM_LABEL={"en":"Custom Material","es":"Material a medida","pt":"Material sob medida","ru":"Материалы на заказ","tr":"Özel malzeme"}

def title_material(locale,row):
    actual=verified_source_material(row)
    if actual:return actual
    category=row.get("category","")
    if category in PLASTIC_CATEGORIES:return PLASTIC_LABEL[locale]
    if category=="Titanium Vacuum Cups":return ""
    if category=="Two-Way Drinking Cups":return CUSTOM_LABEL[locale]
    return ""

def _title_volume(numbers,locale):
    if not numbers:return ""
    # Keep every exact mL value in H1/specs. The title uses the lead capacity
    # plus a variant count when multiple sizes would exceed search-title width.
    if len(numbers)==1:return seo_title_volume(numbers,locale)
    return seo_title_volume((numbers[0],),locale)+f" +{len(numbers)-1}"

def _short_model(row,locale):
    model=slug_label(row,locale)
    if "透明款" in str(row.get("model","")):
        numeric=re.match(r"^\d+",str(row.get("model","")))
        if numeric:
            suffix={"en":"Clear","es":"transp.","pt":"transp.","ru":"прозр.","tr":"Şeffaf"}[locale]
            return numeric.group(0)+" "+suffix
    return model

def _description(locale,row,numbers):
    kind=_seo_kind(locale,row)
    model=slug_label(row,locale)
    volume=(_title_volume(numbers,locale) if len(numbers)>1 else volume_terms(numbers,locale)) if numbers else {
        "en":"capacity to be confirmed","es":"capacidad por confirmar","pt":"capacidade a confirmar",
        "ru":"объём уточняется","tr":"kapasite doğrulanacak"}[locale]
    category=row.get("category","")
    material=verified_source_material(row)
    if category=="Titanium Vacuum Cups":
        templates={
          "en":f"Wholesale titanium cup manufacturer for B2B buyers. {volume}; model {model}. Confirm titanium grade, lid, finish and thermal tests; ask about OEM branding.",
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
