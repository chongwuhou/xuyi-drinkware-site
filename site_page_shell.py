"""Shared site shell, navigation and page envelope rendering."""

from __future__ import annotations

import html
import json
import re

from locale_registry import approved_locales
from build_context import BRAND_CONFIG, BUILD_STATE, ROOT
from catalog_repository import CAT
from site_render_context import ASSET_VERSION, INDEXING_APPROVED
from site_template_render import e, photo, render_template

ICONS={
"search":'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m16 16 5 5"/></svg>',
"menu":'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
"mail":'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
"form":'<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/><path d="m14 17 2 2 4-4"/></svg>',
"phone":'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h5l1 5-2 2a15 15 0 0 0 4 4l2-2 5 1v5l-2 3C9 19 5 15 3 6z"/></svg>',
"whatsapp":'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.4 3.6A11.6 11.6 0 0 0 2.6 17.7L1 23l5.4-1.6A11.6 11.6 0 0 0 20.4 3.6Z"/><path d="M8.1 7.1c-.4.2-1.5 1.5-1 3.4.7 2.9 3.6 5.7 6.2 6.5 1.6.5 3.3-.7 3.5-1.3l-2.4-1.4-1.2 1.1c-1.9-.7-3.2-2-4.1-4l1-1.2-1.4-2.9Z"/></svg>',
"top":'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 14 7-7 7 7"/></svg>',
"chevron":'<svg class="chevron" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 9 7 7 7-7"/></svg>'
}

# Navigation mirrors the target's information architecture, while retaining XUYI-only products.
# Both desktop and mobile reuse one category/menu data file.
# D1 site_navigation remains the runtime business source for labels and order.
MENU_DEFAULTS=json.loads((ROOT/"data/site-navigation-defaults.json").read_text(encoding="utf-8"))
if MENU_DEFAULTS.get("schemaVersion")!=1:raise ValueError("Unsupported navigation defaults")
PRODUCT_COLUMNS=[(group["heading"],group["image"],
                 [(link["label"],link["url"]) for link in group["links"]])
                for group in MENU_DEFAULTS["productColumns"]]
MINI_MENUS={name:[(link["label"],link["url"]) for link in links]
            for name,links in MENU_DEFAULTS["miniMenus"].items()}
if len(PRODUCT_COLUMNS)!=4:raise ValueError("Expected four XUYI mega-menu categories")

def category_links():
 nav={r.get("url"):r.get("label") for r in BUILD_STATE.get("navigation",[]) if isinstance(r,dict)}
 return [(nav.get("/collections/"+v[1]+"/") or v[0],"/collections/"+v[1]+"/") for v in CAT.values()]
# Navigation mirrors the target's information architecture, while retaining XUYI-only products.
# Both desktop and mobile reuse one category/menu data file.
# D1 site_navigation remains the runtime business source for labels and order.

