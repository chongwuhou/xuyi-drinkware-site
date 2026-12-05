// Catalog identity adapter.
//
// D1 product/page records are the only runtime catalog source. The checked-in
// manifest is retained only for explicit migration/offline compatibility
// helpers; an authenticated admin request must never silently validate against
// an old catalog when D1 is unavailable.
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

function requireProjection(projection) {
  if (projection === null) {
    throw new Error("D1 catalog projection unavailable; refusing legacy catalog fallback");
  }
  return projection;
}

export async function loadCatalogModels(db) {
  const projection = requireProjection(await readCatalogProjection(db));
  const models = new Set(projection.map(row => clean(row.model)).filter(Boolean));
  for (const row of await productRows(db)) {
    try {
      if (JSON.parse(row.content_json)?.newProduct === true) models.add(clean(row.model));
    } catch { /* malformed content is handled by the owning editor */ }
  }
  return models;
}

export async function hasCatalogModel(db, model, { publishedOnly = false } = {}) {
  const value = clean(model);
  if (!value) return false;
  const projection = requireProjection(await readCatalogProjection(db));
  const row = projection.find(item => clean(item.model) === value);
  if (row) return !publishedOnly || row.publication_status === "published";
  const content = (await productRows(db)).find(item => clean(item.model) === value);
  if (!content) return false;
  try {
    return JSON.parse(content.content_json)?.newProduct === true && (!publishedOnly || content.publication_status === "published");
  } catch { return false; }
}

export async function loadCatalogRoutes(db) {
  const projection = requireProjection(await readCatalogProjection(db));
  const routes = new Set();
  try {
    const pages = (await db.prepare("SELECT route FROM site_pages ORDER BY route").all()).results || [];
    for (const row of pages) {
      const route = clean(row.route);
      if (route) routes.add(route);
    }
  } catch { /* site_pages is optional for the product route set */ }
  const routeRows = [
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

