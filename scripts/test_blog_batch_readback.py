"""A kept R2 object must match the reviewed public bytes before D1 mutation."""
import hashlib
import io
from email.message import Message
from unittest.mock import patch
from blog_batch_transport import verify_reviewed_catalog, verify_reviewed_media

body = b"x" * 31000
digest = hashlib.sha256(body).hexdigest()
media = [{"path": "/media/blog/review-proof.webp", "sha256": digest}]

class PublicImage(io.BytesIO):
    def __init__(self, request, data, mime):
        super().__init__(data)
        self.status = 200
        self.headers = Message()
        self.headers["Content-Type"] = mime
        self.url = request.full_url
        assert not request.has_header("Authorization")
    def geturl(self): return self.url

def reader(data, mime):
    return lambda request, timeout: PublicImage(request, data, mime)

verify_reviewed_media(media, opener=reader(body, "image/webp"))
for data, mime in ((b"z" * 31000, "image/webp"), (body, "text/html"), (b"", "image/webp")):
    try: verify_reviewed_media(media, opener=reader(data, mime))
    except ValueError: pass
    else: raise AssertionError("Wrong public media accepted")
verify_reviewed_media([{"path": "legacy"}], opener=lambda *a, **k: 1 / 0)

payload = {"posts": [{"slug":"new", "post":{"slug":"new","related":["older"], "product_notes":[{"sku":"SKU"}]}}]}
review = {"auditedBlogSlugs":["older"]}
base = {"site":"xuyi-drinkware-site","publishRevision":1,
        "blogPosts":[{"slug":"older","status":"published"}],"catalogProducts":[{"model":"sku"}]}
with patch("blog_batch_transport.request_json",return_value=base):
    verify_reviewed_catalog(payload, review, "fixture")
for change in ({"catalogProducts":[]},{"blogPosts":[]},{"site":"different"},{"publishRevision":False},
               {"blogPosts":base["blogPosts"]+[{"slug":"other","status":"published"}]}):
    with patch("blog_batch_transport.request_json",return_value={**base, **change}):
        try: verify_reviewed_catalog(payload, review, "fixture")
        except ValueError: pass
        else: raise AssertionError("Changed production baseline accepted")
print("XUYI_REVIEWED_MEDIA_AND_CATALOG_BOUNDARY_PASSED")
