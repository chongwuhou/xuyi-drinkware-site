#!/usr/bin/env python3
"""Human-curated bilingual category snippets and contextual Blog links.

Build-only static changes: no fabricated model attributes, certification,
pricing, MOQ, reviews or changes to D1/CMS records.
"""
from pathlib import Path
import html
import json
import re
try:
    from scripts.cms_seo_curation_guard import may_curate
except ModuleNotFoundError:
    from cms_seo_curation_guard import may_curate

ROOT=Path(__file__).resolve().parent.parent
LOCALES=("en","es","pt","ru","tr")
DESCRIPTIONS={
 "collections/kids-water-bottles":{
 "en":"Explore XUYI plastic kids water bottles with different straw lids, handles and colors. Compare models and confirm samples, artwork and ordering details before buying.",
 "es":"Explore botellas infantiles de plástico XUYI con distintos tipos de pajita, asa y color. Compare modelos y consulte muestras, diseños y condiciones de pedido.",
 "pt":"Explore garrafas infantis de plástico XUYI com diferentes tampas, alças e cores. Compare modelos e consulte amostras, artes e condições de encomenda.",
 "ru":"Выберите детские пластиковые бутылки XUYI с разными трубочками, ручками и цветами. Сравните модели и уточните образцы, оформление и условия заказа.",
 "tr":"Farklı pipet kapakları, kulpları ve renkleriyle XUYI plastik çocuk şişelerini inceleyin. Modelleri karşılaştırın; numune ve sipariş ayrıntılarını sorun."},
 "collections/large-capacity-water-jugs":{
 "en":"Browse larger-capacity XUYI plastic water jugs for sports, travel and daily use. Compare capacities, handles and lids, then confirm the model and packing options.",
 "es":"Explore botellas de plástico XUYI de gran capacidad para deporte, viajes y uso diario. Compare volúmenes, asas y tapas antes de confirmar modelo y embalaje.",
 "pt":"Veja garrafas plásticas XUYI de grande capacidade para esporte, viagens e uso diário. Compare volumes, alças e tampas antes de confirmar modelo e embalagem.",
 "ru":"Выбирайте пластиковые бутылки XUYI большого объема для спорта, поездок и ежедневного использования. Сравните объем, ручки и крышки перед заказом.",
 "tr":"Spor, seyahat ve günlük kullanım için büyük hacimli XUYI plastik su şişelerini inceleyin. Hacim, kulp ve kapakları karşılaştırın."},
 "collections/plastic-shaker-bottles":{
 "en":"Compare XUYI plastic protein shaker bottles for fitness and sports nutrition. Review each model's lid, cup shape and components; ask about samples and branding options.",
 "es":"Compare vasos mezcladores de plástico XUYI para gimnasio y nutrición deportiva. Revise tapas, formas y componentes por modelo; consulte muestras y personalización.",
 "pt":"Compare copos shaker de plástico XUYI para academia e nutrição esportiva. Veja tampas, formatos e peças de cada modelo; consulte amostras e personalização.",
 "ru":"Сравните пластиковые шейкеры XUYI для фитнеса и спортивного питания. Проверьте крышки, форму и комплектацию моделей, запросите образцы и оформление.",
 "tr":"Fitness ve sporcu beslenmesi için XUYI plastik shaker modellerini karşılaştırın. Kapak, gövde ve parça seçeneklerini inceleyip numune bilgisi alın."}
}
BLOG_LINKS=json.loads((ROOT/"data/blog-buyer-pathways.json").read_text(encoding="utf8"))
WORDS={
 "en":("Continue your sourcing research","View this related product or buying guide"),
 "es":("Continúe su investigación de compras","Consulte esta guía o producto relacionado"),
 "pt":("Continue sua pesquisa de compras","Consulte este guia ou produto relacionado"),
 "ru":("Дополнительная информация для закупки","Изучите связанный товар или руководство"),
 "tr":("Tedarik araştırmanıza devam edin","İlgili ürünü veya satın alma rehberini inceleyin"),
}
TARGET_LABELS={
 "en":{
  "collections/sports-water-bottles":"Compare plastic sports water bottles",
  "collections/kids-water-bottles":"Browse children's bottle models",
  "capabilities/custom-water-bottle":"Review custom plastic bottle options",
  "request-sample":"Plan a product sample request",
  "features/straw-lid":"Explore straw-lid bottle designs",
  "capabilities/oem-odm":"Compare OEM and ODM services",
 },
 "es":{
  "collections/sports-water-bottles":"Comparar botellas deportivas",
  "collections/kids-water-bottles":"Explorar botellas infantiles",
  "capabilities/custom-water-bottle":"Ver opciones de botellas a medida",
  "request-sample":"Planificar la solicitud de muestra",
  "features/straw-lid":"Explorar tapas con pajita",
  "capabilities/oem-odm":"Comparar servicios OEM y ODM",
 },
 "pt":{
  "collections/sports-water-bottles":"Comparar garrafas esportivas",
  "collections/kids-water-bottles":"Explorar garrafas infantis",
  "capabilities/custom-water-bottle":"Ver opções de garrafas personalizadas",
  "request-sample":"Planejar pedido de amostra",
  "features/straw-lid":"Explorar tampas com palhinha",
  "capabilities/oem-odm":"Comparar serviços OEM e ODM",
 },
 "ru":{
  "collections/sports-water-bottles":"Сравнить спортивные бутылки",
  "collections/kids-water-bottles":"Посмотреть детские бутылки",
  "capabilities/custom-water-bottle":"Варианты бутылок на заказ",
  "request-sample":"Запросить образец",
  "features/straw-lid":"Бутылки с трубочкой",
  "capabilities/oem-odm":"Услуги OEM и ODM",
 },
 "tr":{
  "collections/sports-water-bottles":"Spor şişelerini karşılaştırın",
  "collections/kids-water-bottles":"Çocuk şişelerini inceleyin",
  "capabilities/custom-water-bottle":"Özel plastik şişe seçenekleri",
  "request-sample":"Numune talebini planlayın",
  "features/straw-lid":"Pipetli kapak tasarımlarını inceleyin",
  "capabilities/oem-odm":"OEM ve ODM hizmetlerini karşılaştırın",
 },
}

