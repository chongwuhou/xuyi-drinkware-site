#!/usr/bin/env python3
"""XUYI Pages release builder with a separate build/deploy process.

Run at repository root. No remote resources are written by this script.
The build writes only to dist/, never edits the tracked site HTML snapshots.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import sys
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from release_context import ReleaseContext
from release_stages import plan_overflow, prepare_static_tree, write_homepage_headers, write_redirects_and_assets

# Renderer modules are imported below. Resolve the same explicit release
# context first so snapshot-dependent modules see one validated source.
_EARLY_RELEASE=ReleaseContext.load(ROOT)
if _EARLY_RELEASE.snapshot.is_file() and _EARLY_RELEASE.state.get("site")=="xuyi-drinkware-site":
    os.environ["XUYI_BUILD_SNAPSHOT"]=str(_EARLY_RELEASE.snapshot)
    os.environ["XUYI_PUBLISH_REVISION"]=str(int(_EARLY_RELEASE.state.get("publishRevision",0)))

from r2_usage_index import generate as generate_r2_reference_index
from search_submission import create_manifest as create_search_manifest, key_file as create_indexnow_key

def fail(message):
    raise SystemExit(message)

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    release=ReleaseContext.load(ROOT)
    try:
        release.validate_identity()
    except RuntimeError as error:
        fail(str(error))
    config=release.config
    dist=release.dist
    state=release.state
    # A production release must never silently fall back to checked-in catalog
    # files after D1 has become the catalog source of truth. Offline tests and
    # migration tools can still use the explicit compatibility path.
    os.environ["XUYI_REQUIRE_D1_CATALOG"] = "1"
    env,image_manifest,_image_stage,admin_slug=prepare_static_tree(release)
    # Product SEO metadata, hreflang, structured data, editorial imagery,
    # contextual links and social previews are source-rendered before each page write.
    # The locale registry adds reciprocal alternates only for non-product routes.    # Do not run the obsolete product_share_images dist mutator.
    # Contextual social previews and image dimensions are source-rendered
    # before each page write; never mutate the finished dist tree.
    # Curated category snippets and related Blog links are source-rendered.
    # Product SEO titles and descriptions are written by the shared source
    # renderers with per-field D1 ownership checks; do not mutate dist metadata.
    # Product capacities, approximate US fl-oz size classes, custom-material inquiry panels,
    # gradient notes and product-card search terms are source-rendered in the
    # shared English and localized renderers before files enter dist.
    # Model comparisons, product actions, homepage FAQ schema, blog bylines and
    # social-image dimensions are injected in shared renderers before each write.
    # llms.txt remains a separate optional navigation artifact, not a ranking claim.
    from verified_trust_technical_seo import build_llms
    build_llms(dist)
    write_redirects_and_assets(dist,state)
    overflow,overflow_dir=plan_overflow(release,dist)
    # No verification key is published while noindex remains active. When
    # launch is approved, the key must come from a GitHub Actions secret.
    indexnow_key=create_indexnow_key()
    counts={}
    for path in dist.rglob("*"):
        if path.is_file():
            group=path.relative_to(dist).parts[0]
            counts[group]=counts.get(group,0)+1
    total=sum(counts.values())
    limit=config["build"]["hardLimitFiles"]
    if total+3>=limit:fail(f"Pages file hard stop: {total+3} >= {limit}")
    source_files=sorted((ROOT/"templates/site").glob("*.html"))
    templates={file.name:file_hash(file) for file in source_files}
    write_homepage_headers(dist,state,image_manifest)
    sources={
        "brand":"cloudflare-d1:site_state.brand_config",
        "navigation":"cloudflare-d1:site_navigation",
        "pageSeo":"cloudflare-d1:site_pages",
        "products": "cloudflare-d1:xuyi_product_catalog+xuyi_product_content",
        "pageBodies":"cloudflare-d1:xuyi_page_content",
        "blogPosts":"cloudflare-d1:xuyi_blog_posts",
        "locales":"cloudflare-d1:reviewed-translations"
    }
    from catalog_repository import CATALOG_SOURCE
    if CATALOG_SOURCE == "d1-migration-bridge":
        sources["products"] += "+explicit-catalog-migration-bridge"
    elif CATALOG_SOURCE != "d1":
        sources["products"] = "cloudflare-d1:xuyi_product_content+catalog-migration-pending"
    metadata={
        "version":"XUYI source-templated static build v1",
        "localizationFrameworkVersion":config["localizationFrameworkVersion"],
        "publishedLocales":[l["code"] for l in json.loads(
           (dist/"locale-manifest.json").read_text(encoding="utf-8"))["locales"]],
        "siteOrigin":config["site"]["origin"],
        "pagesProject":config["cloudflare"]["pagesProjectName"],
        "generatedAt":datetime.now(timezone.utc).isoformat(),
        "sourceRevision":os.environ.get("GITHUB_SHA","local"),
        "publishRevision":int(env.get("XUYI_PUBLISH_REVISION","0")),
        "templateSet":"templates/site",
        "adminPath":admin_slug,
        "templateSha256":templates,
        "contentSources":sources,
        "fileCount":total+3, # includes build-meta, R2 usage and search hash manifest
        "fileBreakdown":counts,
        "modelPageStorageMode":overflow["mode"],
        "projectedStaticFileCountBeforeOverflow":overflow["projectedStaticFileCountBeforeOverflow"],
        "staticModelCount":overflow["catalogModelCount"]-overflow["modelCount"],
        "overflowModelCount":overflow["modelCount"],
        "overflowLocalizedPageCount":overflow["localizedPageCount"],
        "modelOverflowSwitchAt":int(config["build"]["warningFiles"]),
        "modelStaticTarget":int(config["build"].get("overflowTargetFiles",15500)),
        "noindex":not config["site"]["indexingApproved"]
    }
    (dist/"build-meta.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    refs,uses=generate_r2_reference_index(dist,overflow_dir)
    print("XUYI_R2_REFERENCE_INDEX",refs,"images",uses,"uses")
    search_manifest=create_search_manifest()
    print("XUYI_SEARCH_URLS_PREPARED",len(search_manifest["urls"]),
          "indexingApproved",config["site"]["indexingApproved"],
          "indexNowKeyPublished",bool(indexnow_key))
    if total>=config["build"]["warningFiles"]:
        print(f"WARNING: static file budget {total}")
    if not (dist/"index.html").is_file() or not (dist/admin_slug/"index.html").is_file():
        fail("Missing homepage or admin")
    print("DIST_BUILD_OK",f"files={total+3}",f"templates={len(templates)}",f"output={dist}")

if __name__=="__main__":
    main()


