"""Historical Blog registry used only by migration and offline audit tests.

Published content, translations, ordering and SEO are authoritative in D1/CMS;
production renderers must not import this module.
"""
import json
from pathlib import Path

SOURCE_NAMES = tuple(
    f"archive/blog-migration-20261202/blog-guides-{part:02d}.json"
    for part in range(1, 8)
)

def load_guides(root):
    seen = set()
    posts = []
    for name in SOURCE_NAMES:
        source = Path(root) / "data" / name
        if not source.is_file():
            raise FileNotFoundError(f"Missing canonical Blog source: {source}")
        payload = json.loads(source.read_text(encoding="utf-8"))
        rows = payload if isinstance(payload, list) else [payload]
        for post in rows:
            if not isinstance(post, dict) or not all(
                isinstance(post.get(k), str) and post[k].strip()
                for k in ("slug", "title", "description")
            ):
                raise ValueError("Invalid Blog source " + str(source))
            if post["slug"] in seen:
                raise ValueError("Duplicate Blog slug " + post["slug"])
            seen.add(post["slug"])
            posts.append(post)
    return posts
