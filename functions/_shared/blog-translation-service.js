import { bumpPublishRevision } from "./site-settings.js";
import { esc } from "./blog-cms-escape.js";
import { listBlogPosts } from "./blog-cms-records.js";
import { blogCard, sortLocalizedBlogIndexByD1Order } from "./blog-cms-index.js";
import { clean, respond, validateTranslatedContent } from "./page-translation-common.js";

function blogRoute(route) {
  return /^\/blog\/([a-z0-9][a-z0-9-]{1,119})\/$/.exec(route);
}

function canonicalBlogPath(href, localePrefixes) {
  const parts = String(href || "").split("?")[0].split("/").filter(Boolean);
  if (parts.length === 2 && parts[0] === "blog") return "/blog/" + parts[1] + "/";
  if (parts.length === 3 && localePrefixes.has(parts[0]) && parts[1] === "blog") return "/blog/" + parts[2] + "/";
  return "";
}

function validateBlogTranslationItem(item, allowedLocales, published, seen) {
  const route = clean(item?.route, 250);
  const locale = clean(item?.locale, 12).toLowerCase();
  const title = clean(item?.title, 180);
  const description = clean(item?.description, 450);
  const html = clean(item?.mainHtml, 250000);
  const match = blogRoute(route);
  if (!match || !allowedLocales.has(locale)) throw Error("Bulk item must target a published Blog detail route and configured non-source locale");
  const key = locale + "|" + route;
  if (seen.has(key)) throw Error("Duplicate bulk translation item");
  seen.add(key);
  if (!published.has(match[1])) throw Error("Blog article must be published in English before translating");
  const contentError = validateTranslatedContent(title, description, html);
  if (contentError) throw Error(contentError);
  return { route, locale, title, description, html };
}

export async function saveBlogTranslationBatch(context, items, languageConfig) {
  if (!Array.isArray(items) || !items.length || items.length > 250) {
    return respond({ error: "Bulk translation batch must contain 1-250 items" }, 400);
  }
  const db = context.env.XUYI_DB;
  const allowedLocales = new Set(languageConfig.languages.filter(lang => lang.code !== languageConfig.sourceLocale).map(lang => lang.code));
  let rows;
  try {
    rows = (await db.prepare("SELECT slug FROM xuyi_blog_posts WHERE status='published'").all()).results || [];
  } catch {
    return respond({ error: "Unable to read published D1 Blog source" }, 503);
  }
  const published = new Set(rows.map(row => String(row.slug || "")));
  const seen = new Set();
  let normalized;
  try {
    normalized = items.map(item => validateBlogTranslationItem(item, allowedLocales, published, seen));
  } catch (error) {
    return respond({ error: String(error.message || error) }, 400);
  }
  const statements = normalized.map(item => db.prepare(`INSERT INTO xuyi_translation_overrides(resource_id,locale,translated_json,reviewed_at)
    VALUES(?,?,?,CURRENT_TIMESTAMP)
    ON CONFLICT(resource_id,locale) DO UPDATE SET translated_json=excluded.translated_json,reviewed_at=CURRENT_TIMESTAMP`)
    .bind("page:" + item.route, item.locale, JSON.stringify({ title: item.title, description: item.description, mainHtml: item.html })));
  let results;
  try {
    results = await db.batch(statements);
  } catch {
    return respond({ error: "Bulk translation write failed" }, 503);
  }
  const failed = results.filter(result => Number(result?.meta?.changes || 0) !== 1);
  if (failed.length) return respond({ error: "Bulk translation write was not confirmed", failed: failed.length }, 409);
  const revision = await bumpPublishRevision(db);
  return respond({ saved: true, reviewed: true, bulk: true, count: items.length, ...revision });
}

