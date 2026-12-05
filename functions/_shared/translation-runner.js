import { applyTranslationOverride } from "./translation-approval.js";
import { ensureTranslationSchema } from "./translation-schema.js";
import { languageAndTranslationSettings } from "./translation-settings.js";
import { machineTranslatePayload } from "./translation-provider.js";
import { clean, json } from "./translation-utils.js";

async function processQueuedTranslationJobs(db, resourceType, resourceId, env, limit = 12) {
  await ensureTranslationSchema(db);
  const { translation } = await languageAndTranslationSettings(db);
  if (!translation.autoTranslate || translation.provider === "manual") return { attempted: 0, completed: 0, review: 0, errors: 0, skipped: true };
  const rows = await db.prepare("SELECT * FROM translation_jobs WHERE resource_type=? AND resource_id=? AND status='queued' ORDER BY target_locale LIMIT ?").bind(resourceType, resourceId, Math.max(1, Math.min(30, Number(limit) || 12))).all();
  let completed = 0, review = 0, errors = 0;
  for (const job of rows.results || []) {
    await db.prepare("UPDATE translation_jobs SET status='translating',provider=?,error_message='',updated_at=CURRENT_TIMESTAMP WHERE id=?").bind(translation.provider, job.id).run();
    try {
      const source = json(job.source_json, {});
      const translated = await machineTranslatePayload(source, job.source_locale, job.target_locale, translation, env);
      if (translation.requireHumanReview) {
        await db.prepare("UPDATE translation_jobs SET translated_json=?,status='review',provider=?,updated_at=CURRENT_TIMESTAMP WHERE id=?").bind(JSON.stringify(translated), translation.provider, job.id).run();
        review++;
      } else {
        await applyTranslationOverride(db, job, translated);
        completed++;
      }
    } catch (error) {
      errors++;
      await db.prepare("UPDATE translation_jobs SET status='error',error_message=?,updated_at=CURRENT_TIMESTAMP WHERE id=?").bind(clean(error?.message || error, 2000), job.id).run();
    }
  }
  return { attempted: (rows.results || []).length, completed, review, errors, skipped: false };
}

export async function autoTranslateQueuedModelJobs(db, modelId, env, limit = 12) {
  return processQueuedTranslationJobs(db, "product", modelId, env, limit);
}

export async function autoTranslateQueuedBlogJobs(db, slug, env, limit = 12) {
  const blogSlug = clean(slug, 140).toLowerCase();
  if (!/^[a-z0-9](?:[a-z0-9-]{1,118}[a-z0-9])?$/.test(blogSlug)) throw new Error("Invalid Blog slug");
  return processQueuedTranslationJobs(db, "blog", "page:/blog/" + blogSlug + "/", env, limit);
}
