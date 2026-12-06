#!/usr/bin/env python3
"""Static guardrails for the D1-configured language and Blog publish paths.

The Blog ordering expression is deliberately owned by the shared D1 contract.
Do not assert its expanded SQL here: that recreates a second source of truth
and makes a contract refactor fail for the wrong reason.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

settings = read("functions/_shared/site-settings.js")
scheduler = "\n".join(read(path) for path in (
    "functions/_shared/publish-scheduler-schema.js",
    "functions/_shared/publish-scheduler-policy.js",
    "functions/_shared/publish-scheduler-tasks.js",
    "functions/_shared/publish-scheduler-blog.js",
))
batch = read("functions/api/admin/blog-batch.js")
auth = read("functions/_shared/build-auth.js")
cms = read("functions/_shared/blog-cms-records.js")
snapshot = read("functions/api/build-snapshot.js")
admin = read("admin/index.html")
content_admin = read("assets/admin-content.js")
product_seo_admin = read("assets/admin-product-seo.js")
blog_contract = json.loads((ROOT / "contracts/blog-d1-record.json").read_text(encoding="utf-8"))

assert "export async function loadLanguageConfig" in settings
assert "export async function publishableLanguageCodes" in settings
assert "publicLanguages(languageConfig)" in snapshot
assert "configuredLocales(languageConfig)" in batch
assert "loadLanguageConfig(db)" in batch
assert '"/api/admin/blog-batch"' in auth
assert '"/api/admin/blog"' not in auth
assert "/api/admin/blog-batch-20261111" not in auth
assert "if (await authorizeAdminRequest(request, env)) return true;" in auth
assert "locale IN ('es','pt','ru','tr')" not in scheduler
assert "prepared.length!==4" not in scheduler
assert blog_contract["table"] == "xuyi_blog_posts"
assert blog_contract["publishedStatus"] == "published"
assert blog_contract["order"] == ["COALESCE(published_at,updated_at) DESC", "slug ASC"]
assert "BLOG_D1_ORDER_SQL" in cms and "blog-d1-contract.js" in cms
assert "BLOG_D1_ORDER_SQL" in snapshot and "blog-d1-contract.js" in snapshot
runtime = read("functions/blog/[[path]].js")
assert 'runtimeMode=String(context.env.XUYI_BLOG_RUNTIME_MODE||"static").trim().toLowerCase()' in runtime
assert 'if(runtimeMode!=="dynamic")return context.next();' in runtime
assert "legacySortLocalizedBlogIndexByD1Order" not in cms
assert '<select id="product-seo-locale" required></select>' in admin
assert "五语言" not in admin and "101 个现有产品" not in admin
assert '["en","es","pt","ru","tr"]' not in content_admin
assert "已配置语种的图片 ALT" in content_admin
assert 'models.includes("2292")' not in product_seo_admin

print("XUYI_DYNAMIC_LANGUAGE_AND_SINGLE_BLOG_PUBLISH_GUARDS_PASS")





