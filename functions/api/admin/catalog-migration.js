// One-time, create-only migration for the complete product catalog projection.
//
// xuyi_product_content remains the editable business-content owner. This table
// owns the catalog identity that used to be assembled from checked-in source
// files: slug, category, variants, approved media and source facts. The route
// never overwrites an existing row; a mismatch is a hard conflict so an
// operator cannot accidentally erase an admin edit or a prior migration.
import { authorizeAdminRequest } from "../../_shared/admin-security.js";
import { bumpPublishRevision } from "../../_shared/site-settings.js";

const json = (body, status = 200) => Response.json(body, {
  status,
  headers: { "cache-control": "no-store", "x-robots-tag": "noindex,nofollow,noarchive" }
});
const MODEL = /^[a-zA-Z0-9_\-\u4e00-\u9fff]{1,80}$/;
const SLUG = /^[a-z0-9][a-z0-9-]{1,120}$/;
// Existing reviewed LO catalog images are deployed under /assets/lo/ while
// R2-backed media uses /media/<kind>/.  Both are approved catalog image
// namespaces; arbitrary asset paths must still fail closed.
const MEDIA = /^(?:\/media\/[a-z]+|\/assets\/lo)\/[a-zA-Z0-9._-]{3,180}\.(?:webp|jpg|png)$/;

function stable(value) {
  if (Array.isArray(value)) return "[" + value.map(stable).join(",") + "]";
  if (value && typeof value === "object") {
    return "{" + Object.keys(value).sort().map(key => JSON.stringify(key) + ":" + stable(value[key])).join(",") + "}";
  }
  return JSON.stringify(value);
}

function clean(value, max = 1000) {
  return String(value ?? "").trim().slice(0, max);
}

function normalizeCategory(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw Error("Invalid catalog category");
  const item = {
    key: clean(value.key, 120), label: clean(value.label, 160), slug: clean(value.slug, 120),
    image: clean(value.image, 220), description: clean(value.description, 800),
    sortOrder: Number(value.sortOrder)
  };
  if (!item.key || !item.label || !SLUG.test(item.slug) || !Number.isInteger(item.sortOrder))
    throw Error("Invalid catalog category identity");
  if (item.image && !MEDIA.test(item.image)) throw Error("Invalid catalog category image");
  return item;
}

function normalizeCatalog(model, value) {
  if (!MODEL.test(model) || !value || typeof value !== "object" || Array.isArray(value))
    throw Error("Invalid product catalog record: " + model);
  const catalog = JSON.parse(JSON.stringify(value));
  if (String(catalog.model || model) !== model) throw Error("Catalog model mismatch: " + model);
  catalog.model = model;
  if (!SLUG.test(String(catalog.slug || ""))) throw Error("Invalid product slug: " + model);
  if (!clean(catalog.category, 120) || !clean(catalog.name, 240)) throw Error("Catalog identity is incomplete: " + model);
  if (!Array.isArray(catalog.images) || !catalog.images.length || catalog.images.some(image => !MEDIA.test(String(image))))
    throw Error("Catalog media is incomplete: " + model);
  if (catalog.variants !== undefined && (!Array.isArray(catalog.variants) || catalog.variants.length < 1))
    throw Error("Catalog variants are invalid: " + model);
  const encoded = JSON.stringify(catalog);
  if (encoded.length > 120000) throw Error("Catalog record is too large: " + model);
  return catalog;
}

async function ensure(db) {
  await db.prepare(`CREATE TABLE IF NOT EXISTS xuyi_product_catalog(
    model TEXT PRIMARY KEY,
    catalog_json TEXT NOT NULL DEFAULT '{}',
    publication_status TEXT NOT NULL DEFAULT 'published' CHECK(publication_status IN ('draft','published')),
    sort_order INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`).run();
  try { await db.prepare("ALTER TABLE xuyi_product_catalog ADD COLUMN sort_order INTEGER NOT NULL DEFAULT 0").run(); }
  catch (error) { if (!/duplicate column|already exists/i.test(String(error?.message || error))) throw error; }
  await db.prepare(`CREATE TABLE IF NOT EXISTS xuyi_catalog_categories(
    category_key TEXT PRIMARY KEY,
    label TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    image TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    enabled INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`).run();
}

async function authorized(context) {
  if (!context.env.XUYI_DB) return json({ error: "XUYI_DB unavailable" }, 503);
  if (!(await authorizeAdminRequest(context.request, context.env))) return json({ error: "Unauthorized" }, 401);
  return null;
}

export async function onRequestGet(context) {
  const denied = await authorized(context); if (denied) return denied;
  const db = context.env.XUYI_DB; await ensure(db);
  const [products, categories] = await Promise.all([
    db.prepare("SELECT model,publication_status,sort_order,updated_at FROM xuyi_product_catalog ORDER BY sort_order,model").all(),
    db.prepare("SELECT category_key,label,slug,sort_order,enabled,updated_at FROM xuyi_catalog_categories ORDER BY sort_order,category_key").all()
  ]);
  return json({
    schemaVersion: 1,
    products: products.results || [],
    categories: categories.results || []
  });
}

