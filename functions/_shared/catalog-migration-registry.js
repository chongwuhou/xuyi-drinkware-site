// Explicit migration/audit boundary for the retired checked-in catalog.
//
// This module is not a runtime catalog owner.  It is intentionally the only
// place where an admin compatibility path may ask for the old model/route
// manifest.  New runtime code must use catalog-registry.js (D1 projection).
import { MANAGED_MODELS, MANAGED_ROUTES } from "./legacy-catalog-compat.js";

export function legacyCatalogModels() {
  return new Set(MANAGED_MODELS);
}

export function legacyCatalogRoutes() {
  return new Set(MANAGED_ROUTES);
}


