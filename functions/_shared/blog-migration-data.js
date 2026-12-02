// One-time Blog source migration data.
//
// This module is intentionally imported only by blog-source-repairs.js.  It
// is not a renderer fallback: its job is to move reviewed editorial data into
// the D1 post record before the runtime stops reading the historical files.
import SOURCE_BLOG_GUIDES from "../../data/archive/blog-migration-20261202/blog-guides.json" with {type:"json"};
import EDITORIAL_EVIDENCE from "../../data/editorial-evidence.json" with {type:"json"};
import BUYER_MATRICES from "../../data/blog-buyer-decision-tables.json" with {type:"json"};
import BLOG_DEPTH from "../../data/blog-depth-evidence-en.json" with {type:"json"};
import DEEP_PART1 from "../../data/blog-deep-research-part1.json" with {type:"json"};
import DEEP_PART2 from "../../data/blog-deep-research-part2.json" with {type:"json"};
import DEEP_PART3 from "../../data/blog-deep-research-part3.json" with {type:"json"};
import INLINE_PART1 from "../../data/blog-inline-edits-reviewed-part1.json" with {type:"json"};
import INLINE_PART2 from "../../data/blog-inline-edits-reviewed-part2.json" with {type:"json"};
import BUYER_PATHWAYS from "../../data/blog-buyer-pathways.json" with {type:"json"};
import BLOG_FEATURE_PATHWAYS from "../../data/blog-feature-pathways.json" with {type:"json"};
import COVER_OVERRIDES from "../../data/blog-cover-overrides.json" with {type:"json"};
import PHOTO_CORRECTIONS from "../../data/blog-photo-corrections.json" with {type:"json"};
import SHAKER_IMAGES from "../../data/gpt-reviewed-shaker-hd-20261013.json" with {type:"json"};
import SEARCH_ROLES from "../../data/search-intent-three-landing-roles.json" with {type:"json"};
import BLOG_PROOF_SOURCE from "../../data/blog-product-proof-source.json" with {type:"json"};

const SOURCE_BY_SLUG = Object.fromEntries(SOURCE_BLOG_GUIDES.map(row => [row.slug, row]));
const REVIEWED_INLINE = {...INLINE_PART1, ...INLINE_PART2};
const DEEP_ENTRIES = {
  ...BLOG_DEPTH.articles,
  ...DEEP_PART1.articles,
  ...DEEP_PART2.articles,
  ...DEEP_PART3.articles
};
const ORIGINAL_COVERS = Object.freeze({
  "plastic-bottle-material-selection":"/media/ppt/slide-066.webp",
  "custom-logo-water-bottle-checklist":"/media/ppt/slide-061.webp",
  "tritan-vs-pp-petg-pc":"/media/ppt/slide-037.webp",
  "water-bottle-lid-leakproof-testing":"/media/ppt/slide-055.webp",
  "custom-water-bottle-moq-pricing":"/media/ppt/slide-061.webp",
  "water-bottle-quality-control-checklist":"/media/ppt/slide-030.webp",
  "custom-water-bottle-export-packaging":"/media/ppt/slide-059.webp",
  "how-to-start-private-label-water-bottle-brand":"/media/ppt/slide-049.webp"
});
const SHAKER_REPLACEMENT = SHAKER_IMAGES.approved?.find(row => row.old === "/media/ppt/slide-091.webp");
const LOCALIZED_BASELINE_HASHES = BLOG_PROOF_SOURCE.cmsLocaleSourceHashes || {};

function clone(value) {
  return value == null ? value : JSON.parse(JSON.stringify(value));
}

function hasValue(value) {
  return value !== undefined && value !== null && value !== "";
}

function putIfMissing(patch, post, key, value) {
  if (hasValue(post?.[key]) || !hasValue(value)) return;
  patch[key] = clone(value);
}

function isPristineSource(post, source) {
  if (!source || post?.intro !== source.intro) return false;
  if (!Array.isArray(post?.sections) || !Array.isArray(source.sections) || post.sections.length !== source.sections.length) return false;
  return post.sections.every((section, index) =>
    section?.heading === source.sections[index]?.heading && section?.paragraph === source.sections[index]?.paragraph
  );
}

