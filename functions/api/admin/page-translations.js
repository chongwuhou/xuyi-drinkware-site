// Compatibility router for general page translations.
// Blog and product writes live in domain services; this file only authenticates,
// validates the shared envelope, and dispatches to the correct owner.
import { bumpPublishRevision } from "../../_shared/site-settings.js";
import { MANAGED_ROUTES } from "../../_shared/xuyi-routes.js";
import { saveBlogTranslation, saveBlogTranslationBatch } from "../../_shared/blog-translation-service.js";
import { assertPublishedProduct, productSeoStatement, productSlugFromRoute } from "../../_shared/product-translation-service.js";
import { clean, configuredRoutes, loadConfiguredLanguages, requirePageTranslationAdmin, respond, validPageRoute, validateTranslatedContent } from "../../_shared/page-translation-common.js";

export async function onRequestGet(context) {
  const denied = await requirePageTranslationAdmin(context);
  if (denied) return denied;
  const rows = (await context.env.XUYI_DB.prepare(
    "SELECT resource_id,locale,translated_json,reviewed_at FROM xuyi_translation_overrides WHERE resource_id LIKE 'page:%' ORDER BY locale,resource_id LIMIT 12000"
  ).all()).results || [];
  return respond({ items: rows.map(row => ({
    route: row.resource_id.slice(5),
    locale: row.locale,
    content: JSON.parse(row.translated_json),
    reviewedAt: row.reviewed_at
  })) });
}

export async function onRequestPost(context) {
  const denied = await requirePageTranslationAdmin(context);
  if (denied) return denied;
  let payload;
  try { payload = await context.request.json(); }
  catch { return respond({ error: "Invalid JSON" }, 400); }
  const db = context.env.XUYI_DB;
  const languageConfig = await loadConfiguredLanguages(db);
  if (payload?.action === "bulk-update") return saveBlogTranslationBatch(context, payload.items, languageConfig);

  const route = clean(payload.route, 250);
  const locale = clean(payload.locale, 12).toLowerCase();
  const title = clean(payload.title, 180);
  const description = clean(payload.description, 450);
  const html = clean(payload.mainHtml, 250000);
  if (!validPageRoute(route)) return respond({ error: "Invalid XUYI route" }, 400);
  if (locale === languageConfig.sourceLocale || !languageConfig.languages.some(lang => lang.code === locale)) {
    return respond({ error: "Locale must exist in the XUYI language registry and differ from the source language" }, 400);
  }
  const contentError = validateTranslatedContent(title, description, html);
  if (contentError) return respond({ error: contentError }, 400);

  const blogMatch = /^\/blog\/([a-z0-9][a-z0-9-]{1,119})\/$/.exec(route);
  if (blogMatch) return saveBlogTranslation(context, { route, locale, title, description, mainHtml: html }, languageConfig);

  const productSlug = productSlugFromRoute(route);
  if (productSlug) {
    try { await assertPublishedProduct(db, productSlug); }
    catch (error) { return respond({ error: String(error.message || error) }, 409); }
  } else {
    const configured = new Set(await configuredRoutes(db));
    if (!MANAGED_ROUTES.has(route) && !configured.has(route)) return respond({ error: "Unknown XUYI route" }, 400);
  }

  const statements = [db.prepare(`INSERT INTO xuyi_translation_overrides(resource_id,locale,translated_json,reviewed_at)
    VALUES(?,?,?,CURRENT_TIMESTAMP)
    ON CONFLICT(resource_id,locale) DO UPDATE SET translated_json=excluded.translated_json,reviewed_at=CURRENT_TIMESTAMP`)
    .bind("page:" + route, locale, JSON.stringify({ title, description, mainHtml: html }))];
  if (productSlug) statements.push(await productSeoStatement(db, route, locale, title, description));
  const results = await db.batch(statements);
  if (results.some(result => Number(result?.meta?.changes || 0) !== 1)) {
    return respond({ error: "Translation write was not confirmed" }, 409);
  }
  const revision = await bumpPublishRevision(db);
  return respond({ saved: true, reviewed: true, route, locale, ...revision });
}

