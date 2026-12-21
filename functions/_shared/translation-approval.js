import { bumpPublishRevision } from "./site-settings.js";
import { ensureTranslationSchema } from "./translation-schema.js";
import { prepareBlogTranslationApproval } from "./blog-translation-approval.js";
import { validateProductTranslation } from "./product-translation-approval.js";

export async function applyTranslationOverride(db, job, translatedPayload) {
  await ensureTranslationSchema(db);
  const payload = translatedPayload && typeof translatedPayload === "object" ? translatedPayload : {};
  const resourceId = String(job?.resource_id || "");
  const isBlog = job?.resource_type === "blog" || /^page:\/blog\/[a-z0-9][a-z0-9-]{1,119}\/$/.test(resourceId);
  let blogIndexJson = "", blogIndexOriginalJson = "";
  if (isBlog) {
    ({ blogIndexJson, blogIndexOriginalJson } = await prepareBlogTranslationApproval(db, job, payload));
  } else {
    validateProductTranslation(payload);
  }
  const reviewedAt = new Date().toISOString();
  let blogIndexStatementIndex = -1;
  const statements = [db.prepare("INSERT INTO xuyi_translation_overrides(resource_id,locale,translated_json,reviewed_at) VALUES (?,?,?,?) ON CONFLICT(resource_id,locale) DO UPDATE SET translated_json=excluded.translated_json,reviewed_at=excluded.reviewed_at").bind(job.resource_id, job.target_locale, JSON.stringify(payload), reviewedAt)];
  if (blogIndexJson) {
    statements.push(db.prepare("UPDATE xuyi_translation_overrides SET translated_json=?,reviewed_at=? WHERE resource_id='page:/blog/' AND locale=? AND translated_json=?").bind(blogIndexJson, reviewedAt, job.target_locale, blogIndexOriginalJson));
    blogIndexStatementIndex = statements.length - 1;
  }
  statements.push(db.prepare("UPDATE translation_jobs SET translated_json=?,status='approved',reviewed_at=?,updated_at=CURRENT_TIMESTAMP,error_message='' WHERE id=?").bind(JSON.stringify(payload), reviewedAt, job.id));
  const results = await db.batch(statements);
  if (blogIndexStatementIndex >= 0 && Number(results[blogIndexStatementIndex]?.meta?.changes || 0) !== 1) throw new Error("Target language Blog index changed during translation approval; no overwrite was applied");
  return bumpPublishRevision(db);
}
