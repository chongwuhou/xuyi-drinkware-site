"""Canonical HTML document envelope for the shared site shell."""

from __future__ import annotations

from site_render_context import ASSET_VERSION, INDEXING_APPROVED
from site_shell_contact import footer
from site_shell_navigation import ICONS, header
from site_template_render import e, render_template


def page(title, description, body, canonical=None, blog_pager=False, context=None, catalog=None):
    asset_version = context.asset_version if context is not None else ASSET_VERSION
    indexing_approved = context.indexing_approved if context is not None else bool(INDEXING_APPROVED)
    head = render_template("head", TITLE=e(title), DESCRIPTION=e(description)[:220], ASSET_VERSION=str(asset_version))
    if blog_pager:
        pager = '<link rel="stylesheet" href="/assets/blog-pagination.css"><script defer src="/assets/blog-pagination.js"></script>'
        head = head.replace("</head>", pager + "</head>", 1)
    if indexing_approved:
        head = head.replace('<meta name="robots" content="noindex,nofollow">', '<meta name="robots" content="index,follow">', 1)
        rail = render_template("sidebar", ICON_FORM=ICONS["form"], ICON_MAIL=ICONS["mail"], ICON_WHATSAPP=ICONS["whatsapp"], ICON_TOP=ICONS["top"])
    else:
        rail = ""
    return render_template("shell", HEAD=head, HEADER=header(context), SIDEBAR=rail, BODY=body, FOOTER=footer(context, catalog))


def intro(crumb, title, subtitle=""):
    return render_template("page-intro", CRUMB=e(crumb), TITLE=e(title), SUBTITLE=e(subtitle))


