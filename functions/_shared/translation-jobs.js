import { blogCard } from "./blog-cms-index.js";
import { blogHtml } from "./blog-cms-render.js";
import { listBlogPosts } from "./blog-cms-records.js";
import { ensureTranslationSchema } from "./translation-schema.js";
import { languageAndTranslationSettings } from "./translation-settings.js";
import { json, sha256 } from "./translation-utils.js";

export async function queueModelTranslationJobs(db, modelId, { force = false } = {}) {
  await ensureTranslationSchema(db);
  const model = await db.prepare("SELECT resource_id,source_json FROM xuyi_translation_sources WHERE resource_id=?").bind(modelId).first();
  if (!model) throw new Error("XUYI product source not found in D1. Import product sources first.");
  const { languages, translation } = await languageAndTranslationSettings(db);
  if (!translation.autoQueue && !force) return { queued: 0, skipped: true };
  const sourceLocale = translation.sourceLocale;
  const sourcePayload = json(model.source_json, {});
  const sourceJson = JSON.stringify(sourcePayload);
  const sourceHash = await sha256(sourceJson);
  let queued = 0;
  for (const target of languages.languages.filter(item => item.enabled && item.code !== sourceLocale)) {
    const id = "tr_" + (await sha256("product|" + modelId + "|" + sourceLocale + "|" + target.code)).slice(0, 24);
    const existing = await db.prepare("SELECT source_hash,status FROM translation_jobs WHERE id=?").bind(id).first();
    if (existing?.source_hash === sourceHash && !force) continue;
    await db.prepare(`INSERT INTO translation_jobs
      (id,resource_type,resource_id,source_locale,target_locale,source_hash,source_json,translated_json,provider,status,error_message,updated_at)
      VALUES (?,'product',?,?,?,?,?,'{}',?,'queued','',CURRENT_TIMESTAMP)
      ON CONFLICT(id) DO UPDATE SET source_hash=excluded.source_hash,source_json=excluded.source_json,
      translated_json='{}',provider=excluded.provider,status='queued',error_message='',updated_at=CURRENT_TIMESTAMP,reviewed_at=NULL`)
      .bind(id, modelId, sourceLocale, target.code, sourceHash, sourceJson, translation.provider).run();
    queued++;
  }
  return { queued, sourceLocale, model: sourcePayload?.localization?.name || modelId };
}

export async function queueBlogTranslationJobs(db, slug, { force = false } = {}) {
  await ensureTranslationSchema(db);
  const blogSlug = String(slug ?? "").trim().toLowerCase();
  if (!/^[a-z0-9](?:[a-z0-9-]{1,118}[a-z0-9])?$/.test(blogSlug)) throw new Error("Invalid Blog slug");
  const row = await db.prepare("SELECT status,content_json FROM xuyi_blog_posts WHERE slug=?").bind(blogSlug).first();
  if (!row) throw new Error("Blog article not found in D1");
  if (row.status !== "published") throw new Error("Only a published Blog article can enter the translation workflow");
  let post; try { post = JSON.parse(row.content_json || "{}"); } catch { throw new Error("Blog source JSON is invalid"); }
  const resourceId = "page:/blog/" + blogSlug + "/";
  const sourcePayload = { title: String(post.title || ""), description: String(post.description || ""), mainHtml: blogHtml({ ...post, slug: blogSlug }), indexCardHtml: blogCard({ ...post, slug: blogSlug }) };
  if (sourcePayload.title.length < 12 || sourcePayload.description.length < 25 || sourcePayload.mainHtml.length < 1000) throw new Error("Published Blog source is incomplete");
  const { languages, translation } = await languageAndTranslationSettings(db);
  if (!translation.autoQueue && !force) return { queued: 0, skipped: true };
  const sourceLocale = translation.sourceLocale;
  const sourceJson = JSON.stringify(sourcePayload);
  const sourceHash = await sha256(sourceJson);
  let queued = 0;
  for (const target of languages.languages.filter(item => item.enabled && item.code !== sourceLocale)) {
    const id = "tr_" + (await sha256("blog|" + resourceId + "|" + sourceLocale + "|" + target.code)).slice(0, 24);
    const existing = await db.prepare("SELECT source_hash FROM translation_jobs WHERE id=?").bind(id).first();
    if (existing?.source_hash === sourceHash && !force) continue;
    await db.prepare("INSERT INTO translation_jobs (id,resource_type,resource_id,source_locale,target_locale,source_hash,source_json,translated_json,provider,status,error_message,updated_at) VALUES (?,'blog',?,?,?,?,?,'{}',?,'queued','',CURRENT_TIMESTAMP) ON CONFLICT(id) DO UPDATE SET source_hash=excluded.source_hash,source_json=excluded.source_json,translated_json='{}',provider=excluded.provider,status='queued',error_message='',updated_at=CURRENT_TIMESTAMP,reviewed_at=NULL")
      .bind(id, resourceId, sourceLocale, target.code, sourceHash, sourceJson, translation.provider).run();
    queued++;
  }
  return { queued, sourceLocale, slug: blogSlug };
}
