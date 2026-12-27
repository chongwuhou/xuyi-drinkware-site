// D1 repository for editable ordinary-page records.
//
// This module owns reads and writes only.  First-install defaults live in the
// explicit page-bootstrap module so a normal editor read can never silently
// switch to a checked-in catalog.
const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS site_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`,
  `CREATE TABLE IF NOT EXISTS site_pages (
    route TEXT PRIMARY KEY,
    label TEXT NOT NULL,
    seo_title TEXT NOT NULL DEFAULT '',
    meta_description TEXT NOT NULL DEFAULT '',
    robots TEXT NOT NULL DEFAULT 'index,follow'
      CHECK (robots IN ('index,follow','noindex,follow','noindex,nofollow')),
    sitemap_enabled INTEGER NOT NULL DEFAULT 1 CHECK (sitemap_enabled IN (0,1)),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`
];

const toPage = (row) => ({
  route: String(row.route || ""),
  label: String(row.label || ""),
  seoTitle: String(row.seo_title || ""),
  metaDescription: String(row.meta_description || ""),
  robots: String(row.robots || "noindex,nofollow"),
  sitemapEnabled: Boolean(row.sitemap_enabled)
});

export async function ensurePageSchema(db) {
  for (const sql of SCHEMA) await db.prepare(sql).run();
}

export async function readPageRows(db) {
  const result = await db.prepare(`SELECT route,label,seo_title,meta_description,robots,sitemap_enabled
    FROM site_pages ORDER BY route`).all();
  return (result.results || []).map(toPage);
}

export async function readConfiguredPageRoutes(db) {
  const rows = await db.prepare("SELECT route FROM site_pages ORDER BY route").all();
  return (rows.results || []).map((row) => String(row.route || "")).filter(Boolean);
}

export async function queuePagePublish(db) {
  const now = new Date().toISOString();
  await db.batch([
    db.prepare(`INSERT INTO site_state(key,value,updated_at) VALUES('publish_revision','1',CURRENT_TIMESTAMP)
      ON CONFLICT(key) DO UPDATE SET value=CAST(site_state.value AS INTEGER)+1,updated_at=CURRENT_TIMESTAMP`),
    db.prepare(`INSERT INTO site_state(key,value,updated_at) VALUES('publish_requested_at',?,CURRENT_TIMESTAMP)
      ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=CURRENT_TIMESTAMP`).bind(now)
  ]);
  const row = await db.prepare("SELECT value FROM site_state WHERE key='publish_revision'").first();
  return { revision: Number(row?.value || 0), requestedAt: now };
}


