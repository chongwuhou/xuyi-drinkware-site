import { authorizedBuildRequest, authorizedExplicitPublishRequest } from "./build-auth.js";
import { defaultLanguageConfig, loadSiteSetting, normalizeLanguageConfig } from "./site-settings.js";

export const respond = (body, status = 200) => Response.json(body, {
  status,
  headers: { "cache-control": "no-store", "x-robots-tag": "noindex,nofollow,noarchive" }
});

export const clean = (value, max) => String(value ?? "").trim().slice(0, max);

export async function requirePageTranslationAdmin(context, { allowExplicitMigration = false } = {}) {
  if (!context.env.ADMIN_TOKEN) return respond({ error: "Admin not configured" }, 503);
  const authorized = await authorizedBuildRequest(context.request, context.env)
    || (allowExplicitMigration && await authorizedExplicitPublishRequest(context.request, context.env));
  if (!authorized) return respond({ error: "Unauthorized" }, 401);
  if (!context.env.XUYI_DB) return respond({ error: "XUYI_DB missing" }, 503);
  return null;
}

export async function loadConfiguredLanguages(db) {
  const row = await loadSiteSetting(db, "language_config", defaultLanguageConfig());
  return normalizeLanguageConfig(row.value);
}

export async function configuredRoutes(db) {
  try {
    return ((await db.prepare("SELECT route FROM site_pages ORDER BY route").all()).results || [])
      .map(row => String(row.route || "")).filter(Boolean);
  } catch {
    return [];
  }
}

export function validateTranslatedContent(title, description, html) {
  if (!title || !description || html.length < 120 || !/<(?:section|article|div|h1)\b/i.test(html)) {
    return "Full translated title, description and main HTML required";
  }
  if (/<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:/i.test(html)) {
    return "Unsafe HTML in translated content";
  }
  return "";
}

export function validPageRoute(route) {
  return route === "/" || /^\/(?:[a-z0-9_-]+\/)+$/.test(route);
}


