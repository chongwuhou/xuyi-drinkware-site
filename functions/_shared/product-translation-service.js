import { canonicalProductSlug, ensureProductSeo } from "./product-seo.js";

export function productSlugFromRoute(route) {
  const match = /^\/products\/([a-z0-9][a-z0-9-]{1,63})\/$/.exec(route);
  return match ? match[1] : "";
}

export async function assertPublishedProduct(db, rawSlug) {
  const aliases = [rawSlug, rawSlug.replace(/-transparent$/, "透明款"), rawSlug.replace(/---$/, "透明款")];
  const marks = aliases.map(() => "?").join(",");
  let record;
  try {
    record = await db.prepare("SELECT publication_status FROM xuyi_product_content WHERE model IN (" + marks + ") LIMIT 1").bind(...aliases).first();
  } catch {
    throw Error("Unable to validate D1 product route");
  }
  if (record?.publication_status !== "published") throw Error("Product must be published in English before translating");
}

export async function productSeoStatement(db, route, locale, title, description) {
  await ensureProductSeo(db);
  const slug = canonicalProductSlug(route.split("/")[2].replace(/---$/, "透明款"));
  return db.prepare("INSERT INTO xuyi_product_seo(slug,locale,seo_title,meta_description,updated_at) VALUES(?,?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(slug,locale) DO UPDATE SET seo_title=excluded.seo_title,meta_description=excluded.meta_description,updated_at=CURRENT_TIMESTAMP")
    .bind(slug, locale, title, description);
}

