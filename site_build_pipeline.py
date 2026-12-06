"""English static build orchestration.

The renderer modules compose pages; this module owns only build order, output
manifest, robots and sitemap publication.
"""
import json

from build_context import get_build_context
def generate(context=None):
 context=context or get_build_context()
 from catalog_repository import load_catalog
 catalog_view=load_catalog(context)
 from site_route_pipeline import URLS, build_url
 from site_template_render import e, write
 from site_shell_document import intro, page
 from site_catalog_render import public_display_name
 from scripts.english_sitemap import write_english_sitemap
 from product_content import factory_catalog_seo_title, add_schema as product_schema
 from blog_editorial_render import enrich_article_html
 from capability_editorial import CAPABILITY_DATA, enrich_capability
 from resource_pages import DATA as RESOURCE_DATA, schema_add as resources_schema
 from why_us_content import schema_enhance
 from site_page_builders import (
  APPLICATIONS, ARTICLES, CAPABILITIES, FEATURES, RESOURCE_SEO, WHY_DATA,
  about, blog_article, blog_index, capability_detail, capabilities_page,
  catalog, contact, detail, faq_page, front, manufacturing, privacy,
  quality, sample_page, shipping, topic_page, why_us,
 )
 root=context.root
 build_state=context.state
 body_overrides=context.body_overrides
 output_dir=context.output_dir
 page_without_context=page
 def page(title,description,body,canonical=None,blog_pager=False):
  return page_without_context(title,description,body,canonical=canonical,blog_pager=blog_pager,context=context,catalog=catalog_view)
 def emit(path,title,content):
  return build_url(path,title,content,context=context,catalog=catalog_view)
 emit('index.html','Homepage',page('Custom Plastic Water Bottle Manufacturer in China | XUYI Bottles','Factory-backed plastic sports, kids and shaker bottles for wholesale and OEM/ODM sourcing.',front(catalog_view)))
 emit('products/index.html','All Products',page('Plastic Water Bottle Catalog | XUYI Bottles','Explore plastic sports water bottles, large capacity water jugs, kids bottles and shaker bottles.',catalog(catalog=catalog_view)))
 for cat,(title,slug,im,desc) in catalog_view.CAT.items():
  emit('collections/'+slug+'/index.html',title,page(title+' Wholesale | XUYI Bottles',desc,catalog(cat,catalog_view)))
 for product in catalog_view.SERIES.values():
  model=str(product['model'])
  public_name=public_display_name(product)
  # Every real model has its own SEO title and description from the content source.
  # evidence-backed model pages. Do not invent MOQ, certification or capacity.
  # Some catalog names already end in Model N: never append N twice.
  existing_model=public_name.casefold().endswith(('model '+model).casefold())
  seo_name=public_name if existing_model else public_name+' — Model '+model
  description_name=public_name if existing_model else public_name+' model '+model
  if product.get("loNew"):
   # Pure D1 mode cannot depend on the legacy LO source module.  The catalog
   # row may carry reviewed SEO fields; otherwise use a conservative
   # model-specific fallback and let the D1 product SEO owner override it in
   # build_url().
   seo_name=product.get("seoTitle") or (public_name+" | "+model+" | XUYI")
   seo_desc=product.get("seoDescription") or (description_name+": confirm capacity, material, components and packing for the exact model before placing a wholesale order.")
  elif product.get("galleryReference"):
   # Factory G-series identifier is a concise differentiator; a long
   # generic prefix adds no buyer value and gets truncated in search.
   seo_name=(public_name+" | "+model+" | XUYI")
   if len(seo_name)>60:
    seo_name=("Gradient Sports Bottle " if "Gradient" in public_name else "Plastic Sports Bottle ")+model+" | XUYI"
   seo_desc="Explore XUYI G-series factory model "+model+": "+public_name+". Confirm capacity, material, components and packing for the exact model before placing a wholesale order."
  elif product.get("manualNew") and product.get("sourceDocument") and product.get("sourcePage"):
   # Keep source-backed factory titles concise; owner D1 SEO rows are applied later.
   seo_name=factory_catalog_seo_title(product)
   seo_desc=product.get("seoDescription") or (description_name+': compare catalog specifications, material, color and packing options; request a product-specific wholesale quotation.')
  elif product.get("manualNew"):
   seo_name=product.get("seoTitle") or (seo_name+' | XUYI Bottles')
   seo_desc=product.get("seoDescription") or (description_name+': compare catalog specifications, material, color and packing options; request a product-specific wholesale quotation.')
  else:
   seo_name=seo_name+' | XUYI Bottles'
   seo_desc=description_name+': compare catalog specifications, material, color and packing options; request a product-specific wholesale quotation.'
  product_markup=page(seo_name,seo_desc,detail(product,catalog_view))
  emit('products/'+product['slug']+'/index.html','Model '+product['slug'],product_schema(product_markup,product,site_origin=context.site_origin,catalog=catalog_view))
 emit('capabilities/index.html','Capabilities',resources_schema(page(*RESOURCE_SEO['capabilities'],capabilities_page()),'capabilities',RESOURCE_SEO['capabilities'][1]))
 for cap in CAPABILITIES:
  title,slug,desc,*_=cap
  cap_markup=page((WHY_DATA["capabilities/oem-odm"]["seo_title"] if slug=="oem-odm" else title+' | XUYI Bottles'),(WHY_DATA["capabilities/oem-odm"]["description"] if slug=="oem-odm" else desc),capability_detail(cap,catalog_view))
  if slug=="oem-odm":cap_markup=schema_enhance(cap_markup,WHY_DATA["capabilities/oem-odm"])
  elif slug in CAPABILITY_DATA:
   cap_markup=page(CAPABILITY_DATA[slug]["title"]+' | XUYI Bottles',CAPABILITY_DATA[slug]["lead"],capability_detail(cap,catalog_view))
   cap_markup=enrich_capability(cap_markup,slug,site_origin=context.site_origin)
  emit('capabilities/'+slug+'/index.html',title,cap_markup)
 for slug,title,description,fn in [
 ('about','About', 'Learn about XUYI’s factory-backed plastic water bottle business.',about),
 ('manufacturing','Manufacturing','Our factory and selected partner supply process for plastic drinkware.',manufacturing),
 ('quality-control','Quality Control','Quality checks and documentation for plastic water bottle sourcing.',quality),
 ('shipping-logistics','Shipping & Logistics','Packing and shipment planning for bulk plastic water bottle orders.',shipping),
 ('faq','FAQ','Frequently asked questions about B2B bottle purchasing.',faq_page),
 ('contact','Contact Us','Contact XUYI about plastic bottle wholesale, samples and OEM projects.',contact),
 ('blog','Blog','Plastic drinkware sourcing guides for brands and importers.',blog_index),
 ('privacy-policy','Privacy Policy','Privacy practices for business enquiries and customer contact information.',privacy)
 ]:
  if slug in ("manufacturing","quality-control","shipping-logistics"):
   data=WHY_DATA[slug]
   body_markup=schema_enhance(page(data["seo_title"],data["description"],fn()),data)
  elif slug in ('faq','about'):
   meta=RESOURCE_SEO[slug]
   body_markup=resources_schema(page(meta[0],meta[1],fn()),slug,meta[1],RESOURCE_DATA['categories'] if slug=='faq' else None)
  else:
   body_markup=page(title+' | XUYI Bottles',description,fn(context) if slug=="contact" else fn(),blog_pager=(slug=="blog"))
  emit(slug+'/index.html',title,body_markup)
 emit('why-us/index.html','Why Us',resources_schema(page(*RESOURCE_SEO['why-us'],why_us()),'why-us',RESOURCE_SEO['why-us'][1]))
 emit('request-sample/index.html','Request a Sample',resources_schema(page(*RESOURCE_SEO['request-sample'],sample_page()),'request-sample',RESOURCE_SEO['request-sample'][1],[c for c in RESOURCE_DATA['categories'] if c['id']=='samples']))
 for row in FEATURES:
  slug,title,description,*rest=row
  emit('features/'+slug+'/index.html',title,page(title+' | XUYI Bottles',description,topic_page('features',row,catalog_view)))
 for row in APPLICATIONS:
  slug,title,description,*rest=row
  emit('applications/'+slug+'/index.html',title,page(title+' | XUYI Bottles',description,topic_page('applications',row,catalog_view)))
 for slug,title,desc in ARTICLES:
  article_html=page(title,desc,blog_article(slug,title,desc))
  emit('blog/'+slug+'/index.html',title,enrich_article_html(article_html,slug,site_origin=context.site_origin))
 # All published Blog rows already entered the D1-first view model above.
 # There is no second CMS-only static renderer: the dynamic Function remains
 # the optional runtime fallback, while the static build uses one article path.
 notfound=page('Page Not Found | XUYI Bottles','Page not found.',intro('404','Page Not Found','The requested page could not be found.')+'<section class="section"><div class="shell"><a class="button" href="/">Back to Homepage →</a></div></section>')
 notfound=notfound.replace('<meta name="robots" content="index,follow">','<meta name="robots" content="noindex,follow">',1)
 emit('404.html','404',notfound)
 # A fully accurate domain and multilingual sitemap will be generated after domain verification, translation and product approval.
 if context.indexing_approved:
  # Never publish a public indexed site while robots.txt still blocks crawling.
  # /admin/ stays out of search; its authorization gate is independent.
  write('robots.txt','User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: '+context.site_origin+'/sitemap.xml\n')
 else:
  write('robots.txt','User-agent: *\nDisallow: /\n')
 # Maintain the current English URL inventory even while indexing is withheld.
 # This stays ready for the later approved SEO launch without publishing
 # unreviewed multilingual paths.
 write_english_sitemap(root/output_dir,context.site_origin,URLS,catalog_view.SERIES,build_state,body_overrides,e)
 write('data/route-manifest.json',json.dumps([{'path':'/'+x.replace('index.html',''),'title':title} for x,title in sorted(URLS.items()) if x.endswith('index.html')],ensure_ascii=False,indent=2))
 print('BUILD_OK','HTML_FILES',len(URLS),'PRODUCT_PAGES',len(catalog_view.SERIES),'CAT_PAGES',len(catalog_view.CAT),'CAPABILITY_PAGES',len(CAPABILITIES),'ARTICLES',len(ARTICLES))

if __name__ == "__main__":
    generate()




