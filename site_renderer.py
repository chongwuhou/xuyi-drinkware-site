import json,html,re,collections,hashlib
from home_banner_config import tag as banner_tag,for_locale as banner_slides
from locale_registry import approved_locales
from site_context import (
    BODY_OVERRIDES,
    BRAND_CONFIG,
    BUILD_LANGUAGES,
    BUILD_OUTPUT_DIR,
    BUILD_STATE,
    PAGE_OVERRIDES,
    PRODUCT_OVERRIDES,
    ROOT,
)
from catalog_view_model import CAT, NEW_PRODUCT_COUNT, SERIES
from blog_view_model import ARTICLES, BLOG_POSTS
from site_blog_view import render_d1_blog_index, sort_d1_blog_index
from site_template_render import e, photo, read_template, render_template, write
from site_page_shell import (
    ICONS,
    MINI_MENUS,
    PRODUCT_COLUMNS,
    category_links,
    footer,
    header,
    intro,
    page,
    whatsapp_display_number,
)
from site_render_context import ASSET_VERSION, INDEXING_APPROVED, SITE_CONFIG, SITE_ORIGIN
from site_catalog_render import FAQS, category_card, faq_html, filters, model_label, pagination, product_card, product_grid, public_display_name
from product_slug_fix import ALIASES as LEGACY_PRODUCT_SLUGS
for _old,_new in LEGACY_PRODUCT_SLUGS.items():
 _old_route='/products/'+_old+'/'
 _new_route='/products/'+_new+'/'
 # Legacy D1 SEO/body records remain authoritative until the owner migrates
 # the CMS route. A later explicit new-route edit always wins.
 if _old_route in PAGE_OVERRIDES:PAGE_OVERRIDES.setdefault(_new_route,PAGE_OVERRIDES[_old_route])
 if _old_route in BODY_OVERRIDES:BODY_OVERRIDES.setdefault(_new_route,BODY_OVERRIDES[_old_route])
def dedupe_catalog_cards(body):
    """Keep one card per href before locale/catalog enrichers append reviewed cards."""
    seen=set()
    pattern=re.compile(r'<a\b[^>]*\bdata-product-card\b[^>]*>[\s\S]*?</a>',re.I|re.S)
    def replace(match):
        card=match.group(0)
        opening=card.split(">",1)[0]
        href=re.search(r'\bhref=["\']([^"\']+)["\']',opening,re.I)
        if not href:
            return card
        url=href.group(1)
        if url in seen:
            return ""
        seen.add(url)
        return card
    return pattern.sub(replace,body)

