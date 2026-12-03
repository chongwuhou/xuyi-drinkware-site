// Canonical Blog CMS stage. Historical JSON is migration-only; runtime fields come from D1.
export const esc = value => String(value??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
/** CMS body paragraphs are plain text with optional trusted local links.
 * Editors persist [Model 2095](/products/2095/) in D1. Escape all text
 * first, then turn only reviewed local product-link syntax into <a> tags.
 */
export function renderEditableParagraph(value){
  return esc(value).replace(/\[([^\]\n]{2,100})\]\(\/products\/([a-zA-Z0-9_-]{2,80})\/\)/g,
    (_,label,slug)=>'<a class="blog-editorial__product-link" href="/products/'+slug+'/">'+label+'</a>');
}

