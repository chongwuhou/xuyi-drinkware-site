"""Canonical D1-backed header and navigation renderer.

This module owns menu data shaping and desktop/mobile navigation markup.
Document envelopes and contact/footer markup live in sibling shell modules.
"""

from __future__ import annotations

import json

from build_context import BRAND_CONFIG as _LEGACY_BRAND_CONFIG, BUILD_STATE as _LEGACY_BUILD_STATE, ROOT
from locale_registry import approved_locales
from site_template_render import e, photo, render_template

BUILD_STATE = _LEGACY_BUILD_STATE
BRAND_CONFIG = _LEGACY_BRAND_CONFIG


def _legacy_navigation_defaults():
    data = json.loads((ROOT / "data/site-navigation-defaults.json").read_text(encoding="utf-8"))
    if data.get("schemaVersion") != 1:
        raise ValueError("Unsupported navigation defaults")
    return data


class _LazyNavigationValue:
    def __init__(self, key):
        self.key = key

    def _value(self):
        data = _legacy_navigation_defaults()
        if self.key == "productColumns":
            return [
                (group["heading"], group["image"], [(link["label"], link["url"]) for link in group["links"]])
                for group in data["productColumns"]
            ]
        return {
            name: [(link["label"], link["url"]) for link in links]
            for name, links in data["miniMenus"].items()
        }

    def __iter__(self): return iter(self._value())
    def __len__(self): return len(self._value())
    def __getitem__(self, key): return self._value()[key]


PRODUCT_COLUMNS = _LazyNavigationValue("productColumns")
MINI_MENUS = _LazyNavigationValue("miniMenus")


def navigation_config(context=None):
    if context is not None:
        config = getattr(context, "navigation_config", {}) or {}
        if isinstance(config, dict) and config.get("productColumns") and config.get("miniMenus"):
            return config
        rows = context.state.get("navigation", []) if isinstance(context.state, dict) else []
        product_links, mini = [], {"Capabilities": [], "Why Us": []}
        for row in rows:
            if not isinstance(row, dict): continue
            parent = str(row.get("parent_id") or row.get("parentId") or "")
            item = (str(row.get("label") or ""), str(row.get("url") or ""))
            if parent == "products": product_links.append(item)
            elif parent in ("capabilities", "why-us"):
                mini["Capabilities" if parent == "capabilities" else "Why Us"].append(item)
        return {
            "productColumns": [{"heading": "Drinkware Collections", "image": "/assets/curated-hd/gradient-sports.webp",
                                "links": [{"label": label, "url": url} for label, url in product_links]}],
            "miniMenus": {key: [{"label": label, "url": url} for label, url in values] for key, values in mini.items()},
        }
    return _legacy_navigation_defaults()


def shell_inputs(context=None):
    if context is not None:
        return context.state, context.brand_config, context.languages, navigation_config(context)
    return BUILD_STATE, BRAND_CONFIG, approved_locales(BUILD_STATE), navigation_config()


def category_links(context=None, catalog=None):
    if catalog is None:
        from catalog_repository import load_catalog
        if context is None:
            from catalog_repository import compatibility_catalog
            catalog = compatibility_catalog()
        else:
            catalog = load_catalog(context)
    state, _, _, _ = shell_inputs(context)
    nav = {row.get("url"): row.get("label") for row in state.get("navigation", []) if isinstance(row, dict)}
    return [(nav.get("/collections/" + value[1] + "/") or value[0], "/collections/" + value[1] + "/") for value in catalog.CAT.values()]


ICONS = {
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m16 16 5 5"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
    "form": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/><path d="m14 17 2 2 4-4"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h5l1 5-2 2a15 15 0 0 0 4 4l2-2 5 1v5l-2 3C9 19 5 15 3 6z"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.4 3.6A11.6 11.6 0 0 0 2.6 17.7L1 23l5.4-1.6A11.6 11.6 0 0 0 20.4 3.6Z"/><path d="M8.1 7.1c-.4.2-1.5 1.5-1 3.4.7 2.9 3.6 5.7 6.2 6.5 1.6.5 3.3-.7 3.5-1.3l-2.4-1.4-1.2 1.1c-1.9-.7-3.2-2-4.1-4l1-1.2-1.4-2.9Z"/></svg>',
    "top": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 14 7-7 7 7"/></svg>',
    "chevron": '<svg class="chevron" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 9 7 7 7-7"/></svg>',
}


