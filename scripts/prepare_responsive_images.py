"""Make content-hashed display WebPs from authoritative images without editing R2."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image, UnidentifiedImageError
import hashlib
import json
import os
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "_local_ops" / "responsive-stage"
MANIFEST = ROOT / "_local_ops" / "responsive-image-manifest.json"
ORIGIN = "https://xuyibottles.com"
REMOTE_FETCH = os.environ.get("XUYI_RESPONSIVE_REMOTE") == "1"
MEDIA = re.compile(r"/media/(?:excel|ppt|gallery|product|page|shared|blog|group|capability)/[a-zA-Z0-9._-]+\.(?:webp|jpg|png)")


def candidates(snapshot):
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from responsive_image_render import LEGACY_REPLACED_SOURCES
    found = set()
    for base in (ROOT / "data", ROOT / "templates" / "site"):
        for p in base.rglob("*"):
            if p.suffix in (".json", ".html"):
                found.update(MEDIA.findall(p.read_text(encoding="utf8")))
    for p in list(ROOT.glob("*.py")) + [ROOT / "scripts" / "render_locales.py"]:
        found.update(MEDIA.findall(p.read_text(encoding="utf8")))
    if snapshot.is_file():
        found.update(MEDIA.findall(snapshot.read_text(encoding="utf8")))
    # Dynamic catalog cards still have concrete image paths in the canonical
    # catalog repository.  Read those paths instead of probing broad legacy
    # ranges (row-003..078 and slide-005..077); the old ranges caused hundreds
    # of needless remote requests and made clean builds depend on unrelated
    # historical 404s.
    try:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from catalog_repository import SERIES
        for product in SERIES.values():
            for image in product.get("images", []):
                if isinstance(image, str) and (MEDIA.fullmatch(image) or image.startswith("/assets/")):
                    found.add(image)
    except (ImportError, KeyError, TypeError, ValueError):
        # Offline image preparation must still be able to inspect templates
        # and the snapshot; the release build's own catalog gate remains the
        # authority if the repository cannot be imported.
        pass
    for p in (ROOT / "assets").rglob("*"):
        if p.is_file() and p.suffix.lower() in (".webp", ".png", ".jpg", ".jpeg"):
            found.add("/" + p.relative_to(ROOT).as_posix())
    # Keep reviewed legacy sources in the geometry manifest. The first render
    # still skips their derivatives; the final source boundary may measure the
    # selected legacy image after any approved source replacement has run.
    return sorted(found)


def source_bytes(src):
    if src.startswith("/assets/"):
        p = ROOT / src.lstrip("/")
        return p.read_bytes() if p.is_file() and p.stat().st_size > 0 else None
    if not MEDIA.fullmatch(src):
        return None
    if not REMOTE_FETCH:
        return None
    # Do not depend on a separate HEAD response.  Some CDN/R2 paths omit a
    # useful Content-Length or answer HEAD differently from GET, which made
    # identical builds produce different responsive-image manifests.  A
    # bounded GET retry is deterministic in behavior and still fail-safe:
    # an unavailable public source simply receives no derivative and the
    # original D1/R2 path remains untouched.
    request = Request(ORIGIN + src, headers={"User-Agent": "XUYI-Image-Build"})
    for _attempt in range(2):
        try:
            with urlopen(request, timeout=8) as response:
                body = response.read(12 * 1024 * 1024 + 1)
            if 0 < len(body) <= 12 * 1024 * 1024:
                return body
            return None
        except (OSError, ValueError):
            continue
    return None


def prepare_one(src):
    data = source_bytes(src)
    if not data:
        return src, None
    try:
        with Image.open(BytesIO(data)) as im:
            im.load()
            width, height = im.size
            if width * height > 65_000_000:
                return src, None
            image = im.convert("RGBA" if "A" in im.getbands() else "RGB")
            digest = hashlib.sha256(data).hexdigest()[:28]
            variants = []
            # Small or narrow images still publish their real geometry, but
            # do not receive derivatives when responsive variants would not
            # be useful. This prevents layout shift without wasting storage.
            if len(data) >= 180 * 1024 and width >= 720:
                for w in (480, 960, 1600):
                    if w >= width:
                        continue
                    filename = f"{digest}-{w}.webp"
                    target = STAGE / filename
                    # This filename is derived from the source content hash.
                    # Reuse unchanged local derivatives on repeat clean builds,
                    # but always inspect the current original to detect CMS edits.
                    if target.is_file() and target.stat().st_size < 0.90 * len(data):
                        variants.append({"w": w, "url": f"/assets/responsive/{filename}"})
                        continue
                    thumb = image.resize((w, max(1, round(height * w / width))), Image.Resampling.LANCZOS)
                    output = BytesIO()
                    thumb.save(output, "WEBP", quality=87, method=4)
                    encoded = output.getvalue()
                    if len(encoded) >= 0.90 * len(data):
                        continue
                    if not target.is_file():
                        target.write_bytes(encoded)
                    variants.append({"w": w, "url": f"/assets/responsive/{filename}"})
            return src, {"width": width, "height": height, "variants": variants}
    except (OSError, ValueError, UnidentifiedImageError):
        return src, None


def prepare(snapshot):
    # Stage persists only inside the ignored local build workspace; no source
    # asset is mutated. Build artifacts still receive only current variants.
    STAGE.mkdir(parents=True, exist_ok=True)
    if MANIFEST.exists():
        MANIFEST.unlink()
    result = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(prepare_one, src) for src in candidates(snapshot)]
        for future in as_completed(futures):
            src, item = future.result()
            if item:
                result[src] = item
    active = {v["url"].rsplit("/", 1)[-1] for item in result.values()
              for v in item["variants"]}
    for file in STAGE.glob("*.webp"):
        if file.name not in active:
            file.unlink()
    MANIFEST.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True), encoding="utf8")
    outfiles = list(STAGE.glob("*.webp"))
    print("XUYI_RESPONSIVE_PREPARED", len(result), "sources", len(outfiles), "variants",
          round(sum(p.stat().st_size for p in outfiles) / 1048576, 2), "MiB")
    return MANIFEST, STAGE


if __name__ == "__main__":
    prepare(ROOT / "_local_ops" / "build-snapshot.json")