URLS={}
def build_url(path,title,content):
 # Canonical URL for all generated static routes on the already-live production hostname.
 route="/"+path[:-len("index.html")] if path.endswith("index.html") else "/"+path
 canonical=SITE_ORIGIN+route
 override=PAGE_OVERRIDES.get(route)
 if route.startswith("/products/"):
  model=route.strip("/").split("/")[-1]
  p=PRODUCT_OVERRIDES.get(model,{})
  if isinstance(p,dict):
   override={**(override or {}),"seo_title":p.get("seoTitle") or (override or {}).get("seo_title"),
             "meta_description":p.get("seoDescription") or (override or {}).get("meta_description")}
 if override:
  if override.get("seo_title"):
   content=re.sub(r"<title>.*?</title>","<title>"+e(str(override["seo_title"])[:90])+"</title>",content,count=1,flags=re.S)
  if override.get("meta_description"):
   content=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+e(str(override["meta_description"])[:240])+'">',content,count=1)
 if route=="/about/":
  from about_company_page import replace_head_if_original,baseline_body
  old=PAGE_OVERRIDES.get(route) or {}
  original_body=BODY_OVERRIDES.get(route)
  if not original_body or baseline_body(original_body,'en'):
   content=replace_head_if_original(content,'en',old.get('seo_title',''),old.get('meta_description',''))
 family="home" if route=="/" else "listing" if route=="/products/" or route.startswith("/collections/") else "content" if route.startswith(("/products/","/blog/")) else "static"
 marker='<main id="main-content">'
 if marker in content and "</main>" in content:
  start,tail=content.split(marker,1)
  main,end=tail.split("</main>",1)
  body_override=BODY_OVERRIDES.get(route)
  if isinstance(body_override,str) and len(body_override)>=100 and not re.search(
     r"<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:",
     body_override,re.I):
   main=body_override
  # Normalize the exact legacy English CMS Blog list section at the shared
  # render entry point. Never touch generated HTML or owner-rewritten titles.
  if route=="/blog/":
   from blog_listing_layout import single_blog_index_heading
   main=single_blog_index_heading(main,"en")
   main=sort_d1_blog_index(main)
   main=render_d1_blog_index(main)
  # Upgrade only exact, still-unedited original covers in English CMS-rendered
  # Blog bodies and cards, matching the same source boundary used by locales.
  if route.startswith("/blog/"):
   from blog_media_source import blog_cover_from_cms_source
   main=blog_cover_from_cms_source(main,route,"en")
   from blog_editorial import ensure_related_guides
   main=ensure_related_guides(route,main)
  if route=="/about/":
   from about_company_page import apply_body
   main=apply_body(main,'en')
  # Retain D1-edited body as the primary page, and append only distinct
  # source-checked supplements for selected company/quality pages.
  from editorial_support import for_route as reviewed_editorial_for_route
  if route!='/about/' or 'id="xuyi-about-company"' not in main:
   main+=reviewed_editorial_for_route(route,main)
  # Blog product links are now authored inside two different paragraphs
  # via blog_editorial.render_article; do not add the legacy auto callout.
  if route=='/why-us/':
   from why_us_source import augment as why_us_buyer_evidence
   main=why_us_buyer_evidence(main,'en',owner_override=bool(BODY_OVERRIDES.get(route)))
  # Owner-approved Blog content remains primary. Add a verified long-form
  # source supplement only while its exact baseline introduction survives.
  if route.startswith('/blog/'):
   from blog_editorial import owner_safe_depth
   main+=owner_safe_depth(route,main)
  # Render reviewed buyer guidance at the CMS/template stage, not by
  # rewriting output HTML. D1-owned modules always take precedence.
  if route.startswith(("/applications/","/features/")):
   from scripts.curated_application_feature_answers import render_buyer_evidence
   main+=render_buyer_evidence(route,"en",main)
  if route=="/":
   # Replace only the low-resolution generic homepage marketing photograph.
   # Catalog-SKU photos and the blog thumbnails are intentionally unchanged.
   from media_quality_guard import upgrade_home_visual
   main=upgrade_home_visual(main,"en")
   from home_bpa_source import add_home_bpa_note
   main=add_home_bpa_note(main,"en")
   from home_intro_source_photo import reviewed_home_intro_photo
   main=reviewed_home_intro_photo(main)
   from home_source_image_geometry import source_image_geometry
   main=source_image_geometry(main,route,"en")
  if route=="/products/" or route.startswith("/collections/"):
   main=dedupe_catalog_cards(main)
   from gallery_catalog import catalog_cards as gallery_cards
   main=gallery_cards(main,"en",route)
   from lo_catalog import catalog_cards
   main=catalog_cards(main,"en",route)
   from factory_catalog_locales import catalog_cards as factory_catalog_cards, _page_grid_bounds
   if _page_grid_bounds(main) is not None:
    main=factory_catalog_cards(main,"en",route)
  if route.startswith("/products/") and route!="/products/":
   from product_material_performance import inject
   product=next((obj for obj in SERIES.values() if "/products/"+obj["slug"]+"/"==route),None)
   if product is None:raise ValueError("No material source for product route: "+route)
   # Per-model factual sections only replace exact untouched source modules;
   # an English D1/CMS body override is the authoritative editor version.
   if not BODY_OVERRIDES.get(route):
    from sku_factual_sections import apply as verified_sku_sections
    main=verified_sku_sections(main,product,"en")
   main=inject(main,product,"en",route)
   from product_source_identity import source_product_identity
   # Never revise an English CMS-managed body after an editor replaces the
   # previously generated product template.
   if not BODY_OVERRIDES.get(route):
    main=source_product_identity(main,product,"en",collections.Counter(x["images"][0] for x in SERIES.values()),allow_unbaselined=bool(product.get("sourceDocument") and product.get("manualNew")))
   from sku_unique_openings import editor_intro
   main=editor_intro(main,product,"en")
   from g_series_material_options import render_g_material_options
   main+=render_g_material_options(route,'en',main)
  # D1's English homepage body predates the five-language logo carousel.
  # Restore the same six-logo section already present in the four reviewed
  # translations, regardless of whether D1 overrides the English template.
   if route=="/" and 'id="customer-brands"' not in main:
    from home_enhancements import customer_logo_section
    logos=customer_logo_section()
    if not logos:
     raise ValueError("XUYI homepage customer-logo section has no complete assets")
    news='<section class="news-section"'
    if news not in main:
     raise ValueError("XUYI homepage missing the news section insertion point")
    main=main.replace(news,logos+news,1)
  # Some published blog bodies also come from D1 and may predate their
  # source-reviewed reference section. Never erase the approved article.
  if route.startswith("/blog/"):
   if 'id="primary-sources"' not in main:
    from blog_editorial import render_primary_evidence
    slug=route.strip("/").split("/")[-1]
    sources_section=render_primary_evidence(slug)
    if sources_section:
     related_start='<section class="section section--soft blog-related">'
     if related_start in main:main=main.replace(related_start,sources_section+related_start,1)
     else:main+=sources_section
   # GEO evidence is rendered only from explicit, source-reviewed article
   # fields. Do not append the legacy heuristic block: it duplicated the
   # article and could cut numeric context in the middle of a sentence.
  # Capacity, oz-class, material options and model-specific comparison content
  # are rendered into product detail bodies before the page is written.
  from scripts.source_catalog_capacity_oz import enrich_catalog_body,source_body_enrichment
  main=enrich_catalog_body(main,"en",SERIES)
  if route.startswith('/products/') and route!='/products/':
   product=next((obj for obj in SERIES.values() if obj.get('slug')==route.strip('/').split('/')[-1]),None)
   if product:main=source_body_enrichment(main,'en',product)
  content=start+marker+render_template(family,CONTENT=main)+"</main>"+end
  if 'rel="canonical"' not in content:
   content=content.replace('</head>','<link rel="canonical" href="'+e(canonical)+'"><meta property="og:url" content="'+e(canonical)+'"></head>',1)
  # Keep social preview metadata aligned with the final D1-reviewed SEO values.
  # This is separate from the ignored legacy meta-keywords tag.
 for name,value in (
   ("og:title",re.search(r"<title>([^<]*)</title>",content,re.S)),
   ("og:description",re.search(r'<meta name="description" content="([^"]*)"',content))):
  if not value:continue
  tag='<meta property="'+name+'" content="'+value.group(1)+'">'
  if re.search(r'<meta property="'+name+'" content="[^"]*">',content):
   content=re.sub(r'<meta property="'+name+'" content="[^"]*">',lambda _:tag,content,count=1)
  else:content=content.replace("</head>",tag+"</head>",1)
 if route=="/":
  # Global, verified business entity identifiers; never invent test results,
  # product certification, reviews or production capacity for SEO/GEO.
  page_title=re.search(r"<title>([^<]*)</title>",content,re.S)
  page_desc=re.search(r'<meta name="description" content="([^"]*)"',content)
  graph={"@context":"https://schema.org","@graph":[
   {"@type":"Organization","@id":SITE_ORIGIN+"/#organization",
    "name":"XUYI Bottles","legalName":"台州市旭一家居用品有限公司",
    "url":SITE_ORIGIN+"/","address":{"@type":"PostalAddress","addressLocality":"Taizhou","addressRegion":"Zhejiang","addressCountry":"CN"}},
   {"@type":"WebSite","@id":SITE_ORIGIN+"/#website","url":SITE_ORIGIN+"/",
    "name":"XUYI Bottles","publisher":{"@id":SITE_ORIGIN+"/#organization"},
    "inLanguage":[lang["code"] for lang in approved_locales(BUILD_STATE)]},
   {"@type":"WebPage","@id":SITE_ORIGIN+"/#webpage","url":SITE_ORIGIN+"/",
    "name":html.unescape(page_title.group(1)) if page_title else "XUYI Bottles",
    "description":html.unescape(page_desc.group(1)) if page_desc else "",
    "inLanguage":"en","isPartOf":{"@id":SITE_ORIGIN+"/#website"}}]}
  from organization_source_schema import enrich_organization
  graph["@graph"]=[enrich_organization(node) for node in graph["@graph"]]
  schema='<script type="application/ld+json">'+json.dumps(graph,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")+'</script>'
  content=content.replace("</head>",schema+"</head>",1)
 if route=="/":
  content=content.replace("</head>",banner_tag(BUILD_STATE)+"</head>",1)
  slide=banner_slides(BUILD_STATE)[0]
  heading=e(slide["title"])+" <span>"+e(slide["highlight"])+"</span>"
  content=re.sub(r'(<h1\b[^>]*\bid="hero-title"[^>]*>).*?(</h1>)',
    lambda m:m.group(1)+heading+m.group(2),content,count=1,flags=re.S)
  content=re.sub(r'(<p\b[^>]*\bid="hero-description"[^>]*>).*?(</p>)',
    lambda m:m.group(1)+e(slide["description"])+m.group(2),content,count=1,flags=re.S)
  content=re.sub(r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*>).*?(</a>)',
    lambda m:m.group(1)+e(slide["cta"])+m.group(2),content,count=1,flags=re.S)
  content=re.sub(r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\balt=")[^"]+(")',
    lambda m:m.group(1)+e(slide["alt"])+m.group(2),content,count=1)
  content=re.sub(r'(<img\b(?=[^>]*\bid="hero-image")[^>]*\bsrc=")[^"]+(")',lambda m:m.group(1)+e(slide["img"])+m.group(2),content,count=1)
  content=re.sub(r'(<a\b(?=[^>]*\bid="hero-cta")[^>]*\bhref=")[^"]+(")',lambda m:m.group(1)+e(slide["link"])+m.group(2),content,count=1)
 from product_locale_seo import polish_product_head
 content=polish_product_head(content,"en",route)
 from image_alt_quality import polish_image_alt
 content=polish_image_alt(content,"en")
 from media_alt_render import apply_media_alts
 content=apply_media_alts(content,BUILD_STATE,"en")
 # Render source-verified component materials and retail capacity into
 # default SEO before writing the page. Owner D1 title edits win.
 if route.startswith('/products/') and route!='/products/':
  from scripts.source_catalog_capacity_oz import pre_render_verified_meta
  row=next((v for v in SERIES.values() if v['slug']==route.strip('/').split('/')[-1]),None)
  if row:content=pre_render_verified_meta(content,'en',row,BUILD_STATE)
  # Review content is a separate, explicitly published D1 field owner.
  # Source-render only after the possible English CMS body override.
  if row:
   from product_reviews_source import at_product_source
   content=at_product_source(content,row["model"],"en",BUILD_STATE)
 # Structured data and trust metadata are finalized after all D1 overrides.
 if route.startswith('/products/') and route!='/products/':
  from product_share_source import add_social_head
  product=next((x for x in SERIES.values() if x["slug"]==route.split("/")[2]),None)
  if product:content=add_social_head(content,product)
 # Search intent for these three URLs belongs to the source renderer, not
 # a post-build HTML rewrite. D1 owner-edited SEO is always authoritative.
 from search_intent_roles import render_search_intent
 content=render_search_intent(content,route,'en')
 # Source-owned Kids collection social preview; existing CMS edits take precedence.
 from product_share_source import add_kids_collection_preview
 content=add_kids_collection_preview(content,route)
 # Attach optional responsive variants during source rendering, not in dist.
 # User-selected CMS src and ALT values remain authoritative.
 from responsive_image_render import enhance_source_markup
 content=enhance_source_markup(content)
 if route.startswith('/products/') and route!='/products/':
  from product_seo_d1_source import apply_d1_product_seo
  content=apply_d1_product_seo(content,route.strip('/').split('/')[-1],'en',BUILD_STATE)
 from scripts.reviewed_editorial_images import apply_to_document as apply_reviewed_editorial_images
 content=apply_reviewed_editorial_images(content,route,'en')
 from scripts.reviewed_lowres_editorial_round2 import apply_to_document as apply_reviewed_lowres_images
 content=apply_reviewed_lowres_images(content,route,'en')
 from scripts.repair_mismatched_sports_category import apply_to_document as repair_sports_category_image
 content=repair_sports_category_image(content,route,'en')
 from scripts.repair_remaining_category_cards import apply_to_document as repair_remaining_category_images
 content=repair_remaining_category_images(content,route,'en')
 from scripts.apply_gpt_reviewed_shaker_hd import apply_to_document as apply_approved_product_images
 content=apply_approved_product_images(content,route,'en')
 from scripts.polish_priority_seo import apply_to_document as apply_priority_seo
 content=apply_priority_seo(content,route,'en')
 from scripts.curated_buyer_seo_round2 import apply_to_document as apply_curated_buyer_seo
 content=apply_curated_buyer_seo(content,route,'en')
 from scripts.buyer_journey_internal_links import apply_to_document as apply_buyer_journey_links
 content,_=apply_buyer_journey_links(content,route,'en')
 from responsive_image_render import promote_primary_blog_image
 if route.startswith('/blog/') and route!='/blog/':content=promote_primary_blog_image(content)
 content=enhance_source_markup(content, include_legacy=True)
 from seo_structured_components import add_at_render
 content=add_at_render(content,route,'en')
 from scripts.contextual_share_metadata import apply_to_document as apply_contextual_share_preview
 content,_=apply_contextual_share_preview(content,route,'en')
 from scripts.verified_trust_technical_seo import add_at_render as add_trust_technical_seo
 content=add_trust_technical_seo(content,route,'en')
 from scripts.product_hreflang import apply_to_document as apply_product_hreflang
 content=apply_product_hreflang(content,route,'en',BUILD_LANGUAGES)
 URLS[path]=title
 write(path,content)
