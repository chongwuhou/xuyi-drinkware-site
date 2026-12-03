// Catalog identity adapter.
//
// D1 product/page records are consulted first by authenticated admin
// operations. The checked-in manifest is isolated here as a temporary
// fallback for the legacy catalog that has not yet been migrated into D1.
// No other runtime module should import the legacy manifest directly.
import { MANAGED_MODELS, MANAGED_ROUTES } from "./legacy-catalog-compat.js";
import { canonicalProductSlug } from "./product-seo.js";
import { readCatalogProjection } from "./product-catalog.js";

const clean = (value) => String(value ?? "").trim();

export function legacyCatalogModels() {
  return new Set(MANAGED_MODELS);
}

export function legacyCatalogRoutes() {
  return new Set(MANAGED_ROUTES);
}

async function productRows(db) {
  try {
    return (await db.prepare(
      "SELECT model,publication_status,content_json FROM xuyi_product_content ORDER BY model"
    ).all()).results || [];
  } catch {
    return [];
  }
}

export async function loadCatalogModels(db) {
  const projection = await readCatalogProjection(db);
  if (projection !== null) {
    const models = new Set(projection.map(row => clean(row.model)).filter(Boolean));
    for (const row of await productRows(db)) {
      try {
        if (JSON.parse(row.content_json)?.newProduct === true) models.add(clean(row.model));
      } catch { /* malformed content is handled by the owning editor */ }
    }
    return models;
  }
  const models = legacyCatalogModels();
  for (const row of await productRows(db)) {
    const model = clean(row.model);
    if (model) models.add(model);
  }
  return models;
}

export async function hasCatalogModel(db, model, { publishedOnly = false } = {}) {
  const value = clean(model);
  if (!value) return false;
  const projection = await readCatalogProjection(db);
  if (projection !== null) {
    const row = projection.find(item => clean(item.model) === value);
    if (row) return !publishedOnly || row.publication_status === "published";
    const content = (await productRows(db)).find(item => clean(item.model) === value);
    if (!content) return false;
    try {
      return JSON.parse(content.content_json)?.newProduct === true && (!publishedOnly || content.publication_status === "published");
    } catch { return false; }
  }
  if (MANAGED_MODELS.has(value)) return true;
  const row = (await productRows(db)).find(item => clean(item.model) === value);
  if (!row) return false;
  return !publishedOnly || row.publication_status === "published";
}

export async function loadCatalogRoutes(db) {
  const projection = await readCatalogProjection(db);
  const routes = projection === null ? legacyCatalogRoutes() : new Set();
  try {
    const pages = (await db.prepare("SELECT route FROM site_pages ORDER BY route").all()).results || [];
    for (const row of pages) {
      const route = clean(row.route);
      if (route) routes.add(route);
    }
  } catch {
    // The legacy fallback remains available on a first-install database.
  }
  const routeRows = projection === null ? await productRows(db) : [
    ...projection,
    ...(await productRows(db)).filter(row => {
      try { return JSON.parse(row.content_json)?.newProduct === true; } catch { return false; }
    })
  ];
  for (const row of routeRows) {
    const model = clean(row.model);
    if (model) routes.add("/products/" + canonicalProductSlug(model) + "/");
  }
  return routes;
}

export function catalogSlugs(models) {
  return [...models].map(canonicalProductSlug);
}