def header():
 navitems=[]
 defaults=["Home","Products","Capabilities","About","Why Us","Blog","FAQ","Contact Us"]
 top_urls={"Home":"/","Products":"/products/","Capabilities":"/capabilities/",
           "About":"/about/","Why Us":"/why-us/","Blog":"/blog/","FAQ":"/faq/","Contact Us":"/contact/"}
 nav_rows=BUILD_STATE.get("navigation",[])
 def custom_children(parent):
  """Keep new D1 child rows inside the parent's existing menu; no new columns."""
  rows=[row for row in nav_rows if isinstance(row,dict) and row.get("parent_id")==parent]
  rows.sort(key=lambda row:(int(row.get("sort_order",999)),str(row.get("id",""))))
  return rows
 def safe_extra(row):
  url=str(row.get("url") or "")
  if not (url.startswith("/") and not url.startswith("//") or
          url.startswith("https://") or url.startswith("mailto:") or url.startswith("tel:")):
   return ""
  if any(c in url for c in ("<",">",chr(34),chr(39),"\\","\n","\r")):return ""
  label=e(str(row.get("label") or "").strip()[:80])
  if not label:return ""
  blank=bool(row.get("new_window",row.get("newWindow",False)))
  return '<a href="'+e(url)+'"'+(' target="_blank" rel="noopener noreferrer"' if blank else '')+'>'+label+'</a>'
 by_url={x.get("url"):x for x in nav_rows if isinstance(x,dict)}
 labels={name:(by_url.get(url,{}).get("label") or name) for name,url in top_urls.items()}
 sorted_names=[name for name in defaults if top_urls[name] in by_url and not by_url[top_urls[name]].get("parent_id")]
 if sorted_names:
  sorted_names.sort(key=lambda name:(int(by_url[top_urls[name]].get("sort_order",999)),defaults.index(name)))
 else:sorted_names=defaults
 # FAQ was accidentally dropped when Quick Links was removed. Keep it present
 # even on older D1 navigation snapshots that do not yet contain an FAQ row.
 if "FAQ" not in sorted_names:sorted_names.append("FAQ")
 for name in defaults:
  if name=="Home":navitems.append('<a class="nav__link" href="/">Home</a>')
  elif name in ("About","Blog","FAQ","Contact Us"):
   uri={"About":"/about/","Blog":"/blog/","FAQ":"/faq/","Contact Us":"/contact/"}[name]
   navitems.append('<a class="nav__link" href="'+uri+'">'+name+'</a>')
  elif name=="Products":
   cols=[]
   for group,img,links in PRODUCT_COLUMNS:
    heading='<a class="mega__heading" href="'+e(links[0][1])+'">'+e(group)+'</a>'
    pic='<a class="mega__image" href="'+e(links[0][1])+'">'+photo(img,"XUYI "+group+" catalog photo")+'</a>'
    column='<div class="mega__column">'+heading+pic+'<div class="mega__links">'+''.join('<a href="'+e(uri)+'">'+e(by_url.get(uri,{}).get('label') or label)+'</a>' for label,uri in links)+'</div></div>'
    if group=="OEM & Wholesale":
     known_urls={u for _,_,items in PRODUCT_COLUMNS for _,u in items}
     additional="".join(safe_extra(row) for row in custom_children("products") if row.get("url") not in known_urls)
     if additional:column=column.replace("</div></div>","<div class=\"mega__links mega__links--custom\">"+additional+"</div></div></div>",1)
    cols.append(column)
   submenu='<div class="mega" id="menu-products"><div class="mega__grid">'+''.join(cols)+'</div></div>'
   navitems.append('<div class="nav__drop nav__drop--mega"><button class="nav__toggle" data-mega-toggle type="button" aria-expanded="false" aria-controls="menu-products">Products'+ICONS['chevron']+'</button>'+submenu+'</div>')
  else:
   items=''.join('<a href="'+e(uri)+'">'+e(by_url.get(uri,{}).get('label') or label)+'</a>' for label,uri in MINI_MENUS[name])
   known_urls={u for _,u in MINI_MENUS[name]}
   submenu_parent={"Capabilities":"capabilities","Why Us":"why-us"}[name]
   items+="".join(safe_extra(row) for row in custom_children(submenu_parent) if row.get("url") not in known_urls)
   menu_id='menu-'+name.lower().replace(' ','-')
   navitems.append('<div class="nav__drop nav__drop--mini"><button class="nav__toggle" data-mega-toggle type="button" aria-controls="'+menu_id+'" aria-expanded="false">'+name+ICONS['chevron']+'</button><div class="mini-menu" id="'+menu_id+'">'+items+'</div></div>')
 nav_parts=dict(zip(defaults,navitems))
 navitems=[]
 for key in sorted_names:
  markup=nav_parts[key]
  label=labels[key]
  if key in ("Products","Capabilities","Why Us"):
   markup=markup.replace(key+ICONS["chevron"],e(label)+ICONS["chevron"],1)
  else:markup=markup.replace(">"+key+"</a>",">"+e(label)+"</a>",1)
  navitems.append(markup)
 # All navigational targets are XUYI pages, no stainless steel or competitor-branded items.
 mobile_parts={}
 mobile_parts["Home"]='<a href="/">'+e(labels["Home"])+'</a>'
 groups=[]
 for group,img,links in PRODUCT_COLUMNS:
  item='<div class="mobile-nav__group"><div class="mobile-nav__group-title">'+photo(img,group+' plastic bottles')+'<strong>'+e(group)+'</strong></div>'
  item+=''.join('<a href="'+e(uri)+'">'+e(by_url.get(uri,{}).get("label") or label)+'</a>' for label,uri in links)+'</div>'
  if group=="OEM & Wholesale":
   known_urls={u for _,_,items in PRODUCT_COLUMNS for _,u in items}
   item+="".join(safe_extra(row) for row in custom_children("products") if row.get("url") not in known_urls)
  groups.append(item)
 mobile_parts["Products"]='<details><summary>'+e(labels["Products"])+'</summary>'+''.join(groups)+'</details>'
 for nav_name in ("Capabilities","Why Us"):
  submenu=''.join('<a href="'+e(uri)+'">'+e(by_url.get(uri,{}).get("label") or label)+'</a>' for label,uri in MINI_MENUS[nav_name])
  known_urls={u for _,u in MINI_MENUS[nav_name]}
  submenu+="".join(safe_extra(row) for row in custom_children({"Capabilities":"capabilities","Why Us":"why-us"}[nav_name]) if row.get("url") not in known_urls)
  mobile_parts[nav_name]='<details><summary>'+e(labels[nav_name])+'</summary>'+submenu+'</details>'
 for nav_name in ("About","Blog","FAQ","Contact Us"):
  mobile_parts[nav_name]='<a href="'+top_urls[nav_name]+'">'+e(labels[nav_name])+'</a>'
 mobile=''.join(mobile_parts[k] for k in sorted_names)
 # Let D1 append genuine, approved top-level links to both menus. The
 # existing four-column product group remains the XUYI design source.
 custom_top=sorted((r for r in nav_rows if isinstance(r,dict) and not r.get("parent_id")
     and r.get("url") not in top_urls.values()),
     key=lambda r:(int(r.get("sort_order",999)),str(r.get("id",""))))
 extra_top={}
 for item in custom_top:
  uri=str(item.get("url") or "")
  markup=safe_extra(item)
  if not markup:continue
  label=e(str(item.get("label") or "")[:80])
  extra_top[str(item.get("id"))]=(
    '<a class="nav__link"'+markup.removeprefix("<a"),
    markup)
 # Reorder all top-level items (native and extra) according to D1 sortOrder.
 combined=[]
 for name in sorted_names:
  item=by_url.get(top_urls[name],{})
  combined.append((int(item.get("sort_order",defaults.index(name)*10+10)),
                   defaults.index(name),nav_parts[name],mobile_parts[name]))
 for item in custom_top:
  pair=extra_top.get(str(item.get("id")))
  if pair:
   combined.append((int(item.get("sort_order",999)),100+len(combined),pair[0],pair[1]))
 combined.sort(key=lambda t:(t[0],t[1]))
 navitems=[a[2] for a in combined]
 mobile="".join(a[3] for a in combined)
 mobile+='<a href="/request-sample/">Request Sample</a><a href="/contact/#inquiry">Instant Quote →</a>'
 top='<div class="topbar"><div class="shell topbar__inner"><a href="/about/" aria-label="XUYI company">XUYI · Taizhou, China</a><a href="/request-sample/">Request Sample</a><a href="/contact/#inquiry">Contact</a></div></div>'
 logo='<a href="/" class="logo" aria-label="XUYI Bottles home">XUYI<small>BOTTLES</small></a>'
 identity=BRAND_CONFIG.get("identity") or {}
 if isinstance(identity.get("displayName"),str) and identity["displayName"].strip() and identity["displayName"].strip()!="XUYI Bottles":
  brand=e(identity["displayName"].strip()[:120])
  logo='<a href="/" class="logo" aria-label="'+brand+' home">'+brand+'</a>'
  top=top.replace("XUYI · Taizhou, China",brand+" · Taizhou, China",1)
 locale_options="".join('<option value="'+e(lang["code"])+'">'+e(lang["nativeName"])+'</option>'
                        for lang in approved_locales(BUILD_STATE))
 actions='<div class="header__actions"><select class="language-switch" data-language-switch aria-label="Choose language">'+locale_options+'</select><button class="icon-button" id="search-toggle" aria-label="Search products" aria-expanded="false" type="button">'+ICONS['search']+'</button><a class="button header__quote" href="/contact/#inquiry">Instant Quote</a><button class="icon-button menu-button" id="mobile-menu" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-navigation" type="button">'+ICONS['menu']+'<span class="menu-label">Menu</span></button></div>'
 search='<div id="search-panel" class="search-panel"><form class="shell search-panel__form" action="/products/" method="get"><input type="search" name="q" placeholder="Search product model or type…" aria-label="Search product models"><button class="button" type="submit">Search →</button></form></div>'
 from home_source_image_geometry import source_image_geometry
 return source_image_geometry(render_template("header",TOPBAR=top,LOGO=logo,NAV_DESKTOP=''.join(navitems),ACTIONS=actions,SEARCH=search,NAV_MOBILE=mobile),"/","en")

