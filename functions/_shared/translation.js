// Compatibility facade for older admin/test imports.
// New runtime code imports the domain owner directly:
// schema, settings/source, jobs, approval and runner.
export { TRANSLATION_SCHEMA, ensureTranslationSchema } from "./translation-schema.js";
export { languageAndTranslationSettings } from "./translation-settings.js";
export { readModelLocalePayload } from "./translation-source.js";
export { queueModelTranslationJobs, queueBlogTranslationJobs } from "./translation-jobs.js";
export { applyTranslationOverride } from "./translation-approval.js";
export { autoTranslateQueuedModelJobs, autoTranslateQueuedBlogJobs } from "./translation-runner.js";
export { json } from "./translation-utils.js";
export { machineTranslatePayload } from "./translation-provider.js";
