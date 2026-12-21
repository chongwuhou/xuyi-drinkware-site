"""The single structural contract shared by static and dynamic Blog readers."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTRACT = json.loads((ROOT / "contracts/blog-d1-record.json").read_text(encoding="utf-8"))
BLOG_PRIMARY_REFERENCE_ORIGINS = tuple(json.loads((ROOT / "contracts/blog-primary-reference-origins.json").read_text(encoding="utf-8"))["httpsOrigins"])
BLOG_D1_TABLE = CONTRACT["table"]
BLOG_D1_STATUS = CONTRACT["publishedStatus"]
BLOG_D1_ROW_FIELDS = tuple(CONTRACT["rowFields"])
BLOG_D1_SNAPSHOT_FIELDS = tuple(CONTRACT["snapshotFields"])
BLOG_D1_CONTENT_FIELDS = tuple(CONTRACT["contentFields"])
BLOG_D1_ORDER_SQL = ",".join(CONTRACT["order"])


def has_blog_d1_row_shape(row: object) -> bool:
    return isinstance(row, dict) and all(field in row for field in BLOG_D1_ROW_FIELDS)


def has_blog_d1_snapshot_shape(row: object) -> bool:
    """Validate the normalized record emitted by the JS D1 snapshot reader."""

    return isinstance(row, dict) and all(field in row for field in BLOG_D1_SNAPSHOT_FIELDS)


