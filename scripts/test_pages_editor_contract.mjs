import assert from "node:assert/strict";
import {onRequestPost,validatePages} from "../functions/api/admin/pages.js";
import {bootstrapEmptyPageCatalog} from "../functions/_shared/page-bootstrap.js";

const customRoute = "/buyer-resources/";
const custom = validatePages([
  {route: customRoute, label: "Buyer resources", seoTitle: "Buyer resources", metaDescription: "A custom D1-managed buyer resources page", robots: "index,follow"}
], new Set([customRoute]));
assert.equal(custom[0].route, customRoute, "a route created in D1 is accepted even when absent from the retired catalog");
assert.throws(
  () => validatePages([{route: "/not-configured/", label: "Unknown", seoTitle: "Unknown", metaDescription: "An unknown page"}], new Set([customRoute])),
  /Unknown configured page/,
  "a route absent from D1 is rejected"
);

const manualRoute = "/manual-maintained/";
const rows = new Map([
  [customRoute, {route: customRoute, label: "Manual buyer resources", seo_title: "Manual title", meta_description: "Manual description", robots: "index,follow", sitemap_enabled: 1}],
  [manualRoute, {route: manualRoute, label: "Keep this manual row", seo_title: "Keep manual title", meta_description: "Keep manual description", robots: "index,follow", sitemap_enabled: 1}]
]);
let legacyDefaultReads = 0;
let pageWrites = 0;
let revision = 17;
const db = {
  prepare(sql) {
    if (sql.includes("legacy-page-catalog") || sql.includes("DEFAULT_PAGES")) legacyDefaultReads += 1;
    const makeStatement = (args = []) => ({
      sql,
      args,
      bind(...bound) { return makeStatement(bound); },
      async run() {
        if (sql.includes("INSERT INTO site_pages")) {
          const [route, label, seoTitle, metaDescription, robots, sitemapEnabled] = args;
          rows.set(route, {route, label, seo_title: seoTitle, meta_description: metaDescription, robots, sitemap_enabled: sitemapEnabled});
          pageWrites += 1;
        } else if (sql.includes("publish_revision")) {
          revision += 1;
        }
        return {meta: {changes: 1}};
      },
      async all() { return {results: [...rows.values()]}; },
      async first() { return {value: revision}; }
    });
    return makeStatement();
  },
  async batch(statements) {
    for (const statement of statements) {
      if (statement.sql.includes("INSERT OR IGNORE INTO site_pages")) throw new Error("non-empty D1 must not bootstrap defaults");
      await statement.run();
    }
  }
};
const beforeManual = {...rows.get(manualRoute)};
const beforeRevision = revision;
const context = {
  request: new Request("https://xuyi.test/api/admin/pages", {
    method: "POST",
    headers: {authorization: "Bearer test-admin-token", "content-type": "application/json"},
    body: JSON.stringify({action: "save_pages", pages: [{
      route: customRoute, label: "Updated buyer resources", seoTitle: "Updated buyer title",
      metaDescription: "Updated buyer resource description", robots: "index,follow", sitemapEnabled: true
    }]})
  }),
  env: {ADMIN_TOKEN: "test-admin-token", XUYI_DB: db}
};
const saved = await onRequestPost(context);
assert.equal(saved.status, 200, "normal editor save succeeds through onRequestPost");
assert.equal(rows.get(customRoute).label, "Updated buyer resources", "D1 custom route is saved through the real POST path");
assert.deepEqual(rows.get(manualRoute), beforeManual, "an unsubmitted manual D1 row is preserved field-for-field");
assert.equal(revision, beforeRevision + 1, "a successful save queues exactly one publish revision");

const snapshot = JSON.stringify([...rows.entries()]);
const failed = await onRequestPost({
  request: new Request("https://xuyi.test/api/admin/pages", {
    method: "POST",
    headers: {authorization: "Bearer test-admin-token", "content-type": "application/json"},
    body: JSON.stringify({action: "save_pages", pages: [{route: "/not-configured/", label: "Unknown", seoTitle: "Unknown", metaDescription: "Unknown page"}]})
  }),
  env: {ADMIN_TOKEN: "test-admin-token", XUYI_DB: db}
});
assert.equal(failed.status, 400, "unknown D1 route is rejected by the real POST path");
assert.equal(JSON.stringify([...rows.entries()]), snapshot, "unknown route rejection performs no write");
assert.equal(revision, beforeRevision + 1, "unknown route rejection does not advance publish revision");
assert.equal(legacyDefaultReads, 0, "non-empty D1 does not consult the retired catalog");
assert.equal(pageWrites, 1, "only the submitted D1 route is written");
const result = await bootstrapEmptyPageCatalog(db);
assert.equal(result.inserted, 0, "non-empty D1 is not bootstrapped");
console.log("XUYI_PAGES_EDITOR_CONTRACT_PASSED", customRoute, manualRoute);
