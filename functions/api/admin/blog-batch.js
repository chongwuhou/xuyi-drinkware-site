// Single reviewed Blog batch writer. D1 remains the only content authority.
// The endpoint is generic and follows the configured publish-ready locales.
// Existing D1 records are never overwritten by a batch rerun.
import { authorizedReviewedBlogBatchRequest } from "../../_shared/build-auth.js";
import { ensureBlogSchema, listBlogPosts } from "../../_shared/blog-cms-records.js";
import { sortLocalizedBlogIndexByD1Order } from "../../_shared/blog-cms-index.js";
import { ensureTranslationSchema } from "../../_shared/translation.js";
import { bumpPublishRevision, loadLanguageConfig, publicLanguages } from "../../_shared/site-settings.js";
import { repairReviewedBlogSource } from "../../_shared/blog-source-repairs.js";

const reply = (body, status = 200) => Response.json(body, {
  status,
  headers: { "cache-control": "no-store", "x-robots-tag": "noindex,nofollow,noarchive" }
});
const count = (value, part) => String(value).split(part).length - 1;
const countPattern = (value, pattern) => String(value).match(pattern)?.length || 0;
const hasClass = (html, className) => new RegExp(`<[^>]+\\bclass="[^"]*\\b${className}\\b[^"]*"[^>]*>`, "i").test(String(html));
const unsafeHtml = /<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:/i;
const slugPattern = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

function configuredLocales(config) {
  return publicLanguages(config).filter(item => item.code !== config.sourceLocale).map(item => item.code);
}

function validatePayload(payload, locales) {
  if (!payload || !Array.isArray(payload.posts) || payload.posts.length < 1 || payload.posts.length > 12 ||
      !Array.isArray(payload.translations) || !Array.isArray(payload.indexCards)) {
    throw Error("A reviewed Blog batch must contain posts, translations and index cards.");
  }
  const expected = new Set();
  for (const item of payload.posts) {
    const slug = String(item?.slug || "");
    const post = item?.post;
    if (!slugPattern.test(slug) || expected.has(slug) || post?.slug !== slug) throw Error("Unexpected or duplicate reviewed article: " + slug);
    if (typeof post.title !== "string" || post.title.length < 12 ||
        typeof post.description !== "string" || post.description.length < 25 ||
        typeof post.intro !== "string" || post.intro.length < 50 ||
        !/^\/(?:assets\/(?:blog|editorial|curated-hd|products)|media\/(?:blog|ppt|excel))\/[a-z0-9_-]+\.webp$/.test(String(post.cover || "")) ||
        !Array.isArray(post.sections) || post.sections.length !== 7 || post.sections.some(section => String(section?.paragraph || "").length < 650) ||
        !Array.isArray(post.checklist) || post.checklist.length !== 10 ||
        !Array.isArray(post.faqs) || post.faqs.length !== 4 ||
        post.faqs.some(item => !item || typeof item.question !== "string" || !item.question.trim() || typeof item.answer !== "string" || !item.answer.trim()) ||
        !Array.isArray(post.related) || post.related.length !== 3 ||
        !Array.isArray(post.product_notes) || post.product_notes.length !== 3 ||
        JSON.stringify(post).length > 100000) {
      throw Error("Reviewed article content failed validation: " + slug);
    }
    expected.add(slug);
  }
  const expectedCells = expected.size * locales.length;
  if (payload.translations.length !== expectedCells || payload.indexCards.length !== expectedCells) {
    throw Error("The batch must contain one reviewed article page and one index card for every configured publish-ready locale.");
  }

  const seenTranslations = new Set();
  for (const item of payload.translations) {
    const route = String(item?.route || "");
    const match = /^\/blog\/([a-z0-9-]+)\/$/.exec(route);
    const locale = String(item?.locale || "");
    const key = route + "|" + locale;
    const html = String(item?.mainHtml || "");
    const requiredPageMarkers = [
      '<section class="page-intro">',
      '<h1>',
      '<section class="section blog-editorial">',
      'class="blog-detail__cover"',
      'class="blog-editorial__body"',
      'class="blog-meta"',
      'class="blog-editorial__cta"'
    ];
    if (!match || !expected.has(match[1]) || !locales.includes(locale) || seenTranslations.has(key) ||
        String(item?.title || "").length < 12 || String(item?.description || "").length < 25 ||
        html.length < 5000 || html.length > 250000 || unsafeHtml.test(html) ||
        (!requiredPageMarkers.every(marker => marker.startsWith("class=") ? hasClass(html, marker.slice(7, -1)) : html.includes(marker))) ||
        count(html, 'id="primary-sources"') !== 1 || count(html, 'class="blog-editorial__product-link"') !== 3 ||
        count(html, 'class="blog-related__item"') !== 3 || count(html, 'class="blog-buyer-matrix"') !== 1 || count(html, "<details>") !== 4) {
      throw Error("Reviewed translation failed validation: " + key);
    }
    seenTranslations.add(key);
  }
  for (const slug of expected) for (const locale of locales) {
    if (!seenTranslations.has("/blog/" + slug + "/|" + locale)) throw Error("Missing reviewed translation: " + slug + "|" + locale);
  }

  const seenCards = new Set();
  for (const item of payload.indexCards) {
    const slug = String(item?.slug || "");
    const locale = String(item?.locale || "");
    const key = slug + "|" + locale;
    const html = String(item?.html || "");
    const hrefPattern = new RegExp('href="(?:/[^"]+)?/blog/' + slug + '/"', "g");
    if (!expected.has(slug) || !locales.includes(locale) || seenCards.has(key) || html.length < 100 || html.length > 10000 ||
        unsafeHtml.test(html) || !html.startsWith('<article class="news-card">') || !html.endsWith("</article>") || countPattern(html, hrefPattern) !== 3) {
      throw Error("Reviewed index card failed validation: " + key);
    }
    seenCards.add(key);
  }
  for (const slug of expected) for (const locale of locales) {
    if (!seenCards.has(slug + "|" + locale)) throw Error("Missing reviewed index card: " + slug + "|" + locale);
  }
  return [...expected];
}

