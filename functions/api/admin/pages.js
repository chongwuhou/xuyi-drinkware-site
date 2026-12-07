import { authorizedBuildRequest } from "../../_shared/build-auth.js";
import {ensureProductSeo,canonicalProductSlug} from "../../_shared/product-seo.js";
import { bootstrapEmptyPageCatalog } from "../../_shared/page-bootstrap.js";
import { ensurePageSchema, readConfiguredPageRoutes, readPageRows, queuePagePublish } from "../../_shared/page-repository.js";

const clean = (value) => String(value ?? "").trim();
const ROBOTS = new Set(["index,follow", "noindex,follow", "noindex,nofollow"]);

function response(data, status = 200) {
  return Response.json(data, {
    status,
    headers: {
      "cache-control": "no-store",
      "x-robots-tag": "noindex, nofollow, noarchive"
    }
  });
}

async function requireAdmin(context) {
  if (!clean(context.env.ADMIN_TOKEN)) return response({ error: "ADMIN_TOKEN is not configured" }, 503);
  if (!(await authorizedBuildRequest(context.request, context.env))) return response({ error: "Unauthorized" }, 401);
  if (!context.env.XUYI_DB) return response({ error: "XUYI_DB binding missing" }, 503);
  return null;
}

export function validatePages(input, knownRoutes = new Set()) {
  if (!Array.isArray(input) || !input.length) {
    throw new Error("Page list must contain at least one configured page");
  }
  const seen = new Set();
  return input.map((row) => {
    const route = clean(row?.route);
    const label = clean(row?.label);
    const seoTitle = clean(row?.seoTitle);
    const metaDescription = clean(row?.metaDescription);
    const robots = clean(row?.robots) || "noindex,nofollow";
    if (!knownRoutes.has(route)) throw new Error("Unknown configured page: " + route);
    if (seen.has(route)) throw new Error("Duplicate managed page: " + route);
    if (!label || label.length > 120) throw new Error("Invalid page label: " + route);
    if (seoTitle.length > 90) throw new Error("SEO title is too long: " + route);
    if (metaDescription.length > 240) throw new Error("Meta description is too long: " + route);
    if (!ROBOTS.has(robots)) throw new Error("Invalid robots value: " + route);
    seen.add(route);
    return {
      route, label, seoTitle, metaDescription, robots,
      sitemapEnabled: row?.sitemapEnabled !== false
    };
  });
}

export async function onRequestGet(context) {
  const denied = await requireAdmin(context);
  if (denied) return denied;
  const db = context.env.XUYI_DB;
  await ensurePageSchema(db);
  const bootstrap = await bootstrapEmptyPageCatalog(db);
  return response({ pages: await readPageRows(db), usingDefaults: bootstrap.inserted > 0, bootstrap });
}

export async function onRequestPost(context) {
  const denied = await requireAdmin(context);
  if (denied) return denied;
  const db = context.env.XUYI_DB;
  await ensurePageSchema(db);
  await bootstrapEmptyPageCatalog(db);
  let payload;
  try { payload = await context.request.json(); }
  catch { return response({ error: "Invalid JSON" }, 400); }
  if (payload.action !== "save_pages") return response({ error: "Unknown action" }, 400);
  try {
    // Normal editor saves validate against the current D1-managed route set.
    // The legacy catalog is allowed only inside the empty-database bootstrap.
    const knownRoutes=new Set(await readConfiguredPageRoutes(db));
    const pages = validatePages(payload.pages,knownRoutes);
    // NEVER DELETE all of site_pages during an ordinary editor save: source
    // approved LO/G/transparent/new-model records would disappear forever.
    // Update the known rows and retain every other D1-owned route.
    const prior=(await db.prepare("SELECT route,seo_title,meta_description FROM site_pages").all()).results||[];
    const priorByRoute=new Map(prior.map(row=>[row.route,row]));
    const statements = [];
    await ensureProductSeo(db);
    for (const page of pages) {
      statements.push(db.prepare(`INSERT INTO site_pages
        (route,label,seo_title,meta_description,robots,sitemap_enabled,updated_at)
        VALUES(?,?,?,?,?,?,CURRENT_TIMESTAMP)
        ON CONFLICT(route) DO UPDATE SET label=excluded.label,
        seo_title=excluded.seo_title,meta_description=excluded.meta_description,
        robots=excluded.robots,sitemap_enabled=excluded.sitemap_enabled,
        updated_at=CURRENT_TIMESTAMP`)
        .bind(page.route, page.label, page.seoTitle, page.metaDescription, page.robots, page.sitemapEnabled ? 1 : 0));
      const old=priorByRoute.get(page.route);
      if(old&&page.route.startsWith("/products/")&&page.route!=="/products/"&&
         (old.seo_title!==page.seoTitle||old.meta_description!==page.metaDescription)&&
         page.seoTitle&&page.metaDescription){
        const slug=canonicalProductSlug(page.route.split("/")[2].replace(/---$/,"透明款"));
        statements.push(db.prepare("INSERT INTO xuyi_product_seo (slug,locale,seo_title,meta_description,updated_at) VALUES(?,'en',?,?,CURRENT_TIMESTAMP) "+
          "ON CONFLICT(slug,locale) DO UPDATE SET seo_title=excluded.seo_title,meta_description=excluded.meta_description,updated_at=CURRENT_TIMESTAMP")
          .bind(slug,page.seoTitle,page.metaDescription));
      }
    }
    await db.batch(statements);
    return response({ saved: true, count: pages.length, ...(await queuePagePublish(db)) });
  } catch (error) {
    return response({ error: clean(error?.message || error) }, 400);
  }
}