def change_once(source,pattern,new,context):
    result,n=re.subn(pattern,lambda _ :new,source,count=1,flags=re.S)
    if n!=1:raise ValueError("Curated SEO context missing "+context+" "+str(n))
    return result

def apply_to_document(markup,route,locale):
    """Render curated category descriptions and contextual links before writing."""
    if locale not in LOCALES:
        return markup
    base=str(route or "/")
    prefix="/"+locale
    if locale!="en" and base.startswith(prefix+"/"):
        base=base[len(prefix):]
    key=base.strip("/")
    if key in DESCRIPTIONS and may_curate(locale,"/"+key+"/","description"):
        description=DESCRIPTIONS[key][locale]
        if not (85<=len(description)<=190) or any(x in description for x in "<>"):
            raise ValueError("Unsafe or implausible SEO description "+locale+base)
        escaped=html.escape(description,quote=True)
        markup=change_once(markup,r'<meta name="description" content="[^"]*">',
            '<meta name="description" content="'+escaped+'">',locale+base)
        markup=change_once(markup,r'<meta property="og:description" content="[^"]*">',
            '<meta property="og:description" content="'+escaped+'">',locale+base)
        def update_schema(match):
            data=json.loads(match.group(1))
            nodes=data.get("@graph") if isinstance(data,dict) and isinstance(data.get("@graph"),list) else [data]
            for node in nodes:
                if isinstance(node,dict) and node.get("@type")=="WebPage":
                    node["description"]=description
            return '<script type="application/ld+json">'+json.dumps(
                data,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")+'</script>'
        markup=re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>',update_schema,markup)

    article=re.fullmatch(r"/blog/([^/]+)/",base)
    if article:
        slug=article.group(1)
        target=BLOG_LINKS.get(slug)
        if target:
            before,separator,after=markup.partition("</main>")
            if not separator:
                raise ValueError("Unexpected article layout "+locale+base)
            main=before.split("<main",1)[-1]
            href="/"+("" if locale=="en" else locale+"/")+target+"/"
            if 'href="'+href+'"' not in main and 'class="seo-next-buyer"' not in main:
                heading,lead=WORDS[locale]
                new='<section class="seo-next-buyer"><h2>'+html.escape(heading)+'</h2><p>'+html.escape(lead)+': <a href="'+href+'">'+html.escape(TARGET_LABELS[locale][target])+' →</a></p></section>'
                markup=before+new+separator+after
    return markup


def apply(dist):
    dist=Path(dist); descriptions=0; links=0; existing_links=0
    for locale in LOCALES:
        prefix="" if locale=="en" else locale+"/"
        for route,texts in DESCRIPTIONS.items():
            file=dist/prefix/route/"index.html"
            key="/"+route+"/"
            if not may_curate(locale,key,"description"):
                continue
            content=file.read_text(encoding="utf8")
            description=texts[locale]
            if not (85<=len(description)<=190) or any(x in description for x in "<>"):
                raise ValueError("Unsafe or implausible SEO description "+str(file))
            escaped=html.escape(description,quote=True)
            content=change_once(content,r'<meta name="description" content="[^"]*">',
                                '<meta name="description" content="'+escaped+'">',str(file))
            content=change_once(content,r'<meta property="og:description" content="[^"]*">',
                                '<meta property="og:description" content="'+escaped+'">',str(file))
            def update_schema(match):
                data=json.loads(match.group(1))
                for node in data.get("@graph",[data]):
                    if isinstance(node,dict) and node.get("@type")=="WebPage":
                        node["description"]=description
                return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")+'</script>'
            content=re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>',update_schema,content)
            file.write_text(content,encoding="utf8")
            descriptions+=1
        for article,target in BLOG_LINKS.items():
            file=dist/prefix/"blog"/article/"index.html"
            if not file.is_file() or not (dist/prefix/target/"index.html").is_file():
                raise FileNotFoundError(str(file)+" or "+target)
            content=file.read_text(encoding="utf8")
            before,separator,after=content.partition("</main>")
            if not separator:
                raise ValueError("Unexpected article layout "+str(file))
            main=before.split("<main",1)[-1]
            href="/"+prefix+target+"/"
            if 'href="'+href+'"' in main:
                existing_links+=1
                continue
            if 'class="seo-next-buyer"' in main:
                existing_links+=1
                continue
            heading,lead=WORDS[locale]
            new='<section class="seo-next-buyer"><h2>'+html.escape(heading)+'</h2><p>'+html.escape(lead)+': <a href="'+href+'">'+html.escape(TARGET_LABELS[locale][target])+' →</a></p></section>'
            file.write_text(before+new+separator+after,encoding="utf8")
            links+=1
    if descriptions>20 or links+existing_links!=45:
        raise ValueError("Unexpected round2 count")
    print("XUYI_CURATED_BUYER_SEO_ROUND2",descriptions,"meta",links,
          "new blog links",existing_links,"CMS links preserved")
    return descriptions,links

if __name__=="__main__":apply(ROOT/"dist")