function contentForTranslation(item) {
  return JSON.stringify({ title: item.title, description: item.description, mainHtml: item.mainHtml });
}

export async function onRequestPost(context) {
  if (!(await authorizedReviewedBlogBatchRequest(context.request, context.env))) return reply({ error: "Unauthorized reviewed batch request" }, 401);
  const db = context.env.XUYI_DB;
  if (!db) return reply({ error: "XUYI_DB binding missing" }, 503);
  let payload;
  try { payload = await context.request.json(); } catch { return reply({ error: "Invalid JSON" }, 400); }

  try {
    await ensureBlogSchema(db);
    await ensureTranslationSchema(db);
    if (payload?.action === "repair-reviewed-source") {
      return reply(await repairReviewedBlogSource(db));
    }
    const languageConfig = await loadLanguageConfig(db);
    const locales = configuredLocales(languageConfig);
    const slugs = validatePayload(payload, locales);
    const now = new Date().toISOString();

    // Preflight conflicts before any write. A rerun is idempotent only when
    // the current D1 record is byte-for-byte the same reviewed record.
    const newPostStatements = [];
    for (const item of payload.posts) {
      const content = JSON.stringify(item.post);
      const existing = await db.prepare("SELECT status,content_json FROM xuyi_blog_posts WHERE slug=?").bind(item.slug).first();
      if (existing && existing.status !== "published") {
        return reply({ error: "Existing D1 article was changed; batch preserved the owner edit: " + item.slug }, 409);
      }
      if (!existing) newPostStatements.push(db.prepare("INSERT INTO xuyi_blog_posts(slug,status,content_json,published_at) VALUES(?,'published',?,?)").bind(item.slug, content, item.publishedAt || now));
      else if (existing.content_json !== content) return reply({ error: "Existing D1 article was changed; batch preserved the owner edit: " + item.slug }, 409);
    }

    const newTranslationStatements = [];
    for (const item of payload.translations) {
      const resource = "page:" + item.route;
      const translated = contentForTranslation(item);
      const existing = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id=? AND locale=?").bind(resource, item.locale).first();
      if (existing && existing.translated_json !== translated) {
        return reply({ error: "Existing D1 translation was changed; batch preserved the owner edit: " + resource + "|" + item.locale }, 409);
      }
      if (!existing) newTranslationStatements.push(db.prepare("INSERT INTO xuyi_translation_overrides(resource_id,locale,translated_json,reviewed_at) VALUES(?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(resource_id,locale) DO NOTHING").bind(resource, item.locale, translated));
    }
    const insertResults = (newPostStatements.length || newTranslationStatements.length)
      ? await db.batch([...newPostStatements, ...newTranslationStatements]) : [];
    const postsInserted = insertResults.slice(0, newPostStatements.length).reduce((sum, row) => sum + Number(row?.meta?.changes || 0), 0);
    const translationsInserted = insertResults.slice(newPostStatements.length).reduce((sum, row) => sum + Number(row?.meta?.changes || 0), 0);

    const d1Order = (await listBlogPosts(db, "published")).map(post => post.slug);
    if (!d1Order.length || new Set(d1Order).size !== d1Order.length || slugs.some(slug => !d1Order.includes(slug))) {
      return reply({ error: "D1 published Blog order is incomplete or duplicated" }, 409);
    }

    const indexCards = new Map(payload.indexCards.map(item => [item.locale + "|" + item.slug, item.html]));
    const orderStatements = [];
    for (const locale of locales) {
      const row = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id='page:/blog/' AND locale=?").bind(locale).first();
      if (!row?.translated_json) return reply({ error: "Localized Blog index override missing: " + locale }, 409);
      let index; try { index = JSON.parse(row.translated_json); } catch { return reply({ error: "Localized Blog index JSON invalid: " + locale }, 409); }
      const replacements = new Map(slugs.map(slug => [slug, indexCards.get(locale + "|" + slug)]));
      if ([...replacements.values()].some(value => !value)) return reply({ error: "Localized Blog index card missing: " + locale }, 409);
      const ordered = sortLocalizedBlogIndexByD1Order(String(index.mainHtml || ""), d1Order, replacements);
      if (ordered !== index.mainHtml) {
        orderStatements.push(db.prepare("UPDATE xuyi_translation_overrides SET translated_json=?,reviewed_at=CURRENT_TIMESTAMP WHERE resource_id='page:/blog/' AND locale=? AND translated_json=?").bind(JSON.stringify({ ...index, mainHtml: ordered }), locale, row.translated_json));
      }
    }
    const orderResults = orderStatements.length ? await db.batch(orderStatements) : [];
    if (orderResults.some(row => Number(row?.meta?.changes || 0) !== 1)) return reply({ error: "Localized Blog index changed during the conditional D1-order update" }, 409);

    for (const locale of locales) {
      const row = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id='page:/blog/' AND locale=?").bind(locale).first();
      let index; try { index = JSON.parse(row?.translated_json || "{}"); } catch { return reply({ error: "Final localized Blog index JSON invalid: " + locale }, 409); }
      if (sortLocalizedBlogIndexByD1Order(String(index.mainHtml || ""), d1Order) !== index.mainHtml) return reply({ error: "Localized Blog index does not match D1 order: " + locale }, 409);
      for (const slug of slugs) {
        const detail = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id=? AND locale=?").bi…17219 tokens truncated…ontext){
  if(!(await authorizedBuildRequest(context.request,context.env)))return json({error:"Unauthorized"},401);
  const db=context.env.XUYI_DB;
  if(!db)return json({error:"XUYI_DB binding missing"},503);
  try{
    const [state,pages,navigation,redirects,products,catalogProducts,catalogCategories,translations,pageBodies,mediaAlts,productReviews,productSeo,blogPosts]=await Promise.all([
      list(db,"SELECT key,value FROM site_state WHERE key IN ('brand_config','contact_config','language_config','admin_security_config','publish_revision','home_banner_config')"),
      list(db,"SELECT route,label,seo_title,meta_description,robots,sitemap_enabled FROM site_pages ORDER BY route"),
      list(db,"SELECT id,parent_id,label,url,sort_order,new_window FROM site_navigation WHERE enabled=1 ORDER BY sort_order,id"),
      list(db,"SELECT source_path,target_path,status_code FROM site_redirects WHERE enabled=1 ORDER BY source_path"),
      list(db,"SELECT model,content_json,publication_status FROM xuyi_product_content WHERE publication_status='published' ORDER BY model"),
      list(db,"SELECT model,catalog_json,publication_status,sort_order,updated_at FROM xuyi_product_catalog WHERE publication_status='published' ORDER BY sort_order,model"),
      list(db,"SELECT category_key,label,slug,image,description,sort_order FROM xuyi_catalog_categories WHERE enabled=1 ORDER BY sort_order,category_key"),
      list(db,"SELECT resource_id,locale,translated_json FROM xuyi_translation_overrides ORDER BY locale,resource_id"),
      list(db,"SELECT route,main_html FROM xuyi_page_content WHERE publication_status='published' ORDER BY route"),
      list(db,"SELECT path,alt_json FROM xuyi_media_alt ORDER BY path"),
      list(db,"SELECT id,model,rating,author,review_date,content,status FROM xuyi_product_reviews WHERE status='published' ORDER BY model,review_date DESC,id"),
      list(db,"SELECT slug,locale,seo_title,meta_description,updated_at FROM xuyi_product_seo ORDER BY slug,locale"),
      // Keep the build snapshot in the same deterministic order as the live
      // English Blog route. Localized static indexes are rendered from this
      // D1 order so every language presents the same article sequence.
      list(db,"SELECT slug,status,content_json,updated_at,published_at FROM xuyi_blog_posts WHERE status='published' ORDER BY COALESCE(published_at,updated_at) DESC,slug ASC")
    ]);
      const config=Object.fromEntries(state.map(r=>[r.key,r.value]));
      const languageConfig=normalizeLanguageConfig(parseJson(config.language_config,defaultLanguageConfig()));
     const publicLocaleCodes=new Set(publicLanguages(languageConfig).map(item=>item.code));
     const security=parseJson(config.admin_security_config,{});
    const adminPath=security.adminPath||"admin";
    if(typeof adminPath!=="string"||!/^[a-z0-9][a-z0-9-]{2,47}$/.test(adminPath))
      throw new Error("Invalid XUYI admin route");
    const onlyRoutes=pages.filter(r=>(r.route==="/"||/^\/(?:[a-z0-9_-]+\/)+$/.test(r.route))&&r.route.length<=300);
    const onlyProducts=products.filter(r=>/^[a-zA-Z0-9_\-\u4e00-\u9fff]{1,80}$/.test(r.model));
    const onlyBlogPosts=blogPosts.flatMap(r=>{
      if(typeof r.slug!=="string"||!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(r.slug)
         ||r.status!=="published"||typeof r.content_json!=="string"||r.content_json.length>100000)return [];
      try{
        const post=JSON.parse(r.content_json);
        if(!post||typeof post!=="object"||Array.isArray(post))return [];
        return [{...post,slug:r.slug,status:"published",updated_at:r.updated_at||"",published_at:r.published_at||""}];
      }catch{return [];}
    });
    return json({
      site:"xuyi-drinkware-site",schemaVersion:1,
      adminPath,
      publishRevision:Number(config.publish_revision||0),
       brand:parseJson(config.brand_config,null),
       contacts:parseJson(config.contact_config,null),
       languages:languageConfig,
      pages:onlyRoutes,navigation,redirects,
       banners:parseJson(config.home_banner_config,null),
      pageBodies:pageBodies.filter(r=>typeof r.route==="string"&&typeof r.main_html==="string")
        .map(r=>({route:r.route,mainHtml:r.main_html})),
       products:onlyProducts.map(r=>({model:r.model,content:parseJson(r.content_json,{})})),
      catalogProducts:catalogProducts
        .filter(r=>/^[a-zA-Z0-9_\-\u4e00-\u9fff]{1,80}$/.test(r.model)&&typeof r.catalog_json==="string")
        .map(r=>({model:r.model,catalog:parseJson(r.catalog_json,null),sortOrder:r.sort_order,updatedAt:r.updated_at||""}))
        .filter(r=>r.catalog&&typeof r.catalog==="object"&&!Array.isArray(r.catalog)),
      catalogCategories:catalogCategories
        .filter(r=>typeof r.category_key==="string"&&typeof r.label==="string"&&typeof r.slug==="string")
        .map(r=>({key:r.category_key,label:r.label,slug:r.slug,image:r.image||"",description:r.description||"",sortOrder:r.sort_order})),
      blogPosts:onlyBlogPosts,
       productSeo:productSeo.filter(r=>/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(r.slug)
         && publicLocaleCodes.has(r.locale)
        && typeof r.seo_title==="string"&&r.seo_title.length<=90
        && typeof r.meta_description==="string"&&r.meta_description.length<=240)
        .map(r=>({slug:r.slug,locale:r.locale,seoTitle:r.seo_title,
          metaDescription:r.meta_description,updatedAt:r.updated_at})),
      productReviews:productReviews
        .filter(r=>/^[a-zA-Z0-9_\-\u4e00-\u9fff]{1,80}$/.test(r.model)
          && Number.isInteger(r.rating)&&r.rating>=1&&r.rating<=5
          && typeof r.author==="string"&&r.author.length>=2&&r.author.length<100
          && /^\d{4}-\d{2}-\d{2}$/.test(r.review_date)
          && typeof r.content==="string"&&r.content.length>=12)
        .map(r=>({id:r.id,model:r.model,rating:r.rating,author:r.author,
          reviewDate:r.review_date,content:r.content,status:"published"})),
       mediaAlts:mediaAlts.filter(r=>/^\/media\/(?:product|page|shared|ppt|excel|group|capability|gallery|blog)\/[a-zA-Z0-9._-]+\.(?:png|jpg|jpeg|webp)$/.test(r.path))
         .map(r=>({path:r.path,translations:parseJson(r.alt_json,{})})),
       translations:translations.map(r=>({resourceId:r.resource_id,locale:r.locale,content:parseJson(r.translated_json,{})}))
    });
  }catch(error){return json({error:"XUYI build snapshot unavailable"},503)}
}

