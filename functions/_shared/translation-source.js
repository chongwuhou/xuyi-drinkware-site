import { ensureTranslationSchema } from "./translation-schema.js";
import { json } from "./translation-utils.js";

export async function readModelLocalePayload(db, id, locale) {
  await ensureTranslationSchema(db);
  const override = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id=? AND locale=?").bind(id, locale).first();
  if (override) return json(override.translated_json, {});
  const source = await db.prepare("SELECT source_json FROM xuyi_translation_sources WHERE resource_id=?").bind(id).first();
  return source ? json(source.source_json, {}) : null;
}
