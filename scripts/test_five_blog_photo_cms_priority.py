"""Regression alias for the D1-owned Blog media contract."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from blog_media_source import blog_cover_from_cms_source

posts = {
    f"guide-{index}": {
        "slug": f"guide-{index}",
        "title": f"D1 guide {index}",
        "cover": f"/media/blog/d1-cover-{index}.webp",
        "coverAlt": f"D1 guide {index} cover",
    }
    for index in range(1, 6)
}
cards = "".join(
    f'<article class="news-card"><a href="/blog/{slug}/" class="news-card__image">'
    f'<img src="/media/blog/old-{index}.webp" alt="old"></a></article>'
    for index, slug in enumerate(posts, 1)
)
page = '<section class="section blog-listing"><div class="shell"><div class="blog-listing__grid">' + cards + '</div></div></section>'
updated = blog_cover_from_cms_source(page, "/blog/", "ru", posts=posts)
for index in range(1, 6):
    assert f"/media/blog/d1-cover-{index}.webp" in updated
assert blog_cover_from_cms_source(updated, "/blog/", "ru", posts=posts) == updated
print("XUYI_FIVE_BLOG_PHOTOS_D1_COVER_CONTRACT_PASSED")
