#!/usr/bin/env python3
"""Emit the one-time complete catalog payload for the D1 migration endpoint.

This is a migration exporter, not a build input. It reads the currently
reviewed catalog projection only to create an idempotent payload for
``/api/admin/catalog-migration``. The endpoint is the only component allowed
to write the projection into D1.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if not os.environ.get("XUYI_BUILD_SNAPSHOT"):
    raise SystemExit("Refusing an incomplete catalog export: set XUYI_BUILD_SNAPSHOT to an authenticated D1 snapshot")

from catalog_repository import CAT, SERIES
from build_context import BUILD_STATE


def main() -> None:
    snapshot_models = {
        str(row.get("model"))
        for row in BUILD_STATE.get("products", [])
        if isinstance(row, dict) and row.get("model")
    }
    catalog_models = {str(model) for model in SERIES}
    missing = sorted(snapshot_models - catalog_models)
    if missing:
        raise SystemExit("Catalog export lost D1 models: " + ", ".join(missing))
    categories = [
        {
            "key": key,
            "label": value[0],
            "slug": value[1],
            "image": value[2],
            "description": value[3],
            "sortOrder": index,
        }
        for index, (key, value) in enumerate(CAT.items())
    ]
    records = []
    for sort_order, (model, source) in enumerate(SERIES.items()):
        catalog = dict(source)
        catalog["model"] = str(model)
        catalog["slug"] = str(catalog.get("slug") or model).lower()
        records.append({"model": str(model), "sortOrder": sort_order, "catalog": catalog})
    payload = {
        "site": "xuyi-drinkware-site",
        "schemaVersion": 1,
        "categories": categories,
        "records": records,
    }
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
