import {
  defaultLanguageConfig,
  defaultTranslationConfig,
  loadSiteSetting,
  normalizeLanguageConfig,
  normalizeTranslationConfig
} from "./site-settings.js";

export async function languageAndTranslationSettings(db) {
  const languageRaw = await loadSiteSetting(db, "language_config", defaultLanguageConfig());
  const languages = normalizeLanguageConfig(languageRaw.value);
  const translationRaw = await loadSiteSetting(db, "translation_config", defaultTranslationConfig());
  const translation = normalizeTranslationConfig(translationRaw.value, languages);
  return { languages, translation };
}
