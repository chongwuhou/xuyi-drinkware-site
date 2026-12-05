"""Metadata, chrome and safe-link stages for localized pages."""

from __future__ import annotations

import html
import json
import re
from urllib.parse import urlsplit

from locale_build_context import ORIGIN, ROOT, UI_TRANSLATIONS

def localize_structured_data(markup,locale,route,localized,fields,approved_routes,path_prefix=None):

    """Match JSON-LD to the reviewed language page, never the English source.

    Product identifiers, images and the global legal Organization remain

    untouched; only page-local language, URLs and human-facing text change.

    Untranslated FAQ answers are dropped rather than represented as reviewed.

    """

    own=ORIGIN+localized

    source=ORIGIN+route

    h1match=re.search(r'<h1\b[^>]*>(.*?)</h1>',fields["mainHtml"],re.S|re.I)

    heading=html.unescape(re.sub(r'<[^>]*>',' ',h1match.group(1))).strip() if h1match else ""

    heading=re.sub(r'\s+',' ',heading) or fields["title"].split(" | ",1)[0]

    ui=UI_TRANSLATIONS.get(locale,{})

    def localize_item(item):

        if not isinstance(item,dict):return item

        typ=item.get("@type")

        if typ in ("FAQPage","ItemList"):return None  # regenerate from visible translated page

        if typ=="Organization":return item  # One globally identifiable legal company.

        if typ in ("Product","BlogPosting","Service","WebPage"):

            for key in ("@id","url"):

                if isinstance(item.get(key),str) and item[key].startswith(source):

                    item[key]=own+item[key][len(source):]

            if isinstance(item.get("mainEntityOfPage"),dict):

                x=item["mainEntityOfPage"]

                if isinstance(x.get("@id"),str) and x["@id"].startswith(source):

                    x["@id"]=own+x["@id"][len(source):]

            elif item.get("mainEntityOfPage")==source:item["mainEntityOfPage"]=own

            item["inLanguage"]=locale

            if typ=="BlogPosting":item["headline"]=fields["title"]

            else:item["name"]=heading

            item["description"]=fields["description"]

        if typ=="BreadcrumbList":

            for crumb in item.get("itemListElement",[]):

                value=crumb.get("item","")

                if not isinstance(value,str) or not value.startswith(ORIGIN+"/"):continue

                original_route=value[len(ORIGIN):]

                if original_route in approved_routes:

                    crumb["item"]=ORIGIN+"/"+(path_prefix or locale)+original_route

                    if original_route=="/":crumb["name"]=ui.get("Home",crumb.get("name","Home"))

                    elif original_route==route:crumb["name"]=heading

                    elif original_route=="/products/":crumb["name"]=ui.get("Products",crumb.get("name","Products"))

                    elif original_route=="/blog/":crumb["name"]=ui.get("Blog",crumb.get("name","Blog"))

        return item

    def replace(match):

        try:data=json.loads(match.group(1))

        except (ValueError,TypeError) as exc:raise RuntimeError("Invalid source JSON-LD: "+route) from exc

        if not isinstance(data,dict):raise RuntimeError("JSON-LD root must be an object: "+route)

        if isinstance(data.get("@graph"),list):

            data["@graph"]=[v for raw in data["@graph"] if (v:=localize_item(raw)) is not None]

        else:

            data=localize_item(data)

            if data is None:return ""

        return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")+'</script>'

    return re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>',replace,markup)

def translate_chrome(chunk,locale,ui_override=None):

    mappings={**UI_TRANSLATIONS.get(locale,{})}

    if isinstance(ui_override,dict):

        mappings.update({key:value for key,value in ui_override.items()

                         if key in mappings and isinstance(value,str) and value.strip()})

    # Translate exact shared header/footer text and human-facing alt,

    # aria-label, placeholder and title values. Never edit href/src/IDs.

    def replace(match):

        content=match.group(1)

        leading=content[:len(content)-len(content.lstrip())]

        trailing=content[len(content.rstrip()):]

        value=html.unescape(content.strip())

        translated=mappings.get(value)

        if not translated:return match.group(0)

        return ">"+leading+html.escape(translated)+trailing+"<"

    chunk=re.sub(r">([^<>]+)<",replace,chunk)

    def attribute(match):

        old=html.unescape(match.group(2))

        translated=mappings.get(old)

        if not translated:return match.group(0)

        return match.group(1)+'="'+html.escape(translated,quote=True)+'"'

    return re.sub(r'\b(aria-label|alt|placeholder|title)="([^"]*)"',attribute,chunk)

def valid_route(route):

    return isinstance(route,str) and (route=="/" or re.fullmatch(r"/(?:[a-z0-9_-]+/)+",route) is not None)

def swap_meta(page,name,value):

    tag='<meta name="'+name+'" content="'

    return re.sub(re.escape(tag)+r'[^"]*">',tag+html.escape(value,quote=True)+'">',page,count=1)