def header(context=None):
    state, brand, languages, menu_config = shell_inputs(context)
    product_columns = [(group["heading"], group["image"], [(link["label"], link["url"]) for link in group["links"]])
                       for group in menu_config.get("productColumns", [])]
    mini_menus = {name: [(link["label"], link["url"]) for link in links] for name, links in menu_config.get("miniMenus", {}).items()}
    if len(product_columns) != 4 and context is not None:
        product_columns = product_columns or [("Drinkware Collections", "/assets/curated-hd/gradient-sports.webp", [("All Drinkware Models", "/products/")])]
    defaults = ["Home", "Products", "Capabilities", "About", "Why Us", "Blog", "FAQ", "Contact Us"]
    top_urls = {"Home": "/", "Products": "/products/", "Capabilities": "/capabilities/", "About": "/about/", "Why Us": "/why-us/", "Blog": "/blog/", "FAQ": "/faq/", "Contact Us": "/contact/"}
    nav_rows = state.get("navigation", [])

    def custom_children(parent):
        rows = [row for row in nav_rows if isinstance(row, dict) and row.get("parent_id") == parent]
        rows.sort(key=lambda row: (int(row.get("sort_order", 999)), str(row.get("id", ""))))
        return rows

    def safe_extra(row):
        url = str(row.get("url") or "")
        if not (url.startswith("/") and not url.startswith("//") or url.startswith(("https://", "mailto:", "tel:"))): return ""
        if any(c in url for c in ("<", ">", '"', "'", "\\", "\n", "\r")): return ""
        label = e(str(row.get("label") or "").strip()[:80])
        if not label: return ""
        target = ' target="_blank" rel="noopener noreferrer"' if bool(row.get("new_window", row.get("newWindow", False))) else ""
        return '<a href="' + e(url) + '"' + target + ">" + label + "</a>"

    by_url = {row.get("url"): row for row in nav_rows if isinstance(row, dict)}
    labels = {name: (by_url.get(url, {}).get("label") or name) for name, url in top_urls.items()}
    sorted_names = [name for name in defaults if top_urls[name] in by_url and not by_url[top_urls[name]].get("parent_id")]
    if sorted_names: sorted_names.sort(key=lambda name: (int(by_url[top_urls[name]].get("sort_order", 999)), defaults.index(name)))
    else: sorted_names = defaults
    if "FAQ" not in sorted_names: sorted_names.append("FAQ")

    nav_parts = {}
    for name in defaults:
        if name == "Home": nav_parts[name] = '<a class="nav__link" href="/">Home</a>'
        elif name in ("About", "Blog", "FAQ", "Contact Us"):
            uri = {"About": "/about/", "Blog": "/blog/", "FAQ": "/faq/", "Contact Us": "/contact/"}[name]
            nav_parts[name] = '<a class="nav__link" href="' + uri + '">' + name + "</a>"
        elif name == "Products":
            cols = []
            for group, image, links in product_columns:
                heading = '<a class="mega__heading" href="' + e(links[0][1]) + '">' + e(group) + "</a>"
                pic = '<a class="mega__image" href="' + e(links[0][1]) + '">' + photo(image, "XUYI " + group + " catalog photo") + "</a>"
                body = ''.join('<a href="' + e(uri) + '">' + e(by_url.get(uri, {}).get('label') or label) + "</a>" for label, uri in links)
                column = '<div class="mega__column">' + heading + pic + '<div class="mega__links">' + body + "</div>"
                if group == "OEM & Wholesale":
                    known_urls = {uri for _, _, items in product_columns for _, uri in items}
                    extra = "".join(safe_extra(row) for row in custom_children("products") if row.get("url") not in known_urls)
                    if extra: column += '<div class="mega__links mega__links--custom">' + extra + "</div>"
                cols.append(column + "</div>")
            submenu = '<div class="mega" id="menu-products"><div class="mega__grid">' + ''.join(cols) + "</div></div>"
            nav_parts[name] = '<div class="nav__drop nav__drop--mega"><button class="nav__toggle" data-mega-toggle type="button" aria-expanded="false" aria-controls="menu-products">Products' + ICONS["chevron"] + "</button>" + submenu + "</div>"
        else:
            items = ''.join('<a href="' + e(uri) + '">' + e(by_url.get(uri, {}).get('label') or label) + "</a>" for label, uri in mini_menus.get(name, []))
            known_urls = {uri for _, uri in mini_menus.get(name, [])}
            parent = {"Capabilities": "capabilities", "Why Us": "why-us"}[name]
            items += "".join(safe_extra(row) for row in custom_children(parent) if row.get("url") not in known_urls)
            menu_id = "menu-" + name.lower().replace(" ", "-")
            nav_parts[name] = '<div class="nav__drop nav__drop--mini"><button class="nav__toggle" data-mega-toggle type="button" aria-controls="' + menu_id + '" aria-expanded="false">' + name + ICONS["chevron"] + '</button><div class="mini-menu" id="' + menu_id + '">' + items + "</div></div>"

    desktop, mobile_parts = [], {"Home": '<a href="/">' + e(labels["Home"]) + "</a>"}
    for key in sorted_names:
        markup = nav_parts[key]; label = labels[key]
        if key in ("Products", "Capabilities", "Why Us"): markup = markup.replace(key + ICONS["chevron"], e(label) + ICONS["chevron"], 1)
        else: markup = markup.replace(">" + key + "</a>", ">" + e(label) + "</a>", 1)
        desktop.append(markup)
    groups = []
    for group, image, links in product_columns:
        item = '<div class="mobile-nav__group"><div class="mobile-nav__group-title">' + photo(image, group + " plastic bottles") + "<strong>" + e(group) + "</strong></div>" + ''.join('<a href="' + e(uri) + '">' + e(by_url.get(uri, {}).get('label') or label) + "</a>" for label, uri in links)
        if group == "OEM & Wholesale":
            known_urls = {uri for _, _, items in product_columns for _, uri in items}
            item += "".join(safe_extra(row) for row in custom_children("products") if row.get("url") not in known_urls)
        groups.append(item + "</div>")
    mobile_parts["Products"] = '<details><summary>' + e(labels["Products"]) + "</summary>" + ''.join(groups) + "</details>"
    for name in ("Capabilities", "Why Us"):
        submenu = ''.join('<a href="' + e(uri) + '">' + e(by_url.get(uri, {}).get('label') or label) + "</a>" for label, uri in mini_menus.get(name, []))
        known_urls = {uri for _, uri in mini_menus.get(name, [])}
        submenu += "".join(safe_extra(row) for row in custom_children({"Capabilities": "capabilities", "Why Us": "why-us"}[name]) if row.get("url") not in known_urls)
        mobile_parts[name] = '<details><summary>' + e(labels[name]) + "</summary>" + submenu + "</details>"
    for name in ("About", "Blog", "FAQ", "Contact Us"): mobile_parts[name] = '<a href="' + top_urls[name] + '">' + e(labels[name]) + "</a>"
    custom_top = sorted((row for row in nav_rows if isinstance(row, dict) and not row.get("parent_id") and row.get("url") not in top_urls.values()), key=lambda row: (int(row.get("sort_order", 999)), str(row.get("id", ""))))
    combined = []
    for name in sorted_names:
        row = by_url.get(top_urls[name], {})
        combined.append((int(row.get("sort_order", defaults.index(name) * 10 + 10)), defaults.index(name), nav_parts[name], mobile_parts[name]))
    for row in custom_top:
        markup = safe_extra(row)
        if markup: combined.append((int(row.get("sort_order", 999)), 100 + len(combined), '<a class="nav__link"' + markup.removeprefix("<a"), markup))
    combined.sort(key=lambda item: (item[0], item[1]))
    mobile = "".join(item[3] for item in combined) + '<a href="/request-sample/">Request Sample</a><a href="/contact/#inquiry">Instant Quote →</a>'
    identity = brand.get("identity") or {}; brand_name = str(identity.get("displayName") or "").strip()
    logo_name = e(brand_name) if brand_name and brand_name != "XUYI Bottles" else "XUYI<small>BOTTLES</small>"
    top_name = e(brand_name) if brand_name and brand_name != "XUYI Bottles" else "XUYI"
    top = '<div class="topbar"><div class="shell topbar__inner"><a href="/about/" aria-label="XUYI company">' + top_name + ' · Taizhou, China</a><a href="/request-sample/">Request Sample</a><a href="/contact/#inquiry">Contact</a></div></div>'
    logo = '<a href="/" class="logo" aria-label="XUYI Bottles home">' + logo_name + "</a>"
    locale_options = "".join('<option value="' + e(lang["code"]) + '">' + e(lang["nativeName"]) + "</option>" for lang in languages)
    actions = '<div class="header__actions"><select class="language-switch" data-language-switch aria-label="Choose language">' + locale_options + '</select><button class="icon-button" id="search-toggle" aria-label="Search products" aria-expanded="false" type="button">' + ICONS["search"] + '</button><a class="button header__quote" href="/contact/#inquiry">Instant Quote</a><button class="icon-button menu-button" id="mobile-menu" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-navigation" type="button">' + ICONS["menu"] + '<span class="menu-label">Menu</span></button></div>'
    search = '<div id="search-panel" class="search-panel"><form class="shell search-panel__form" action="/products/" method="get"><input type="search" name="q" placeholder="Search product model or type…" aria-label="Search product models"><button class="button" type="submit">Search →</button></form></div>'
    from home_source_image_geometry import source_image_geometry
    return source_image_geometry(render_template("header", TOPBAR=top, LOGO=logo, NAV_DESKTOP=''.join(item[2] for item in combined), ACTIONS=actions, SEARCH=search, NAV_MOBILE=mobile), "/", "en")


