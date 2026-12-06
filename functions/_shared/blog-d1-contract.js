// One structural contract for both the D1 build snapshot and dynamic Blog.
import contract from "../../contracts/blog-d1-record.json" with { type: "json" };

export const BLOG_D1_TABLE = contract.table;
export const BLOG_D1_STATUS = contract.publishedStatus;
export const BLOG_D1_ROW_FIELDS = Object.freeze([...contract.rowFields]);
export const BLOG_D1_CONTENT_FIELDS = Object.freeze([...contract.contentFields]);
export const BLOG_D1_ORDER_SQL = contract.order.join(",");
const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

export function parsePublishedBlogRow(row) {
  if (!row || row.status !== BLOG_D1_STATUS || !SLUG.test(String(row.slug || ""))) return null;
  if (typeof row.content_json !== "string" || row.content_json.length > 100000) return null;
  let content;
  try { content = JSON.parse(row.content_json); } catch { return null; }
  if (!content || typeof content !== "object" || Array.isArray(content)) return null;
  return { ...content, slug: row.slug, status: BLOG_D1_STATUS,
    updated_at: row.updated_at || "", published_at: row.published_at || "" };
}


