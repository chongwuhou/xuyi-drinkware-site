"""Stable command entrypoint for the XUYI static build."""

from site_build_pipeline import generate
# Stable compatibility exports for existing maintenance scripts and tests.
# Implementation stays in the canonical page-builder module.
from site_page_builders import (
    blog_index,
    blog_index_rows,
    catalog,
    contact,
    features,
    sec,
    steps,
)


if __name__ == "__main__":
    generate()
