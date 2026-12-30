#!/usr/bin/env python3
"""Guarded, pre-build repair for the 2026-12-30 localized Blog descriptions.

The normal Blog batch has already been committed to D1/R2. This bounded repair
uses the existing conditional page-translation endpoint so a failed static
build can be resumed without republishing the batch. It changes only the four
known duplicate descriptions when the raw D1 row still has the reviewed old
value; any owner-edited row is preserved.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

ORIGIN = os.environ.get("SITE_ORIGIN", "https://xuyibottles.com").rstrip("/")
TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")
PAGE_SIZE = 200

PATCHES = {
    ("/blog/what-should-buyers-confirm-about-custom-water-bottle-mold-ownership-before-tooling-costs/", "ru"): (
        "Практическое B2B-руководство для проверки поставщика, образца и доказательств до оптового заказа.",
        "Практический B2B-чек-лист: что проверить в объёме работ, праве собственности, хранении, образцах и переносе формы до оплаты оснастки.",
    ),
    ("/blog/what-should-buyers-confirm-about-custom-water-bottle-mold-ownership-before-tooling-costs/", "tr"): (
        "OEM ve toptan siparişlerde tedarikçi, numune ve kanıtları kontrol etmek için pratik B2B rehberi.",
        "Özel su şişesi kalıbı için ödeme yapmadan önce kapsamı, mülkiyeti, saklamayı, numuneyi ve devir şartlarını kontrol eden B2B liste.",
    ),
    ("/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/", "ru"): (
        "Практическое B2B-руководство для проверки поставщика, образца и доказательств до оптового заказа.",
        "Практический B2B-чек-лист для проверки бутылки, аксессуаров, макета, кода, комплектации и короба до массовой печати.",
    ),
    ("/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/", "tr"): (
        "OEM ve toptan siparişlerde tedarikçi, numune ve kanıtları kontrol etmek için pratik B2B rehberi.",
        "Seri baskıdan önce şişe, aksesuar, artwork, kod alanı, koli içeriği ve master koliyi kontrol eden B2B ambalaj listesi.",
    ),
}


def request_json(path: str, payload: dict | None = None) -> dict:
    if not TOKEN:
        raise RuntimeError("CLOUDFLARE_API_TOKEN is required")
    body = None if payload is None else json.dumps(
        payload, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    headers = {
        "Authorization": "Bearer " + TOKEN,
        "Accept": "application/json",
        "Cache-Control": "no-store",
        "User-Agent": "XUYI-Blog-Meta-Repair/1.0",
        "x-xuyi-publish-intent": "explicit-owner-approval",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        ORIGIN + path,
        data=body,
        method="GET" if body is None else "POST",
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:1200]
        raise RuntimeError(f"{path} returned HTTP {error.code}: {detail}") from error
    if not isinstance(result, dict):
        raise RuntimeError(f"{path} returned invalid JSON")
    if result.get("error"):
        raise RuntimeError(f"{path} failed: {result['error']}")
    return result


def read_rows() -> list[dict]:
    rows: list[dict] = []
    offset = 0
    while True:
        page = request_json(
            f"/api/admin/page-translations?raw=1&limit={PAGE_SIZE}&offset={offset}"
        )
        batch = page.get("items") or []
        if not isinstance(batch, list):
            raise RuntimeError("page-translations returned a non-list items field")
        rows.extend(item for item in batch if isinstance(item, dict))
        if len(batch) < PAGE_SIZE:
            return rows
        offset += PAGE_SIZE


def prepare_change(item: dict) -> tuple[str, dict | None]:
    route = str(item.get("route") or "")
    locale = str(item.get("locale") or "").lower()
    plan = PATCHES.get((route, locale))
    if plan is None:
        return "not-targeted", None
    content = item.get("content")
    raw = item.get("rawJson")
    if not isinstance(content, dict) or not isinstance(raw, str):
        raise RuntimeError(f"Missing raw D1 translation for {route}|{locale}")
    current = str(content.get("description") or "")
    old, new = plan
    if current == new:
        return "already-correct", None
    if current != old:
        return "skipped-owner-edited", None
    next_content = dict(content)
    next_content["description"] = new
    return "changed", {
        "route": route,
        "locale": locale,
        "expectedRaw": raw,
        "next": next_content,
    }


def main() -> None:
    rows = read_rows()
    targets = {(item.get("route"), str(item.get("locale") or "").lower()): item for item in rows}
    changes = []
    states = {}
    for key in PATCHES:
        item = targets.get(key)
        if item is None:
            raise RuntimeError(f"Target translation row missing: {key[0]}|{key[1]}")
        state, change = prepare_change(item)
        states[f"{key[0]}|{key[1]}"] = state
        if change:
            changes.append(change)
    if changes:
        result = request_json(
            "/api/admin/page-translations",
            {"action": "conditional-source-migration", "changes": changes},
        )
        if result.get("success") is not True or int(result.get("changed") or 0) != len(changes):
            raise RuntimeError("Conditional Blog meta repair was not fully confirmed: " + json.dumps(result, ensure_ascii=False))
    after = read_rows()
    after_index = {(item.get("route"), str(item.get("locale") or "").lower()): item for item in after}
    for key in PATCHES:
        item = after_index.get(key)
        state, _ = prepare_change(item or {})
        if state == "changed":
            raise RuntimeError(f"Target description was not read back as corrected: {key[0]}|{key[1]}")
    print("XUYI_BLOG_META_DESCRIPTION_REPAIR", json.dumps({"states": states, "changed": len(changes)}, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
