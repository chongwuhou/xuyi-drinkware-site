// Shared semantic checks for a reviewed Blog translation before D1 write.
// This is deliberately small and side-effect free so the API and the normal
// batch publisher reject the same recurring failures at the write boundary.

const normalize = value => String(value || "")
  .replace(/<[^>]+>/g, " ")
  .replace(/&amp;/g, "&")
  .replace(/&lt;/g, "<")
  .replace(/&gt;/g, ">")
  .replace(/&#39;|&apos;/g, "'")
  .replace(/&quot;/g, '"')
  .replace(/\s+/g, " ")
  .trim()
  .toLocaleLowerCase();

const blocks = (html, className) => {
  const result = [];
  const re = new RegExp(`<section\\b[^>]*class=["'][^"']*\\b${className}\\b[^"']*["'][^>]*>[\\s\\S]*?<\\/section>`, "gi");
  let match;
  while ((match = re.exec(String(html || ""))) !== null) result.push(match[0]);
  return result;
};

const hrefsIn = html => [...String(html || "").matchAll(/<a\b[^>]*\bhref=["']([^"']+)["'][^>]*>/gi)].map(match => match[1]);

function relatedHrefs(html) {
  const section = blocks(html, "blog-related")[0] || "";
  return [...section.matchAll(/<article\b[^>]*class=["'][^"']*\bblog-related__item\b[^"']*["'][^>]*>[\s\S]*?<\/article>/gi)]
    .map(match => hrefsIn(match[0]).filter(href => href.includes("/blog/"))[0])
    .filter(Boolean);
}

function productHrefs(html) {
  return [...String(html || "").matchAll(/<a\b[^>]*class=["'][^"']*\bblog-editorial__product-link\b[^"']*["'][^>]*\bhref=["']([^"']+)["'][^>]*>/gi)].map(match => match[1]);
}

function faqPairs(html) {
  const section = blocks(html, "blog-faq")[0] || "";
  return [...section.matchAll(/<details\b[^>]*>[\s\S]*?<summary>([\s\S]*?)<\/summary>[\s\S]*?<p\b[^>]*>([\s\S]*?)<\/p>[\s\S]*?<\/details>/gi)]
    .map(match => [normalize(match[1]), normalize(match[2])]);
}

function checklistItems(html) {
  const section = blocks(html, "blog-checklist")[0] || "";
  return [...section.matchAll(/<li\b[^>]*>([\s\S]*?)<\/li>/gi)].map(match => normalize(match[1]));
}

function assertExact(source, target, label) {
  const sourceValue = normalize(source);
  const targetValue = normalize(target);
  if (sourceValue && sourceValue === targetValue) throw Error(`${label} is an English copy`);
}

export function validateReviewedTranslationContent({post, html, locale, localePath}) {
  const sourceSections = Array.isArray(post?.sections) ? post.sections : [];
  const renderedSections = blocks(html, "blog-section");
  if (renderedSections.length !== 7) throw Error(`${post?.slug || "Blog"} ${locale} must render 7 sections`);
  const seenParagraphs = new Set();
  for (const [index, section] of renderedSections.entries()) {
    const heading = section.match(/<h2\b[^>]*>([\s\S]*?)<\/h2>/i);
    const paragraph = section.match(/<p\b[^>]*>([\s\S]*?)<\/p>/i);
    if (!normalize(heading?.[1]) || !normalize(paragraph?.[1])) throw Error(`${post.slug} ${locale} section ${index + 1} is empty`);
    const key = normalize(paragraph[1]);
    if (key.length >= 80 && seenParagraphs.has(key)) throw Error(`${post.slug} ${locale} repeats a long paragraph`);
    if (key) seenParagraphs.add(key);
  }

  const expectedSkus = (post.product_notes || []).map(note => String(note?.sku || "").trim()).filter(Boolean);
  const expectedProducts = expectedSkus.map(sku => `/${localePath}/products/${sku.toLowerCase()}/`);
  const actualProducts = productHrefs(html);
  if (expectedProducts.length !== 3 || actualProducts.length !== 3 || new Set(actualProducts).size !== 3 ||
      expectedProducts.some(href => !actualProducts.includes(href))) {
    throw Error(`${post.slug} ${locale} product links do not match the reviewed SKUs`);
  }

  const expectedRelated = (post.related || []).map(slug => `/${localePath}/blog/${String(slug).replace(/^\/+|\/+$/g, "")}/`);
  const actualRelated = relatedHrefs(html);
  if (actualRelated.length !== 3 || new Set(actualRelated).size !== 3 || actualRelated.some((href, index) => href !== expectedRelated[index])) {
    throw Error(`${post.slug} ${locale} related links do not match the reviewed order`);
  }

  if (locale !== "en") {
    const sourceFaqs = post.faqs || [];
    const targetFaqs = faqPairs(html);
    if (sourceFaqs.length !== targetFaqs.length) throw Error(`${post.slug} ${locale} FAQ count is incomplete`);
    sourceFaqs.forEach((item, index) => {
      assertExact(item.question, targetFaqs[index]?.[0], `${post.slug} ${locale} FAQ question ${index + 1}`);
      assertExact(item.answer, targetFaqs[index]?.[1], `${post.slug} ${locale} FAQ answer ${index + 1}`);
    });
    const sourceChecklist = post.checklist || [];
    const targetChecklist = checklistItems(html);
    if (sourceChecklist.length !== targetChecklist.length) throw Error(`${post.slug} ${locale} checklist count is incomplete`);
    sourceChecklist.forEach((item, index) => assertExact(item, targetChecklist[index], `${post.slug} ${locale} checklist item ${index + 1}`));
    for (const fallback of [
      "Practical next step:",
      "Need a quote for a specific model?",
      "Send the model, expected order quantity, customization and destination market so the sourcing team can review the confirmed scope.",
      "Request a Plastic Bottle Quote →",
    ]) if (String(html || "").includes(fallback)) throw Error(`${post.slug} ${locale} contains English default UI text`);
  }

  const evidence = post.editorialEvidence || post.evidence || {};
  const expectedSources = (evidence.sources || []).map(item => String(item?.url || "").trim()).filter(Boolean);
  if (expectedSources.length === 3) {
    const sourceSection = String(html || "").match(/<section\b[^>]*id=["']primary-sources["'][^>]*>[\s\S]*?<\/section>/i)?.[0] || "";
    const actualSources = hrefsIn(sourceSection).filter(href => /^https:\/\//i.test(href));
    if (actualSources.length !== 3 || actualSources.some((href, index) => href !== expectedSources[index])) {
      throw Error(`${post.slug} ${locale} primary sources do not match the reviewed source set`);
    }
  }
  return true;
}

