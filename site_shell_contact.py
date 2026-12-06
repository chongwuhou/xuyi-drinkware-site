"""Canonical contact and footer renderer for the shared site shell."""

from __future__ import annotations

import re

from site_shell_navigation import category_links, shell_inputs
from site_template_render import e, render_template


def whatsapp_display_number(context=None):
    contact = shell_inputs(context)[1].get("contact") or {}
    digits = re.search(r"^https://wa\.me/([1-9][0-9]{7,14})$", str(contact.get("whatsappUrl") or ""))
    value = digits.group(1) if digits else "8615395897937"
    display = str(contact.get("phoneDisplay") or "").strip()
    if display and re.sub(r"\D", "", display) == value and display.startswith("+"):
        return display
    if value.startswith("86") and len(value) == 13:
        return "+86 " + value[2:5] + " " + value[5:9] + " " + value[9:]
    return "+" + value


def footer(context=None, catalog=None):
    _, brand, _, _ = shell_inputs(context)
    links = "".join('<p><a href="' + uri + '">' + e(label) + "</a></p>" for label, uri in category_links(context, catalog))
    result = render_template("footer", PRODUCT_LINKS=links, WHATSAPP_NUMBER=e(whatsapp_display_number(context)))
    footer_config = brand.get("footer") or {}
    identity = brand.get("identity") or {}
    brand_name = str(identity.get("displayName", "")).strip()
    if brand_name and brand_name != "XUYI Bottles":
        result = result.replace("XUYI<small>BOTTLES</small>", e(brand_name), 1)
        result = result.replace("© 2026 XUYI Bottles", "© 2026 " + e(brand_name), 1)
    if footer_config.get("about"):
        result = result.replace("Factory-backed plastic water bottles for wholesale, branding and OEM/ODM projects.", e(str(footer_config["about"])[:1000]), 1)
    contact = brand.get("contact") or {}
    if contact.get("email"):
        email = str(contact["email"]).strip()
        if re.fullmatch(r"[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+", email):
            result = result.replace("Janey@xuyibottles.com", e(email))
    if contact.get("whatsappUrl") and str(contact["whatsappUrl"]).startswith("https://wa.me/"):
        result = result.replace("https://wa.me/8615395897937", e(str(contact["whatsappUrl"])))
    return result


