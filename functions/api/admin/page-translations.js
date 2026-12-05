// Compatibility router for general page translations.
// Blog and product writes live in domain services; this file only authenticates,
// validates the shared envelope, and dispatches to the correct owner.
import { bumpPublishRevision } from "../../_shared/site-settings.js";
import { loadCatalogRoutes } from "../../_shared/catalog-registry.js";
import { saveBlogTranslation, saveBlogTranslationBatch } from "../../_shared/blog-translation-service.js";
import { assertPublishedProduct, productSeoStatement, productSlugFromRoute } from "../../_shared/product-translation-service.js";
import { clean, loadConfiguredLanguages, requirePageTranslationAdmin, respond, validPageRoute, validateTranslatedContent } from "../../_shared/page-translation-common.js";

export async function onRequestGet(context) {
  const denied = await requirePageTranslationAdmin(context);
  if (denied) return denied;
  const params = new URL(context.request.url).searchParams;
  const includeRaw = params.get("raw") === "1";
  const limitParam = params.get("limit");
  const offsetParam = params.get("offset");
  let statement = context.env.XUYI_DB.prepare(
    "SELECT resource_id,locale,translated_json,reviewed_at FROM xuyi_translation_overrides WHERE resource_id LIKE 'page:%' ORDER BY locale,resource_id"
  );
  if (limitParam !== null || offsetParam !== null) {
    const limit = Number.parseInt(limitParam || "100", 10);
    const offset = Number.parseInt(offsetParam || "0", 10);
    if (!Number.isInteger(limit) || limit < 1 || limit > 200 || !Number.isInteger(offset) || offset < 0) {
      return respond({ error: "Invalid page translation pagination" }, 400);
    }
    statement = context.env.XUYI_DB.prepare(
      "SELECT resource_id,locale,translated_json,reviewed_at FROM xuyi_translation_overrides WHERE resource_id LIKE 'page:%' ORDER BY locale,resource_id LIMIT ? OFFSET ?"
    ).bind(limit, offset);
  }
  const rows = (await statement.all()).results || [];
  return respond({ items: rows.map(row => ({
    route: row.resource_id.slice(5),
    locale: row.locale,
    content: JSON.parse(row.translated_json),
    reviewedAt: row.reviewed_at,
    ...(includeRaw ? { rawJson: row.translated_json } : {})
  })) });
}

export async function onRequestPost(context) {
  let payload;
  try { payload = await context.request.json(); }
  catch { return respond({ error: "Invalid JSON" }, 400); }
  const denied = await requirePageTranslationAdmin(context, {
    allowExplicitMigration: payload?.action === "conditional-source-migration",
  });
  if (denied) return denied;
  const db = context.env.XUYI_DB;
  const languageConfig = await loadConfiguredLanguages(db);
  if (payload?.action === "bulk-update") return saveBlogTranslationBatch(context, payload.items, languageConfig);
  if (payload?.action === "conditional-source-migration") {
    const changes = Array.isArray(payload.changes) ? payload.changes : [];
    if (!changes.length || changes.length > 500) return respond({ error: "A bounded non-empty migration change set is required" }, 400);
    const prepared = [];
    for (const item of changes) {
      const route = clean(item?.route, 250);
      const locale = clean(item?.locale, 12).toLowerCase();
      const expectedRaw = typeof item?.expectedRaw === "string" ? item.expectedRaw : "";
      const next = item?.next && typeof item.next === "object" ? item.next : null;
      if (!validPageRoute(route) || locale === languageConfig.sourceLocale || !languageConfig.languages.some(lang => lang.code === locale) || !expectedRaw || !next) {
        return respond({ error: "Invalid localized source migration entry" }, 400);
      }
      const row = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id=? AND locale=?").bind("page:" + route, locale).first();
      if (!row) return respond({ error: "Localized source migration row missing: " + route + "|" + locale }, 409);
      if (row.translated_json === JSON.stringify(next)) continue;
      if (row.translated_json !== expectedRaw) return respond({ error: "Localized source changed by an owner; migration refused: " + route + "|" + locale }, 409);
      prepared.push({ route, locale, expectedRaw, next });
    }
    if (!prepared.length) return respond({ success: true, changed: 0, alreadyCorrect: changes.length });
    const statements = prepared.map(item => db.prepare("UPDATE xuyi_translation_overrides SET translated_json=?,reviewed_at=CURRENT_TIMESTAMP WHERE resource_id=? AND locale=? AND translated_json=?").bind(JSON.stringify(item.next), "page:" + item.route, item.locale, item.expectedRaw));
    const results = await db.batch(statements);
    if (results.some(result => Number(result?.meta?.changes || 0) !== 1)) return respond({ error: "Localized source changed during conditional migration; no complete write was confirmed" }, 409);
    const revision = await bumpPublishRevision(db);
    return respond({ success: true, changed: prepared.length, alreadyCorrect: changes.length - prepared.length, ...revision });
  }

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
    if (!(await loadCatalogRoutes(db)).has(route)) return respond({ error: "Unknown XUYI route" }, 400);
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


