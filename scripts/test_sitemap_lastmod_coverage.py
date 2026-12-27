"""Production sitemap gate for complete lastmod coverage."""

from pathlib import Path
import re
from xml.etree import ElementTree as ET


ROOT=Path(__file__).resolve().parent.parent
DIST=ROOT/"dist"
NS="{http://www.sitemaps.org/schemas/sitemap/0.9}"
sitemap=DIST/"sitemap.xml"
if not sitemap.is_file():
    raise SystemExit("Missing dist/sitemap.xml")

missing=[]
checked=0
for item in ET.parse(sitemap).getroot().findall(NS+"url"):
    loc=item.findtext(NS+"loc",default="")
    checked+=1
    if not item.findtext(NS+"lastmod",default=""):
        missing.append(loc)

if missing:
    raise SystemExit("Sitemap lastmod coverage failed: " + ", ".join(missing[:20]))
print("XUYI_SITEMAP_LASTMOD_COVERAGE_PASSED", checked)

