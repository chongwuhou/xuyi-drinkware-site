export function validateProductTranslation(payload) {
  if (!payload.localization || !String(payload.localization.name || "").trim()) {
    throw new Error("Approved XUYI translation requires localization.name");
  }
}