export async function saveBlogTranslation(context, item, languageConfig) {
  const route = clean(item?.route, 250);
  const locale = clean(item?.locale, 12).toLowerCase();
  const title = clean(item?.title, 180);
  const description = clean(item?.description, 450);
  const html = clean(item?.mainHtml, 250000);
  const match = blogRoute(route);
  if (!match) return respond({ error: "Invalid Blog translation route" }, 400);
  const contentError = validateTranslatedContent(title, description, html);
  if (contentError) return respond({ error: contentError }, 400);
  const db = context.env.XUYI_DB;
  let sourceRow;
  try {
    sourceRow = await db.prepare("SELECT status,content_json FROM xuyi_blog_posts WHERE slug=?").bind(match[1]).first();
  } catch {
    return respond({ error: "Unable to validate D1 Blog route" }, 503);
  }
  if (sourceRow?.status !== "published") return respond({ error: "Blog article must be published in English before translating" }, 409);
  let sourcePost;
  try { sourcePost = JSON.parse(sourceRow.content_json || ""); }
  catch { return respond({ error: "Published D1 Blog source JSON is invalid" }, 409); }
  const indexRow = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id='page:/blog/' AND locale=?").bind(locale).first();
  if (!indexRow?.translated_json) return respond({ error: "The target language Blog index is not initialized" }, 409);
  let index;
  try { index = JSON.parse(indexRow.translated_json); }
  catch { return respond({ error: "Target language Blog index JSON is invalid" }, 409); }
  const localePrefixes = new Set(languageConfig.languages.map(lang => lang.pathPrefix).filter(Boolean));
  const cardRe = /<article class="news-card">[\s\S]*?<\/article>/g;
  const current = String(index.mainHtml || "");
  const cards = [...current.matchAll(cardRe)];
  const matched = cards.filter(card => [...card[0].matchAll(/href="([^"]+)"/g)]
    .some(link => canonicalBlogPath(link[1], localePrefixes) === "/blog/" + match[1] + "/"));
  const d1Order = (await listBlogPosts(db, "published")).map(post => post.slug);
  if (!d1Order.includes(match[1])) return respond({ error: "Published D1 Blog order does not contain this article" }, 409);
  if (matched.length > 1) return respond({ error: "Target language Blog index contains duplicate cards" }, 409);
  let nextIndex = current;
  if (matched.length === 1) {
    const oldCard = matched[0][0];
    const updatedCard = oldCard
      .replace(/(<h3><a[^>]*>)[\s\S]*?(<\/a><\/h3>)/i, "$1" + esc(title) + "$2")
      .replace(/(<p>)[\s\S]*?(<\/p>)/i, "$1" + esc(description) + "$2");
    nextIndex = current.replace(oldCard, updatedCard);
  } else {
    const card = blogCard({ ...sourcePost, slug: match[1], title, description });
    const tail = "</div></div></section>";
    if (!current.endsWith(tail)) return respond({ error: "Target language Blog index has an unexpected structure" }, 409);
    nextIndex = current.slice(0, -tail.length) + card + tail;
  }
  let ordered;
  try { ordered = sortLocalizedBlogIndexByD1Order(nextIndex, d1Order); }
  catch (error) { return respond({ error: "Target language Blog index failed D1 order validation: " + String(error.message || error) }, 409); }
  const translationStatement = db.prepare(`INSERT INTO xuyi_translation_overrides(resource_id,locale,translated_json,reviewed_at)
    VALUES(?,?,?,CURRENT_TIMESTAMP)
    ON CONFLICT(resource_id,locale) DO UPDATE SET translated_json=excluded.translated_json,reviewed_at=CURRENT_TIMESTAMP`)
    .bind("page:" + route, locale, JSON.stringify({ title, description, mainHtml: html }));
  const indexStatement = db.prepare("UPDATE xuyi_translation_overrides SET translated_json=?,reviewed_at=CURRENT_TIMESTAMP WHERE resource_id='page:/blog/' AND locale=? AND translated_json=?")
    .bind(JSON.stringify({ ...index, mainHtml: ordered }), locale, indexRow.translated_json);
  const results = await db.batch([translationStatement, indexStatement]);
  if (Number(results[1]?.meta?.changes || 0) !== 1) return respond({ error: "Target language Blog index changed during save; no overwrite was applied" }, 409);
  const revision = await bumpPublishRevision(db);
  return respond({ saved: true, reviewed: true, route, locale, ...revision });
}