def whatsapp_display_number():
 contact=BRAND_CONFIG.get("contact") or {}
 digits=re.search(r"^https://wa\.me/([1-9][0-9]{7,14})$",str(contact.get("whatsappUrl") or ""))
 value=digits.group(1) if digits else "8615395897937"
 display=str(contact.get("phoneDisplay") or "").strip()
 if display and re.sub(r"\D","",display)==value and display.startswith("+"):
  return display
 if value.startswith("86") and len(value)==13:
  return "+86 "+value[2:5]+" "+value[5:9]+" "+value[9:]
 return "+"+value


def footer():
 links=''.join('<p><a href="'+uri+'">'+e(label)+'</a></p>' for label,uri in category_links())
 result=render_template("footer",PRODUCT_LINKS=links,WHATSAPP_NUMBER=e(whatsapp_display_number()))
 footer_config=BRAND_CONFIG.get("footer") or {}
 identity=BRAND_CONFIG.get("identity") or {}
 brand_name=str(identity.get("displayName","")).strip()
 if brand_name and brand_name!="XUYI Bottles":
  result=result.replace("XUYI<small>BOTTLES</small>",e(brand_name),1)
  result=result.replace("© 2026 XUYI Bottles", "© 2026 "+e(brand_name),1)
 if footer_config.get("about"):
  result=result.replace("Factory-backed plastic water bottles for wholesale, branding and OEM/ODM projects.",
                        e(str(footer_config["about"])[:1000]),1)
 contact=BRAND_CONFIG.get("contact") or {}
 if contact.get("email"):
  email=str(contact["email"]).strip()
  if re.fullmatch(r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+",email):
   result=result.replace("Janey@xuyibottles.com",e(email))
 if contact.get("whatsappUrl") and str(contact["whatsappUrl"]).startswith("https://wa.me/"):
  result=result.replace("https://wa.me/8615395897937",e(str(contact["whatsappUrl"])))
 return result

def page(title,description,body,canonical=None,blog_pager=False):
 # The release gate defaults to noindex until business approval. Once explicitly
 # enabled, all public locales inherit the same indexable head from this template.
 head=render_template("head",TITLE=e(title),DESCRIPTION=e(description)[:220],ASSET_VERSION=ASSET_VERSION)
 if blog_pager:
  # Blog-only shared source component; the English D1 runtime and all four
  # localized builds inherit this exact head. Never patch generated HTML.
  pager='<link rel="stylesheet" href="/assets/blog-pagination.css"><script defer src="/assets/blog-pagination.js"></script>'
  head=head.replace('</head>',pager+'</head>',1)
 if INDEXING_APPROVED:
  head=head.replace('<meta name="robots" content="noindex,nofollow">',
                    '<meta name="robots" content="index,follow">',1)
  rail=render_template("sidebar",ICON_FORM=ICONS["form"],ICON_MAIL=ICONS["mail"],ICON_WHATSAPP=ICONS["whatsapp"],ICON_TOP=ICONS["top"])
  return render_template("shell",HEAD=head,HEADER=header(),SIDEBAR=rail,BODY=body,FOOTER=footer())

def intro(crumb,title,subtitle=""):
 return render_template("page-intro",CRUMB=e(crumb),TITLE=e(title),SUBTITLE=e(subtitle))