function presentationPatch(post, patch) {
  const photo = PHOTO_CORRECTIONS[post?.slug];
  if (photo?.runtime && post.cover === photo.baseline) {
    patch.cover = photo.photo;
    patch.coverAlt = photo.alt || post.coverAlt;
  }
  const oldCover = ORIGINAL_COVERS[post?.slug];
  const approvedCover = COVER_OVERRIDES[post?.slug];
  if (oldCover && approvedCover && post.cover === oldCover) patch.cover = approvedCover;
  if (post?.slug === "shaker-bottle-wholesale" && SHAKER_REPLACEMENT && post.cover === SHAKER_REPLACEMENT.old) {
    patch.cover = SHAKER_REPLACEMENT.new;
  }
  const role = post?.slug === "sports-water-bottle-customization" ? SEARCH_ROLES.languages?.en?.blog : null;
  if (role?.baseline && post.title === role.baseline.title && post.description === role.baseline.description) {
    patch.title = role.preferred.title;
    patch.description = role.preferred.description;
  }
}

// Return only fields that are absent from the D1 content record.  The caller
// applies the returned object to a guarded read-modify-write, so an owner
// edit always wins over this historical source material.
export function reviewedEditorialPatch(post) {
  const patch = {};
  const source = SOURCE_BY_SLUG[post?.slug];
  const evidence = EDITORIAL_EVIDENCE[post?.slug];
  const matrix = BUYER_MATRICES.articles?.[post?.slug];
  const depth = DEEP_ENTRIES[post?.slug];
  const inline = REVIEWED_INLINE[post?.slug];
  const featurePathways = BLOG_FEATURE_PATHWAYS["blog/" + post?.slug];
  const sourceIsPristine = isPristineSource(post, source);

  if (sourceIsPristine) {
    putIfMissing(patch, post, "related", source?.related);
    if (!hasValue(post?.related_cards) && Array.isArray(source?.related)) {
      patch.related_cards = source.related.map(slug => {
        const item = SOURCE_BY_SLUG[slug];
        return item ? {slug, title:item.title, description:item.description, cover:item.cover} : null;
      }).filter(Boolean);
    }
  }
  if (sourceIsPristine) putIfMissing(patch, post, "editorialEvidence", evidence);
  if (sourceIsPristine) putIfMissing(patch, post, "buyerDecisionTable", matrix);
  if (sourceIsPristine && !hasValue(post?.depthEvidence) && depth) {
    patch.depthEvidence = {
      ...clone(depth),
      baselineIntro: depth.baselineIntro || source?.intro || post.intro
    };
  }
  if (sourceIsPristine && !hasValue(post?.reviewed_inline) && inline) {
    patch.reviewed_inline = {
      baselineIntro: source?.intro || post.intro,
      baselineSections: clone(source?.sections || post.sections || []),
      notes: clone(inline)
    };
  }
  putIfMissing(patch, post, "buyerPathway", BUYER_PATHWAYS[post?.slug]);
  putIfMissing(patch, post, "featurePathways", featurePathways);
  if (sourceIsPristine && !hasValue(post?.editorial_reviewed_at) && (depth || evidence)) {
    patch.editorial_reviewed_at = depth ? "2026-10-14" : "2026-10-10";
  }
  presentationPatch(post, patch);
  if (post?.editorial_source_version !== 2) patch.editorial_source_version = 2;
  return patch;
}

