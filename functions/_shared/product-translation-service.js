import { canonicalProductSlug, ensureProductSeo } from "./product-seo.js";
import { readCatalogProjection } from "./product-catalog.js";

export function productSlugFromRoute(route) {
  const match = /^\/products\/([a-z0-9][a-z0-9-]{1,63})\/$/.exec(route);
  return match ? match[1] : "";
}

export async function assertPublishedProduct(db, rawSlug) {
  const aliases = [rawSlug, rawSlug.replace(/-transparent$/, "透明款"), rawSlug.replace(/---$/, "透明款")];
  const normalizedAliases = [...new Set(aliases.map(value => String(value).trim().toLowerCase()))];
  const marks = normalizedAliases.map(() => "?").join(",");
  let contentRecord;
  try {
    contentRecord = await db.prepare(
      "SELECT publication_status FROM xuyi_product_content WHERE lower(model) IN (" + marks + ") LIMIT 1"
    ).bind(...normalizedAliases).first();
  } catch {
    throw Error("Unable to validate D1 product route");
  }
  if (contentRecord?.publication_status === "published") return;

  const catalog = await readCatalogProjection(db);
  const catalogRecord = catalog?.find(row => normalizedAliases.includes(String(row.model || "").trim().toLowerCase()));
  if (catalogRecord?.publication_status === "published") return;

  throw Error("Product must be published in English before translating");
}

export async function productSeoStatement(db, route, locale, title, description) {
  await ensureProductSeo(db);
  const slug = canonicalProductSlug(route.split("/")[2].replace(/---$/, "透明款"));
  return db.prepare("INSERT INTO xuyi_product_seo(slug,locale,seo_title,meta_description,updated_at) VALUES(?,?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(slug,locale) DO UPDATE SET seo_title=excluded.seo_title,meta_description=excluded.meta_description,updated_at=CURRENT_TIMESTAMP")
    .bind(slug, locale, title, description);
}

