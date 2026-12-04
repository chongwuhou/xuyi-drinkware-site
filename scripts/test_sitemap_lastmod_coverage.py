"""Production sitemap gate for product and collection lastmod coverage."""

from pathlib import Path
import re
from xml.etree import ElementTree as ET


ROOT=Path(__file__).resolve().parent.parent
DIST=ROOT/"dist"
NS="{http://www.sitemaps.org/schemas/sitemap/0.9}"
LOCALE_PREFIX=re.compile(r"^/(?:es|pt|ru|tr)(?=/)")
sitemap=DIST/"sitemap.xml"
if not sitemap.is_file():
    raise SystemExit("Missing dist/sitemap.xml")

missing=[]
checked=0
for item in ET.parse(sitemap).getroot().findall(NS+"url"):
    loc=item.findtext(NS+"loc",default="")
    route=LOCALE_PREFIX.sub("",loc.replace("https://xuyibottles.com", ""))
    if not route.startswith(("/products/", "/collections/")):
        continue
    checked+=1
    if not item.findtext(NS+"lastmod",default=""):
        missing.append(route)

if missing:
    raise SystemExit("Sitemap lastmod coverage failed: " + ", ".join(missing[:20]))
print("XUYI_SITEMAP_LASTMOD_COVERAGE_PASSED", checked)