export async function onRequestPost(context) {
  const denied = await authorized(context); if (denied) return denied;
  let payload;
  try { payload = await context.request.json(); } catch { return json({ error: "Invalid JSON" }, 400); }
  if (payload?.site !== "xuyi-drinkware-site" || payload?.schemaVersion !== 1 ||
      !Array.isArray(payload.records) || !payload.records.length ||
      !Array.isArray(payload.categories) || !payload.categories.length) {
    return json({ error: "A complete XUYI catalog migration payload is required" }, 400);
  }

  const seenModels = new Set(), records = [], seenCategories = new Set(), seenCategorySlugs = new Set(), categories = [];
  try {
    for (const category of payload.categories) {
      const item = normalizeCategory(category);
      if (seenCategories.has(item.key) || seenCategorySlugs.has(item.slug)) throw Error("Duplicate catalog category: " + item.key);
      seenCategories.add(item.key); seenCategorySlugs.add(item.slug); categories.push(item);
    }
    for (const record of payload.records) {
      const model = clean(record?.model, 80);
      const catalog = normalizeCatalog(model, record?.catalog);
      if (!seenCategories.has(String(catalog.category).trim())) throw Error("Unknown catalog category: " + model);
      const sortOrder = Number(record?.sortOrder);
      if (!Number.isInteger(sortOrder)) throw Error("Invalid catalog sort order: " + model);
      if (seenModels.has(model)) throw Error("Duplicate catalog model: " + model);
      seenModels.add(model); records.push({ model, catalog, sortOrder });
    }
  } catch (error) { return json({ error: String(error.message || error) }, 400); }

  const db = context.env.XUYI_DB; await ensure(db);
  // Read the complete D1-owned sets. Do not build a large IN (...) list: the
  // catalog is intentionally unbounded by a hardcoded product count and D1
  // SQL-variable limits vary between local and Pages runtimes.
  const existingProducts = (await db.prepare("SELECT model,catalog_json,publication_status,sort_order FROM xuyi_product_catalog").all()).results || [];
  const existingCategories = (await db.prepare("SELECT category_key,label,slug,image,description,sort_order FROM xuyi_catalog_categories").all()).results || [];
  const productMap = new Map(existingProducts.map(row => [row.model, row]));
  const categoryMap = new Map(existingCategories.map(row => [row.category_key, row]));
  const categorySlugMap = new Map(existingCategories.map(row => [row.slug, row.category_key]));
  try {
    for (const item of records) {
      const prior = productMap.get(item.model);
      if (prior && (prior.publication_status !== "published" || Number(prior.sort_order) !== item.sortOrder || stable(JSON.parse(prior.catalog_json)) !== stable(item.catalog)))
        throw Error("Existing catalog model differs; no overwrite attempted: " + item.model);
    }
    for (const item of categories) {
      if (categorySlugMap.has(item.slug) && categorySlugMap.get(item.slug) !== item.key)
        throw Error("Existing catalog category slug differs; no overwrite attempted: " + item.key);
      const prior = categoryMap.get(item.key);
      if (prior && stable({ key: prior.category_key, label: prior.label, slug: prior.slug, image: prior.image, description: prior.description, sortOrder: prior.sort_order }) !== stable(item))
        throw Error("Existing catalog category differs; no overwrite attempted: " + item.key);
    }
  } catch (error) { return json({ error: String(error.message || error) }, 409); }

  const statements = [];
  for (const item of records) if (!productMap.has(item.model)) {
    statements.push(db.prepare(`INSERT OR IGNORE INTO xuyi_product_catalog(model,catalog_json,publication_status,sort_order,updated_at)
      VALUES(?,?,'published',?,CURRENT_TIMESTAMP)`).bind(item.model, JSON.stringify(item.catalog), item.sortOrder));
  }
  for (const item of categories) if (!categoryMap.has(item.key)) {
    statements.push(db.prepare(`INSERT OR IGNORE INTO xuyi_catalog_categories(category_key,label,slug,image,description,sort_order,enabled,updated_at)
      VALUES(?,?,?,?,?,?,1,CURRENT_TIMESTAMP)`).bind(item.key, item.label, item.slug, item.image, item.description, item.sortOrder));
  }
  for (let offset = 0; offset < statements.length; offset += 50) await db.batch(statements.slice(offset, offset + 50));
  if (statements.length) await bumpPublishRevision(db);

  const finalProducts = (await db.prepare("SELECT model,catalog_json,publication_status,sort_order FROM xuyi_product_catalog").all()).results || [];
  const finalCategories = (await db.prepare("SELECT category_key,label,slug,image,description,sort_order FROM xuyi_catalog_categories").all()).results || [];
  const finalProductMap = new Map(finalProducts.map(row => [row.model, row]));
  const finalCategoryMap = new Map(finalCategories.map(row => [row.category_key, row]));
  for (const item of records) {
    const row = finalProductMap.get(item.model);
    if (!row || row.publication_status !== "published" || Number(row.sort_order) !== item.sortOrder || stable(JSON.parse(row.catalog_json)) !== stable(item.catalog))
      return json({ error: "D1 catalog product read-back mismatch: " + item.model }, 503);
  }
  for (const item of categories) {
    const row = finalCategoryMap.get(item.key);
    if (!row || stable({ key: row.category_key, label: row.label, slug: row.slug, image: row.image, description: row.description, sortOrder: row.sort_order }) !== stable(item))
      return json({ error: "D1 catalog category read-back mismatch: " + item.key }, 503);
  }
  return json({
    saved: true,
    unchanged: statements.length === 0,
    requestedProducts: records.length,
    publishedProducts: records.length,
    requestedCategories: categories.length,
    savedCategories: categories.length
  });
}
