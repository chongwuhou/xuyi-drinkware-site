"""D1-owned Blog media alignment; no repository cover fallback is allowed."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from blog_media_source import blog_cover_from_cms_source, article_social_image_from_cms_source

post = {"slug": "owner-guide", "title": "Owner guide", "cover": "/media/blog/d1-cover.webp", "coverAlt": "D1 approved cover"}
card = '<article class="news-card"><a href="/blog/owner-guide/" class="news-card__image"><img src="/media/blog/old.webp" alt="old"></a></article>'
index = '<div class="blog-listing__grid">' + card + '</div>'
fixed = blog_cover_from_cms_source(index, "/blog/", "pt", posts={"owner-guide": post})
assert "/media/blog/d1-cover.webp" in fixed and "old.webp" not in fixed
assert blog_cover_from_cms_source(fixed, "/blog/", "pt", posts={"owner-guide": post}) == fixed
detail = '<div class="blog-detail__cover"><img src="/media/blog/old.webp" alt="old"></div>'
fixed_detail = blog_cover_from_cms_source(detail, "/blog/owner-guide/", "pt", post=post)
assert "/media/blog/d1-cover.webp" in fixed_detail and 'alt="D1 approved cover"' in fixed_detail
assert blog_cover_from_cms_source(detail, "/blog/owner-guide/", "pt", post=None) == detail
related = ('<article class="blog-related__item"><a href="/pt/blog/related-guide/">'
           '<img src="/media/blog/old-related.webp" alt="old"></a></article>')
related_fixed = blog_cover_from_cms_source(
    detail + related,
    "/blog/owner-guide/",
    "pt",
    post=post,
    posts={"owner-guide": post, "related-guide": {"slug": "related-guide", "cover": "/media/blog/related.webp", "title": "Related guide"}},
)
assert "/media/blog/related.webp" in related_fixed and "old-related.webp" not in related_fixed
page = ('<meta property="og:image" content="https://xuyibottles.com/media/blog/old.webp">'
        '<meta name="twitter:image" content="https://xuyibottles.com/media/blog/old.webp">'
        '<script type="application/ld+json">{"@context":"https://schema.org","@type":"BlogPosting","image":[]}</script>')
updated = article_social_image_from_cms_source(page, "/blog/owner-guide/", post=post)
assert updated.count("https://xuyibottles.com/media/blog/d1-cover.webp") == 3
assert article_social_image_from_cms_source(updated, "/blog/owner-guide/", post=post) == updated
print("XUYI_BLOG_MEDIA_D1_OWNER_PRIORITY_PASSED")
