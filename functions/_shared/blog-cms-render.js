import { isReviewedPrimaryReference } from './blog-primary-reference.js';
// Canonical Blog article renderer. Historical JSON is migration-only; runtime fields come from D1.
import { esc, renderEditableParagraph } from './blog-cms-escape.js';
import { reviewedBlogParagraphNote, reviewedBlogRelatedAtEnd, renderDepthEvidence, renderBuyerDecisionTable } from './blog-cms-editorial.js';
import { actualPublishedDate, contentModifiedDate, vettedBlogPerson } from './blog-cms-records.js';

function dedupeSectionParagraphs(sections){
 const seen=new Set();
 return (Array.isArray(sections)?sections:[]).map(section=>{
  const parts=String(section?.paragraph??'').trim().split(/\n\s*\n/).map(x=>x.trim()).filter(Boolean);
  const kept=[];
  for(const part of parts){
   const key=part.replace(/\s+/g,' ').trim().toLocaleLowerCase();
   if(key.length>=80&&seen.has(key))continue;
   if(key)seen.add(key);
   kept.push(part);
  }
  return {...section,paragraph:kept.join('\n\n')};
 });
}
function evidenceHeading(evidence){
 const title=String(evidence?.title||"").trim();
 const insight=String(evidence?.insight||"").trim();
 const firstSentence=insight.split(/[.!?。！？]/,1)[0].trim();
 const normalize=value=>String(value||"").replace(/[\s.!?。！？:：]+/g," ").trim().toLocaleLowerCase();
 if(normalize(title)===normalize(insight)||normalize(title)===normalize(firstSentence))return "SOURCE-CHECKED BUYER NOTES";
 return title||"SOURCE-CHECKED BUYER NOTES";
}
function evidenceEyebrow(heading){
 const label="SOURCE-CHECKED BUYER NOTES";
 const normalize=value=>String(value||"").replace(/[\s.!?。！？:：]+/g," ").trim().toLocaleLowerCase();
 return normalize(label)===normalize(heading)?"":'<span class="eyebrow">'+label+'</span>';
}
function verifiedEvidence(post){
  const evidence=post?.editorialEvidence&&typeof post.editorialEvidence==="object"?post.editorialEvidence:null;
 if(!evidence)return "";
 const sourceLinks=(Array.isArray(evidence.sources)?evidence.sources:[]).filter(s=>
  isReviewedPrimaryReference(s.url))
  .map(s=>'<li><a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.label)+' ↗</a></li>').join("");
 if(sourceLinks.length===0)return "";
 const heading=evidenceHeading(evidence);
 return '<section class="blog-evidence" id="primary-sources" aria-labelledby="primary-sources-heading">'+evidenceEyebrow(heading)+'<h2 id="primary-sources-heading">'+esc(heading)+'</h2><p>'+esc(evidence.insight)+'</p><p><strong>Practical next step:</strong> '+esc(evidence.next_step)+'</p><h3>Primary references</h3><ul>'+sourceLinks+'</ul><p class="blog-evidence__caveat">External regulations and standards are independent references, not product certification or proof of testing by XUYI. Confirm applicability and the latest rules for the exact product, destination and transaction date.</p></section>';
}
function reviewedProductNotes(post,sectionIndex){
 if(post?.product_notes===false||!Array.isArray(post?.product_notes))return "";
 const notes=post.product_notes.filter(x=>Number(x?.section)===sectionIndex).slice(0,5);
 const used=new Set();
 let out="";
 for(const note of notes){
  const sku=String(note?.sku||"");
  if(!/^[A-Za-z0-9][A-Za-z0-9-]{1,23}$/.test(sku)||used.has(sku))continue;
  const pattern=String(note?.text?.en||"").slice(0,1000);
  const label=String(note?.label?.en||"").slice(0,180);
  if(pattern.split("{product}").length!==2||label.length<3)continue;
  used.add(sku);
  const href="/products/"+sku+"/";
  const link='<a class="blog-editorial__product-link" href="'+href+'">'+esc(label)+'</a>';
  const parts=pattern.split("{product}");
  out+=' <span class="blog-editorial__product-note" data-editorial-model="'+sku+'">'+esc(parts[0])+link+esc(parts[1])+'</span>';
 }
 return out;
}
export function blogHtml(post){
 const renderedSections=dedupeSectionParagraphs(post.sections);
 let body='<section class="page-intro"><div class="shell"><div class="breadcrumb"><a href="/">Home</a> / <a href="/blog/">Blog</a> / Buying Guide</div><span class="eyebrow">XUYI · PLASTIC DRINKWARE</span><h1>'+esc(post.title)+'</h1><p>'+esc(post.description)+'</p></div></section>';
 body+='<section class="section blog-editorial"><div class="shell"><div class="blog-detail__cover"><img src="'+esc(post.cover)+'" alt="'+esc(post.coverAlt||post.title)+'" width="1200" height="800" loading="eager"></div><div class="blog-editorial__layout"><aside class="blog-editorial__aside"><div class="blog-toc"><span class="eyebrow">IN THIS GUIDE</span><nav aria-label="Article sections">';
 for(let i=0;i<post.sections.length;i++)body+='<a href="#article-section-'+i+'">'+esc(post.sections[i].heading)+'</a>';
 const published=actualPublishedDate(post),modified=contentModifiedDate(post);
 const timeline=(published?'<time datetime="'+esc(published)+'">Published '+esc(published)+'</time>':'')+(modified&&modified>published?' · <time datetime="'+esc(modified)+'">Reviewed '+esc(modified)+'</time>':'');
 const person=vettedBlogPerson(post);
 const byline='<p class="blog-author-byline"><a rel="author" href="'+esc(person?.url||'/about/')+'">'+(person?'By '+esc(person.name)+' · '+esc(person.jobTitle):'By XUYI Bottles · Product Sourcing Editorial Team')+'</a></p>';
 body+='</nav><a class="blog-toc__quote" href="/contact/#inquiry">Discuss your project →</a></div></aside><article class="article blog-editorial__body"><div class="blog-meta"><span>BUYER RESOURCES</span><span>'+timeline+'</span></div>'+byline+'<p class="blog-lede">'+esc(post.intro)+'</p>';
 if(post.checklist?.length){body+='<div class="blog-takeaway"><strong>Before requesting a quote</strong><ul>';for(const tip of post.checklist.slice(0,3))body+='<li>'+esc(tip)+'</li>';body+='</ul></div>'}
 renderedSections.forEach((section,i)=>{const sourceSection=post.sections[i];body+='<section class="blog-section" id="article-section-'+i+'"><h2>'+esc(section.heading)+'</h2><p>'+renderEditableParagraph(section.paragraph)+reviewedBlogParagraphNote(post,sourceSection,i)+reviewedProductNotes(post,i)+'</p></section>'});
 body+=verifiedEvidence(post);
 body+=renderBuyerDecisionTable(post);
 body+=renderDepthEvidence(post);
 if(post.checklist?.length){body+='<section class="blog-checklist"><h2>Buyer checklist</h2><ul>';for(const tip of post.checklist)body+='<li>'+esc(tip)+'</li>';body+='</ul></section>'}
 const visibleFaqs=Array.isArray(post.faqs)?post.faqs.filter(q=>String(q?.question||'').trim()&&String(q?.answer||'').trim()):[];
 if(visibleFaqs.length){body+='<section class="blog-faq"><h2>Frequently asked questions</h2>';for(const q of visibleFaqs)body+='<details><summary>'+esc(q.question)+'</summary><p>'+esc(q.answer)+'</p></details>';body+='</section>'}
 body+='<div class="blog-editorial__cta"><h2>Need a quote for a specific model?</h2><p>Send the model, expected order quantity, logo requirements and destination market. XUYI can review confirmed material and customization options.</p><a class="button" href="/contact/#inquiry">Request a Plastic Bottle Quote →</a></div>';
 const destination=post.buyerPathway;
 if(destination){
  const allowed={"collections/sports-water-bottles":"Compare plastic sports water bottles","collections/kids-water-bottles":"Browse children's bottle models","capabilities/custom-water-bottle":"Review custom plastic bottle options","request-sample":"Plan a product sample request","features/straw-lid":"Explore straw-lid bottle designs","capabilities/oem-odm":"Compare OEM and ODM services"};
  if(!Object.hasOwn(allowed,destination))throw Error("Unknown editorial link target");
  body+='<section class="seo-next-buyer"><h2>Continue your sourcing research</h2><p>View this related product or buying guide: <a href="/'+esc(destination)+'/">'+esc(allowed[destination])+' →</a></p></section>';
 }
 if(post.relatedReading===false)body+='<!-- XUYI_OWNER_RELATED_READING_DISABLED -->';
 body+=reviewedBlogRelatedAtEnd(post);
 body+='</article></div></div></section>';
 const features=Array.isArray(post.featurePathways)?post.featurePathways:[];
 if(features.length){
  const labels={"applications/everyday-hydration":"Everyday hydration applications","applications/kids-school":"Kids and school bottle applications","applications/outdoor-travel":"Outdoor and travel applications","applications/promotional-gifts":"Promotional gift bottle applications","features/large-capacity":"Large-capacity bottle designs","features/carry-handle":"Carry-handle bottle options","features/gradient-colors":"Gradient-color bottle options","features/straw-lid":"Straw-lid bottle options","blog/bulk-water-bottles-for-school-student-programs":"School and student-program bottle buying guide","blog/corporate-wellness-water-bottle-bulk-sourcing":"Corporate wellness bottle sourcing guide","blog/parks-recreation-water-bottle-bulk-procurement":"Parks and recreation bottle procurement guide"};
  let links="";
  for(const target of features){if(!Object.hasOwn(labels,target))throw Error("Unexpected curated feature pathway");links+='<a href="/'+esc(target)+'/">'+esc(labels[target])+' →</a>';}
  body+='<section class="section buyer-pathways" aria-label="Explore related buyer resources"><div class="shell"><h2>Explore related buyer resources</h2><p>Compare relevant use cases, procurement guidance and bottle features before selecting a model.</p><div class="buyer-pathways__links">'+links+'</div></div></section>';
 }
 return body;
}

