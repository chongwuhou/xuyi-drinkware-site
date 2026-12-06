// First-install page bootstrap boundary.
//
// It is the only runtime module allowed to know the retired checked-in page
// defaults.  It inserts defaults only when site_pages is empty, and every
// insert is conflict-safe so existing D1/manual values are never overwritten.
import { DEFAULT_PAGES, KNOWN_ROUTES } from "./legacy-page-catalog.js";
import { ensurePageSchema, readPageRows } from "./page-repository.js";

export const bootstrapPageRoutes = () => new Set(KNOWN_ROUTES);

export async function bootstrapEmptyPageCatalog(db) {
  await ensurePageSchema(db);
  const existing = await readPageRows(db);
  if (existing.length) return { inserted: 0, alreadyConfigured: existing.length };

  const statements = DEFAULT_PAGES.map((page) => db.prepare(`INSERT OR IGNORE INTO site_pages
    (route,label,seo_title,meta_description,robots,sitemap_enabled,updated_at)
    VALUES(?,?,?,?,?,?,CURRENT_TIMESTAMP)`)
    .bind(page.route, page.label, page.seoTitle, page.metaDescription,
      page.robots, page.sitemapEnabled ? 1 : 0));
  if (statements.length) await db.batch(statements);
  const after = await readPageRows(db);
  return { inserted: after.length, alreadyConfigured: 0 };
}


