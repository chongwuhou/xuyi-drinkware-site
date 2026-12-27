// One-time, create-only migration for the reviewed product editorial bundle.
// The release renderer reads the resulting D1 site_state value; this file is
// never a runtime fallback or a second editable content owner.
import { authorizedExplicitPublishRequest } from "../../_shared/build-auth.js";
import { bumpPublishRevision } from "../../_shared/site-settings.js";

const json = (body, status = 200) => Response.json(body, {
  status,
  headers: { "cache-control": "no-store", "x-robots-tag": "noindex,nofollow,noarchive" }
});

function stable(value) {
  if (Array.isArray(value)) return "[" + value.map(stable).join(",") + "]";
  if (value && typeof value === "object") {
    return "{" + Object.keys(value).sort().map(key => JSON.stringify(key) + ":" + stable(value[key])).join(",") + "}";
  }
  return JSON.stringify(value);
}

function validBundle(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)) return false;
  if (value.site !== "xuyi-drinkware-site" || value.schemaVersion !== 1) return false;
  return ["openings", "factualSections", "volumeSeoBaselines", "productIdentity",
    "transparentVariantTitles", "noVolumeSeo", "pendingFactoryFactVerification"]
    .every(key => Object.hasOwn(value, key));
}

async function ensure(db) {
  await db.prepare(`CREATE TABLE IF NOT EXISTS site_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  )`).run();
}

export async function onRequestPost(context) {
  if (!(await authorizedExplicitPublishRequest(context.request, context.env))) return json({ error: "Unauthorized product editorial migration" }, 401);
  if (!context.env.XUYI_DB) return json({ error: "XUYI_DB unavailable" }, 503);
  let payload;
  try { payload = await context.request.json(); } catch { return json({ error: "Invalid JSON" }, 400); }
  const bundle = payload?.bundle;
  const sourceHash = String(payload?.sourceHash || "").trim();
  const sourceVersion = String(payload?.sourceVersion || "").trim();
  if (payload?.site !== "xuyi-drinkware-site" || payload?.schemaVersion !== 1 ||
      !sourceVersion || !/^[a-f0-9]{64}$/i.test(sourceHash) || !validBundle(bundle)) {
    return json({ error: "A complete product editorial source migration payload is required" }, 400);
  }
  const encoded = JSON.stringify(bundle);
  if (encoded.length > 950000) return json({ error: "Product editorial source bundle is too large" }, 413);
  const db = context.env.XUYI_DB;
  await ensure(db);
  const prior = await db.prepare("SELECT value FROM site_state WHERE key='product_editorial_modules'").first();
  if (prior?.value) {
    let existing;
    try { existing = JSON.parse(prior.value); } catch { return json({ error: "Existing D1 product editorial source is invalid; no overwrite attempted" }, 409); }
    if (stable(existing) !== stable(bundle)) return json({ error: "Existing D1 product editorial source differs; no overwrite attempted" }, 409);
    return json({ success: true, sourceMigration: true, changed: 0, alreadyCorrect: 1, sourceVersion });
  }
  await db.prepare(`INSERT OR IGNORE INTO site_state(key,value,updated_at)
    VALUES('product_editorial_modules',?,CURRENT_TIMESTAMP)`).bind(encoded).run();
  const after = await db.prepare("SELECT value FROM site_state WHERE key='product_editorial_modules'").first();
  if (!after?.value) return json({ error: "D1 product editorial source insert was not confirmed" }, 409);
  let stored;
  try { stored = JSON.parse(after.value); } catch { return json({ error: "D1 product editorial source is invalid after insert" }, 409); }
  if (stable(stored) !== stable(bundle)) return json({ error: "Concurrent D1 product editorial source conflict" }, 409);
  const revision = await bumpPublishRevision(db);
  return json({ success: true, sourceMigration: true, changed: 1, alreadyCorrect: 0, sourceVersion, ...revision });
}

