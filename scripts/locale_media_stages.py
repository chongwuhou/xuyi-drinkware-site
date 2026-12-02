"""Media-only source transformations for localized pages."""

from __future__ import annotations

import re

def ensure_blog_image_geometry(markup):
    """Give Blog body images deterministic geometry at the source boundary.

    Older translated D1 HTML may omit dimensions. Keep the approved image URL
    and copy intact, but make the shared renderer emit stable layout geometry.
    The detail cover is always eager; other article images keep their owner
    loading attribute and receive only missing dimensions.
    """
    def add_attr(tag, name, value):
        if re.search(r"\b" + re.escape(name) + r"\s*=", tag, re.I):
            return tag
        if tag.endswith("/>"):
            return tag[:-2] + " " + name + '="' + value + '"/>'
        return tag[:-1] + " " + name + '="' + value + '">'
    def cover(match):
        tag = match.group(1) + match.group(2) + match.group(3)
        tag = add_attr(tag, "width", "1200")
        tag = add_attr(tag, "height", "800")
        if re.search(r"\bloading\s*=", tag, re.I):
            tag = re.sub(r"\bloading\s*=\s*['\"][^'\"]*['\"]", 'loading="eager"', tag, count=1, flags=re.I)
        else:
            tag = add_attr(tag, "loading", "eager")
        return tag
    markup = re.sub(
        r'(<div\b[^>]*class=["\'][^"\']*\bblog-detail__cover\b[^"\']*["\'][^>]*>\s*<img\b)([^>]*)(>)',
        cover, markup, count=1, flags=re.I
    )
    def body_image(match):
        tag = match.group(0)
        return add_attr(add_attr(tag, "width", "1200"), "height", "800")
    return re.sub(r"<img\b[^>]*>", body_image, markup, flags=re.I)

