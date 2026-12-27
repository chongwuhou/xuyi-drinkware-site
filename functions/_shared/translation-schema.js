export const TRANSLATION_SCHEMA = [
  `CREATE TABLE IF NOT EXISTS xuyi_translation_sources (
    resource_id TEXT PRIMARY KEY, resource_type TEXT NOT NULL DEFAULT 'product',
    source_locale TEXT NOT NULL DEFAULT 'en', source_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`,
  `CREATE TABLE IF NOT EXISTS xuyi_translation_overrides (
    resource_id TEXT NOT NULL, locale TEXT NOT NULL,
    translated_json TEXT NOT NULL DEFAULT '{}',
    reviewed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY(resource_id,locale)
  )`,
  `CREATE TABLE IF NOT EXISTS translation_jobs (
    id TEXT PRIMARY KEY,
    resource_type TEXT NOT NULL DEFAULT 'product',
    resource_id TEXT NOT NULL,
    source_locale TEXT NOT NULL,
    target_locale TEXT NOT NULL,
    source_hash TEXT NOT NULL,
    source_json TEXT NOT NULL DEFAULT '{}',
    translated_json TEXT NOT NULL DEFAULT '{}',
    provider TEXT NOT NULL DEFAULT 'manual',
    status TEXT NOT NULL DEFAULT 'queued'
      CHECK (status IN ('queued','translating','review','approved','error','stale')),
    error_message TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TEXT,
    UNIQUE(resource_type, resource_id, source_locale, target_locale)
  )`,
  `CREATE INDEX IF NOT EXISTS idx_translation_jobs_status ON translation_jobs(status, updated_at DESC)`,
  `CREATE INDEX IF NOT EXISTS idx_translation_jobs_resource ON translation_jobs(resource_type, resource_id)`
];

export async function ensureTranslationSchema(db) {
  for (const sql of TRANSLATION_SCHEMA) await db.prepare(sql).run();
}
