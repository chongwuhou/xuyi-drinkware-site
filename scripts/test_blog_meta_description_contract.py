#!/usr/bin/env python3
"""Pure guard tests for the bounded localized Blog description repair."""

from scripts.repair_blog_meta_descriptions import PATCHES, prepare_change


def main() -> None:
    route = "/blog/what-should-buyers-confirm-about-custom-water-bottle-mold-ownership-before-tooling-costs/"
    locale = "ru"
    old, new = PATCHES[(route, locale)]
    base = {"route": route, "locale": locale, "rawJson": "{\"description\":\"old\"}", "content": {"title": "keep", "description": old, "mainHtml": "<p>keep</p>"}}
    state, change = prepare_change(base)
    assert state == "changed"
    assert change["next"]["description"] == new
    assert change["next"]["mainHtml"] == "<p>keep</p>"
    state, change = prepare_change({**base, "content": {**base["content"], "description": new}})
    assert state == "already-correct" and change is None
    state, change = prepare_change({**base, "content": {**base["content"], "description": "人工已审核的俄语描述"}})
    assert state == "skipped-owner-edited" and change is None
    print("XUYI_BLOG_META_DESCRIPTION_CONTRACT_PASSED")


if __name__ == "__main__":
    main()
