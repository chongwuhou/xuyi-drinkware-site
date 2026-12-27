import { blogCard, sortLocalizedBlogIndexByD1Order } from "./blog-cms-index.js";
import { listBlogPosts } from "./blog-cms-records.js";

const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;", "'":"&#39;"}[char]));
const blockedHtml = /<\s*(?:script|iframe|object|embed|form|style|link|base|meta|svg|math|template)\b|\bon[a-z-]+\s*=|\bsrcdoc\s*=|(?:javascript|vbscript|data)\s*:/i;

export async function prepareBlogTranslationApproval(db, job, payload) {
  const resourceId = String(job?.resource_id || "");
  const match = /^page:\/blog\/([a-z0-9][a-z0-9-]{1,119})\/$/.exec(resourceId);
  if (!match) throw new Error("Invalid Blog translation resource");
  const title = String(payload.title || "").trim();
  const description = String(payload.description || "").trim();
  const mainHtml = String(payload.mainHtml || "");
  if (title.length < 12 || description.length < 25 || mainHtml.length < 1000 || mainHtml.length > 250000 || blockedHtml.test(mainHtml)) throw new Error("Approved Blog translation is incomplete or contains unsafe HTML");
  const sourceRow = await db.prepare("SELECT content_json FROM xuyi_blog_posts WHERE slug=? AND status='published'").bind(match[1]).first();
  let sourcePost; try { sourcePost = JSON.parse(sourceRow?.content_json || ""); } catch { throw new Error("Published D1 Blog source JSON is invalid"); }
  const indexRow = await db.prepare("SELECT translated_json FROM xuyi_translation_overrides WHERE resource_id='page:/blog/' AND locale=?").bind(job.target_locale).first();
  if (!indexRow?.translated_json) throw new Error("Target language Blog index is not initialized");
  let index; try { index = JSON.parse(indexRow.translated_json); } catch { throw new Error("Target language Blog index JSON is invalid"); }
  const slug = match[1];
  const translatedCard = String(payload.indexCardHtml || "").trim();
  const fallbackCard = blogCard({ ...sourcePost, slug, title, description });
  const card = translatedCard || fallbackCard;
  const count = (value, needle) => String(value).split(needle).length - 1;
  if (!card.startsWith('<article class="news-card">') || !card.endsWith("</article>") || blockedHtml.test(card) || count(card, 'href="/blog/' + slug + '/"') !== 3) throw new Error("Approved Blog translation card is invalid");
  const cardRe = /<article class="news-card">[\s\S]*?<\/article>/g;
  const current = String(index.mainHtml || "");
  const cards = [...current.matchAll(cardRe)];
  const matched = cards.filter(item => [...item[0].matchAll(/href="([^"]+)"/g)].some(link => {
    const parts = String(link[1] || "").split("?")[0].split("/").filter(Boolean);
    return ((parts.length === 2 && parts[0] === "blog") || (parts.length === 3 && parts[1] === "blog")) && parts[parts.length - 1] === slug;
  }));
  if (matched.length > 1) throw new Error("Target language Blog index contains duplicate cards");
  let nextIndex = current;
  if (matched.length === 1) {
    const oldCard = matched[0][0];
    const updatedCard = translatedCard ? card : oldCard.replace(/(<h3><a[^>]*>)[\s\S]*?(<\/a><\/h3>)/i, "$1" + escapeHtml(title) + "$2").replace(/(<p>)[\s\S]*?(<\/p>)/i, "$1" + escapeHtml(description) + "$2");
    nextIndex = current.replace(oldCard, updatedCard);
  } else {
    const tail = "</div></div></section>";
    if (!current.endsWith(tail)) throw new Error("Target language Blog index has an unexpected structure");
    nextIndex = current.slice(0, -tail.length) + card + tail;
  }
  const d1Order = (await listBlogPosts(db, "published")).map(post => post.slug);
  if (!d1Order.includes(slug)) throw new Error("Published D1 Blog order does not contain this article");
  let ordered; try { ordered = sortLocalizedBlogIndexByD1Order(nextIndex, d1Order); } catch (error) { throw new Error("Target language Blog index failed D1 order validation: " + String(error.message || error)); }
  return { blogIndexJson: JSON.stringify({ ...index, mainHtml: ordered }), blogIndexOriginalJson: indexRow.translated_json };
}