def localize_verified_links(markup, locale, path_prefix, published_routes):

    """Keep navigation on the current locale only where approved pages exist.

    Unknown targets intentionally fall back to the English source page; never

    create translated-looking links that lead to a 404 or an unreviewed page.

    """

    prefix = "/" + path_prefix.strip("/")

    def replace(match):

        raw = html.unescape(match.group(2))

        parts = urlsplit(raw)

        canonical_path = parts.path
        if prefix != "/" and canonical_path.startswith(prefix + "/"):
            # Older reviewed HTML can contain a locale-prefixed target.  The
            # current locale is the only prefix this stage owns; normalize it
            # before checking the D1-approved canonical route set.
            canonical_path = canonical_path[len(prefix):] or "/"

        if not raw.startswith("/") or raw.startswith("//"):

            return match.group(0)

        if canonical_path not in published_routes:
            # A localized-looking legacy link must never become a localized
            # 404.  Keep the real English route when the current locale has
            # no reviewed D1 page for that target.
            if canonical_path != parts.path and canonical_path.startswith("/"):
                target = canonical_path
                if parts.query: target += "?" + parts.query
                if parts.fragment: target += "#" + parts.fragment
                return match.group(1) + html.escape(target, quote=True) + match.group(3)
            return match.group(0)

        target = prefix + canonical_path

        if parts.query: target += "?" + parts.query

        if parts.fragment: target += "#" + parts.fragment

        return match.group(1) + html.escape(target, quote=True) + match.group(3)

    return re.sub(r'(<a\b[^>]*?\bhref=")([^"]+)(")', replace, markup, flags=re.I)

CONTACT_FORM_TRANSLATIONS = json.loads(
    (ROOT / "data/contact-form-translations.json").read_text(encoding="utf-8")
)

def localized_contact_body(original, translated_body, locale):

    """Use the SAME inquiry form fields as English, with translated labels.

    The D1 page translation contains safe static HTML, intentionally without

    a <form>. This build-stage component restores the shared form structure

    without granting D1 untrusted translations the ability to inject forms.

    The existing front-end + server SMTP readiness gates remain authoritative.

    """

    original_body=original.split('<main id="main-content">',1)[1].split("</main>",1)[0]

    english=re.search(r'<form class="form" id="inquiry"[\s\S]*?</form>',original_body)

    if not english:raise RuntimeError("English contact form missing")

    form=english.group(0)

    translations=CONTACT_FORM_TRANSLATIONS[locale]

    # Make stable option values independent of their translated visible text.

    form=re.sub(r'<option>([^<]+)</option>',

        lambda m:'<option value="'+html.escape(html.unescape(m.group(1)),quote=True)+'">'+m.group(1)+'</option>',form)

    def translate_node(match):

        source=html.unescape(match.group(1).strip())

        if not source or source not in translations:return match.group(0)

        original_text=match.group(1)

        before=original_text[:len(original_text)-len(original_text.lstrip())]

        after=original_text[len(original_text.rstrip()):]

        return '>'+before+html.escape(translations[source])+after+'<'

    form=re.sub(r'>([^<>]+)<',translate_node,form)

    form=re.sub(r'(aria-label|placeholder)="([^"]+)"',

        lambda m:m.group(1)+'="'+html.escape(translations.get(html.unescape(m.group(2)),html.unescape(m.group(2))),quote=True)+'"',form)

    # Remove the earlier machine-translation fallback block, not the bilingual

    # company contacts, their data-site-* attributes, or the surrounding grid.

    fallback=r'<section class="section"><div class="shell"><h2>[\s\S]*?</section>(?=</div></div></section>\s*$)'

    updated,count=re.subn(fallback,lambda _:form,translated_body,count=1)

    if count!=1:raise RuntimeError("Localized contact fallback block mismatch for "+locale)

    # The D1-reviewed foreign-language body predates the visible-number design.

    # Reuse the actual English contact number without changing the approved

    # translation or weakening the safe-form/HTML checks.

    source=re.search(r'<a\b(?=[^>]*\bdata-site-whatsapp-number\b)[^>]*>([^<]+)</a>',original_body)

    number=re.search(r'\+\d[\d ]{7,}',html.unescape(source.group(1))) if source else None

    if not number:raise RuntimeError("English contact WhatsApp number missing")

    def add_number(match):

        attrs=match.group(1)

        if "data-site-whatsapp-number" not in attrs:attrs+=" data-site-whatsapp-number"

        label=match.group(2).rstrip()

        arrow=" →" if label.endswith("→") else ""

        if arrow:label=label[:-1].rstrip()

        return attrs+">"+label+" · "+html.escape(number.group(0).strip())+arrow+"</a>"

    updated,count=re.subn(r'(<a\b(?=[^>]*\bdata-site-whatsapp\s)[^>]*)(?:>)([^<]+)</a>',add_number,updated,count=1)

    if count!=1:raise RuntimeError("Translated contact WhatsApp link missing: "+locale)

    return updated

