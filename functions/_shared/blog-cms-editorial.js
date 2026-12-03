// Canonical Blog CMS stage. Historical JSON is migration-only; runtime fields come from D1.
import { esc } from './blog-cms-escape.js';

export function reviewedBlogParagraphNote(post,section,index){
 const stored=post?.reviewed_inline;
 const source=stored?{intro:stored.baselineIntro,sections:stored.baselineSections}:null;
 const reviewed=stored?.notes;
 if(!source||!reviewed||post?.intro!==source.intro
    ||!Array.isArray(post?.sections)||post.sections.length!==source.sections.length
    ||section?.heading!==source.sections[index]?.heading
    ||section?.paragraph!==source.sections[index]?.paragraph)return "";
 const item=reviewed.find(n=>n.section===index);
 if(!item)return "";
 const writing=item.text?.en;
 if(typeof writing!=="string"||writing.split("{model}").length!==2||!/^[0-9]+$/.test(item.sku))
    throw Error("Invalid reviewed model annotation "+post.slug);
 const [before,after]=writing.split("{model}");
 const link='<a class="blog-editorial__product-link" href="/products/'+esc(item.sku)+'/">model '+esc(item.sku)+'</a>';
 return ' <span class="blog-editorial__product-note" data-editorial-model="'+esc(item.sku)+'">'+esc(before)+link+esc(after)+'</span>';
}
export function reviewedBlogRelatedAtEnd(post){
 // Related cards are persisted on the D1 row by the migration. An explicit
 // owner false suppresses the module; missing cards means no module, never a
 // repository fallback.
 const stored=post?.related_cards;
 if(post?.relatedReading===false)return "";
 const selected=Array.isArray(stored)?stored:[];
 const used=new Set(),items=[];
 for(const info of selected){
  const slug=String(info?.slug||"");
  if(!slug||slug===post.slug||used.has(slug)||!info?.title||!info?.description)continue;
  items.push(info);used.add(slug);
  if(items.length===3)break;
 }
 if(!items.length)return "";
 let out='<section class="section section--soft blog-related"><div class="shell"><div class="section__head"><div><span class="eyebrow">CONTINUE READING</span><h2 class="section__title">Related Buying Guides</h2></div></div><div class="blog-related__grid">';
 for(const info of items)
  out+='<article class="blog-related__item"><a href="/blog/'+esc(info.slug)+'/"><strong>'+esc(info.title)+'</strong></a><p>'+esc(info.description)+'</p></article>';
 return out+'</div></div></section>';
}
export function renderDepthEvidence(post){
 const row=post?.depthEvidence&&typeof post.depthEvidence==="object"?post.depthEvidence:null;
 // Any D1 editor update to the article intro overrides this stock source
 // expansion. An explicit false also wins and survives normalized CMS saves.
 const original=row?.baselineIntro??post?.intro;
 if(!row||!original||post?.depthEvidence===false||String(post?.intro||"").trim()!==original)return "";
 let out='<section class="blog-deep-dive" id="source-reviewed-deep-dive"><h2>'+esc(row.title||'Material sourcing: detailed buyer decisions')+'</h2>';
 for(const section of row.sections)
  out+='<section class="blog-deep-dive__section"><h3>'+esc(section.heading)+'</h3><p>'+esc(section.paragraph)+'</p></section>';
 if(Array.isArray(row.sources)&&row.sources.length){
  out+='<nav class="blog-deep-dive__sources" aria-label="Official research references"><h3>Research references from official authorities</h3><ul>';
  for(const source of row.sources){
   if(!/^https:\/\/(?:www\.fda\.gov|www\.cpsc\.gov|www\.iso\.org|www\.ftc\.gov|www\.ista\.org|www\.eastman\.com|support\.gs1\.org|food\.ec\.europa\.eu|eur-lex\.europa\.eu|echa\.europa\.eu|iccwbo\.org|www\.uspto\.gov|www\.uspto\.gov|www\.pantone\.com|health\.clevelandclinic\.org)\//.test(source.url))continue;
   out+='<li><a href="'+esc(source.url)+'" rel="noopener noreferrer" target="_blank">'+esc(source.label)+' ↗</a></li>';
  }
  out+='</ul><p>These independent educational sources are not certificates of any XUYI product, material or factory.</p></nav>';
 }
 return out+'</section>';
}
export function renderBuyerDecisionTable(post){
 const entry=post?.buyerDecisionTable===false?null:
             (post?.buyerDecisionTable && typeof post.buyerDecisionTable==="object"?
               post.buyerDecisionTable:null);
 if(!entry)return "";
 const head=entry.head,rows=entry.rows;
 if(!Array.isArray(head)||head.length!==3||!Array.isArray(rows)||rows.length<4)return "";
 if(rows.some(row=>!Array.isArray(row)||row.length!==3))return "";
 const safeLinks=(Array.isArray(entry.links)?entry.links:[]).filter(([label,url])=>
   typeof label==="string"&&typeof url==="string"&&/^\/(?!\/)[A-Za-z0-9/_#-]+$/.test(url));
 let body='<section class="blog-buyer-matrix" id="buyer-decision-table"><h2>'+esc(entry.title)+'</h2><p>'+esc(entry.intro)+'</p><div class="blog-buyer-matrix__scroll"><table><thead><tr>';
 body+=head.map(value=>'<th scope="col">'+esc(value)+'</th>').join('');
 body+='</tr></thead><tbody>';
 for(const cells of rows)
  body+='<tr><th scope="row">'+esc(cells[0])+'</th>'+cells.slice(1).map(value=>'<td>'+esc(value)+'</td>').join('')+'</tr>';
 body+='</tbody></table></div><p class="blog-buyer-matrix__note">Buyer decision criteria, not XUYI certification, published MOQ or guaranteed delivery times. Verify the exact model and market requirements.</p>';
 body+='<nav class="blog-buyer-matrix__links" aria-label="Relevant product and collection references">';
 body+=safeLinks.map(([label,url])=>'<a href="'+esc(url)+'">'+esc(label)+' →</a>').join('');
 return body+'</nav></section>';
}


