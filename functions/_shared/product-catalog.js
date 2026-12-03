// D1 catalog projection helpers. The catalog table owns identity/media while
// xuyi_product_content remains the editable overlay used by the admin editor.

export async function ensureProductCatalogTable(db) {
  await db.prepare(`CREATE TABLE IF NOT EXISTS xuyi_product_catalog(
    model TEXT PRIMARY KEY,
    catalog_json TEXT NOT NULL DEFAULT '{}',
    publication_status TEXT NOT NULL DEFAULT 'published' CHECK(publication_status IN ('draft','published')),
    sort_order INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`).run();
  try { await db.prepare("ALTER TABLE xuyi_product_catalog ADD COLUMN sort_order INTEGER NOT NULL DEFAULT 0").run(); }
  catch (error) { if (!/duplicate column|already exists/i.test(String(error?.message || error))) throw error; }
}

export async function seedNewProductCatalog(db, model, content, status) {
  await ensureProductCatalogTable(db);
  const next = await db.prepare("SELECT COALESCE(MAX(sort_order),-1)+1 AS sortOrder FROM xuyi_product_catalog").first();
  const catalog = {
    ...content,
    model,
    slug: model.toLowerCase(),
    images: [content.image],
    variants: [{ ...content, model }],
    manualNew: true
  };
  await db.prepare(`INSERT OR IGNORE INTO xuyi_product_catalog(model,catalog_json,publication_status,sort_order,updated_at)
    VALUES(?,?,?, ?,CURRENT_TIMESTAMP)`).bind(model, JSON.stringify(catalog), status === "published" ? "published" : "draft", Number(next?.sortOrder || 0)).run();
}

export async function readCatalogProjection(db) {
  try {
    return (await db.prepare("SELECT model,catalog_json,publication_status,sort_order FROM xuyi_product_catalog ORDER BY sort_order,model").all()).results || [];
  } catch (error) {
    if (/no such table/i.test(String(error?.message || error))) return null;
    throw error;
  }
}
