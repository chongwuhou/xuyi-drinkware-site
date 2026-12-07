import assert from "node:assert/strict";
import {validatePages} from "../functions/api/admin/pages.js";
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

const rows = new Map([
  [customRoute, {route: customRoute, label: "Manual buyer resources", seo_title: "Manual title", meta_description: "Manual description", robots: "index,follow", sitemap_enabled: 1}]
]);
let legacyDefaultReads = 0;
const db = {
  prepare(sql) {
    if (sql.includes("legacy-page-catalog") || sql.includes("DEFAULT_PAGES")) legacyDefaultReads += 1;
    return {
      bind(...args) {
        return {
          async run() { return {meta: {changes: 0}}; },
          async all() { return {results: [...rows.values()]}; },
          async first() { return null; }
        };
      },
      async run() { return {meta: {changes: 0}}; },
      async all() { return {results: [...rows.values()]}; },
      async first() { return null; }
    };
  },
  async batch() { throw new Error("non-empty D1 must not bootstrap defaults"); }
};
const result = await bootstrapEmptyPageCatalog(db);
assert.equal(result.inserted, 0, "non-empty D1 is not bootstrapped");
assert.equal(rows.get(customRoute).label, "Manual buyer resources", "manual D1 row is preserved");
assert.equal(legacyDefaultReads, 0, "non-empty D1 does not consult the retired catalog");
console.log("XUYI_PAGES_EDITOR_CONTRACT_PASSED", customRoute);
