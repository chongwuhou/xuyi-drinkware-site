// Shared Blog media contract for R2 upload and public delivery.
export const BLOG_FILENAME_RE = /^[a-z0-9_-]{20,100}\.(?:jpg|png|webp)$/;
export const BLOG_MEDIA_CONTENT_TYPE = "image/webp";
export const BLOG_MEDIA_MIN_BYTES = 30_000;
export const BLOG_MEDIA_MAX_BYTES = 350 * 1024;
export function blogMediaContentType(filename) {
  return filename.endsWith(".png") ? "image/png" : filename.endsWith(".jpg") ? "image/jpeg" : "image/webp";
}