const escHtml = value => String(value ?? "").replace(/[&<>"']/g, char => ({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[char]));
const LOCALIZED_MODEL_LABEL = {es:"modelo",pt:"modelo",ru:"модель",tr:"model"};
const BLOG_SECTION = /(<section class="blog-section"[^>]*><h2>.*?<\/h2><p>)(.*?)(<\/p><\/section>)/gs;
const BLOG_RELATED = '<section class="section section--soft blog-related">';
const BLOG_ARTICLE_END = '</article></div></div></section>';

async function sha256Hex(value) {
  const bytes = new TextEncoder().encode(String(value ?? ""));
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map(byte => byte.toString(16).padStart(2, "0")).join("");
}

/**
 * Persist the reviewed 16-guide localized additions once, guarded by the
 * original translated HTML hash. This is migration code only: after this
 * update, the locale builder reads the translated D1 mainHtml as-is.
 */
export async function reviewedLocalizedTranslation(content, post, locale) {
  const reviewed = post?.reviewed_inline;
  const slug = String(post?.slug || "");
  const baseline = LOCALIZED_BASELINE_HASHES[slug]?.[locale];
  if (!reviewed || !baseline || !["es", "pt", "ru", "tr"].includes(locale)) return content;
  const current = String(content?.mainHtml || "");
  if (!current || await sha256Hex(current) !== baseline || current.includes('data-editorial-model="')) return content;
  const notes = Array.isArray(reviewed.notes) ? reviewed.notes : [];
  const sections = [...current.matchAll(BLOG_SECTION)];
  if (sections.length !== 6) throw Error("Reviewed localized Blog section guard mismatch: " + slug + " " + locale);
  let offset = 0;
  let output = current;
  for (const match of sections) {
    const index = sections.indexOf(match);
    const item = notes.find(note => Number(note?.section) === index);
    if (!item) continue;
    const pattern = String(item?.text?.[locale] || "");
    const sku = String(item?.sku || "");
    if (pattern.split("{model}").length !== 2 || !/^[0-9]+$/.test(sku)) throw Error("Invalid localized model annotation: " + slug);
    const [before, after] = pattern.split("{model}");
    const href = "/" + locale + "/products/" + sku + "/";
    const link = '<a class="blog-editorial__product-link" href="' + href + '">' + escHtml((LOCALIZED_MODEL_LABEL[locale] || "model") + " " + sku) + '</a>';
    const insertion = ' <span class="blog-editorial__product-note" data-editorial-model="' + sku + '">' + escHtml(before) + link + escHtml(after) + '</span>';
    const start = match.index + match[1].length + match[2].length + offset;
    output = output.slice(0, start) + insertion + output.slice(start);
    offset += insertion.length;
  }
  // The reviewed related module is already D1-owned HTML. Move it inside the
  // article once, preserving the same cards and preventing duplicate blocks.
  const relatedAt = output.lastIndexOf(BLOG_RELATED);
  if (relatedAt >= 0 && output.indexOf(BLOG_RELATED) === relatedAt && output.endsWith("</section>")) {
    const head = output.slice(0, relatedAt);
    const related = output.slice(relatedAt);
    if (head.endsWith(BLOG_ARTICLE_END) && related.endsWith("</section>")) {
      output = head.slice(0, -BLOG_ARTICLE_END.length) + related + BLOG_ARTICLE_END;
    }
  }
  return {...content, mainHtml: output};
}

/** Apply exact reviewed media replacements to translated D1 HTML once. */
export function reviewedLocalizedMedia(markup, locale) {
  let output = String(markup || "");
  if (!["es", "pt", "ru", "tr"].includes(locale)) return output;
  const replacements = new Map();
  for (const [slug, source] of Object.entries(SOURCE_BY_SLUG)) {
    const old = String(source?.cover || "").startsWith("/") ? source.cover : "/media/ppt/" + source.cover;
    const next = COVER_OVERRIDES[slug];
    if (old && next) replacements.set(old, next);
  }
  for (const value of Object.values(PHOTO_CORRECTIONS)) {
    if (value?.localizedBaseline && value.photo) replacements.set(value.localizedBaseline, value.photo);
    if (value?.baseline && value.photo) replacements.set(value.baseline, value.photo);
  }
  if (SHAKER_REPLACEMENT?.old && SHAKER_REPLACEMENT?.new) replacements.set(SHAKER_REPLACEMENT.old, SHAKER_REPLACEMENT.new);
  for (const [old, next] of replacements) {
    const escaped = old.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    output = output.replace(new RegExp('(src=")' + escaped + '(?=")', "g"), "$1" + next);
  }
  return output;
}
