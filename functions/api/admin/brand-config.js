import { brandPublicPayload, loadBrandConfigFromD1, normalizeBrandConfig } from "../../_shared/brand-config.js";
import { authorizedBuildRequest } from "../../_shared/build-auth.js";
import { bumpPublishRevision } from "../../_shared/site-settings.js";

const clean = (value) => String(value ?? "").trim();

function response(data, status = 200) {
  return Response.json(data, {
    status,
    headers: {
      "cache-control": "no-store",
      "x-robots-tag": "noindex, nofollow, noarchive"
    }
  });
}

async function ensureState(db) {
  await db.prepare(`CREATE TABLE IF NOT EXISTS site_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`).run();
}

export async function onRequestGet(context) {
  if (!clean(context.env.ADMIN_TOKEN)) return response({ error: "ADMIN_TOKEN is not configured" }, 503);
  if (!(await authorizedBuildRequest(context.request, context.env))) return response({ error: "Unauthorized" }, 401);
  const db = context.env.XUYI_DB;
  if (!db) return response({ error: "XUYI_DB binding missing" }, 503);
  const stored = await loadBrandConfigFromD1(db);
  if (!stored) return response({ source:"xuyi-default",updatedAt:"",config:{
    identity:{legalName:"XUYI Bottles",displayName:"XUYI Bottles",textName:"XUYI",upperName:"XUYI",filterBrandName:"XUYI Bottles",acronym:"XY"},
    contact:{email:"Janey@xuyibottles.com",phoneDisplay:"+86 153 9589 7937",phoneE164:"+8615395897937",whatsappUrl:"https://wa.me/8615395897937",address:"Taizhou, China"},
    logos:{header:{src:"/favicon.svg",alt:"XUYI Bottles"},footer:{src:"/favicon.svg",alt:"XUYI Bottles"}},
    social:{},footer:{about:"Plastic drinkware and custom bottle sourcing.",contactHeading:"Contact XUYI",copyright:"XUYI Bottles"},
    seo:{home:{en:{title:"Custom Plastic Water Bottles | XUYI Bottles",description:"Wholesale custom plastic water bottles and private-label drinkware."}}}
  }});
  return response(brandPublicPayload(stored.config, stored.updatedAt));
}

export async function onRequestPost(context) {
  if (!clean(context.env.ADMIN_TOKEN)) return response({ error: "ADMIN_TOKEN is not configured" }, 503);
  if (!(await authorizedBuildRequest(context.request, context.env))) return response({ error: "Unauthorized" }, 401);
  const db = context.env.XUYI_DB;
  if (!db) return response({ error: "XUYI_DB binding missing" }, 503);
  await ensureState(db);
  let payload;
  try { payload = await context.request.json(); }
  catch { return response({ error: "Invalid JSON" }, 400); }
  try {
    const previous = await loadBrandConfigFromD1(db);
    const config = normalizeBrandConfig(payload.config);
    // Keep the brand change and its publish version in the same transaction.
    const { revision, requestedAt } = await bumpPublishRevision(db, [
      db.prepare(`INSERT INTO site_state(key,value,updated_at) VALUES('brand_config',?,CURRENT_TIMESTAMP)
        ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=CURRENT_TIMESTAMP`).bind(JSON.stringify(config))
    ]);
    try {
      const previousDefault = previous?.config?.email?.defaultFromName || "";
      await db.prepare(`UPDATE form_smtp_settings
        SET from_name=?,updated_at=CURRENT_TIMESTAMP
        WHERE id=1 AND (from_name='' OR from_name=?)`)
        .bind(config.email.defaultFromName, previousDefault)
        .run();
    } catch {
      // The form schema may not be initialized on a brand-new site yet.
    }
    return response({ saved: true, revision, requestedAt, config });
  } catch (error) {
    return response({ error: clean(error?.message || error) }, 400);
  }
}
