// Canonical Blog CMS stage. Historical JSON is migration-only; runtime fields come from D1.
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
function verifiedEvidence(post){
  const evidence=post?.editorialEvidence&&typeof post.editorialEvidence==="object"?post.editorialEvidence:null;
 if(!evidence)return "";
 const sourceLinks=(Array.isArray(evidence.sources)?evidence.sources:[]).filter(s=>
  /^https:\/\/(?:www\.fda\.gov|support\.gs1\.org|food\.ec\.europa\.eu|eur-lex\.europa\.eu|www\.iso\.org|www\.eastman\.com|www\.uspto\.gov|www\.pantone\.com|health\.clevelandclinic\.org)\//.test(s.url))
  .map(s=>'<li><a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.label)+' ↗</a></li>').join("");
 if(sourceLinks.length===0)return "";
 return '<section class="blog-evidence" id="primary-sources" aria-labelledby="primary-sources-heading"><span class="eyebrow">SOURCE-CHECKED BUYER NOTES</span><h2 id="primary-sources-heading">'+esc(evidence.title)+'</h2><p>'+esc(evidence.insight)+'</p><p><strong>Practical next step:</strong> '+esc(evidence.next_step)+'</p><h3>Primary references</h3><ul>'+sourceLinks+'</ul><p class="blog-evidence__caveat">External regulations and standards are independent references, not product certification or proof of testing by XUYI. Confirm applicability and the latest rules for the exact product, destination and transaction date.</p></section>';
}
function reviewedProductNotes(post,sectionIndex){
 if(post?.product_notes===false||!Array.isArray(post?.product_notes))return "";
 const notes=post.product_notes.filter(x=>Number(x?.section)===sectionIndex).slice(0,5);
 const used=new Set();
 let out="";
 for(const note of notes){
  const sku=String(note?.sku||"");
  if(!/^[A-Za-z0-9][A-Za-z0-9-]{1,23}$/.test(sku)||used.has(sku))continue;
  const pattern=str(note?.text?.en,1000);
  const label=str(note?.label?.en,180);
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
 const timeline=(published?'<time datetime="'+esc(published)+'">Published '+esc(published)+'</time>':'')+
   (modified&&modified>published?' · <time datetime="'+esc(modified)+'">Reviewed '+esc(modified)+'</time>':'');
 const person=vettedBlogPerson(post);
 const byline='<p class="blog-author-byline"><a rel="author" href="'+esc(person?.url||'/about/')+'">'+
   (person?'By '+esc(person.name)+' · '+esc(person.jobTitle):
     'By XUYI Bottles · Product Sourcing Editorial Team')+'</a></p>';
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
  // Curated buyer pathways are stored on the D1 post by the migration or by
  // the admin editor. Never derive them from a checked-in article map.
  const destination=post.buyerPathway;
 if(destination){
  const allowed={
   "collections/sports-water-bottles":"Compare plastic sports water bottles",
   "collections/kids-water-bottles":"Browse children's bottle models",
   "capabilities/custom-water-bottle":"Review custom plastic bottle options",
   "request-sample":"Plan a product sample request",
   "features/straw-lid":"Explore straw-lid bottle designs",
   "capabilities/oem-odm":"Compare OEM and ODM services"
  };
  if(!Object.hasOwn(allowed,destination))throw Error("Unknown editorial link target");
  body+='<section class="seo-next-buyer"><h2>Continue your sourcing research</h2><p>View this related product or buying guide: <a href="/'+esc(destination)+'/">'+esc(allowed[destination])+' →</a></p></section>';
 }
 // Place the D1 editor-selected related reading INSIDE the article end.
 if(post.relatedReading===false)body+='<!-- XUYI_OWNER_RELATED_READING_DISABLED -->';
 body+=reviewedBlogRelatedAtEnd(post);
 body+='</article></div></div></section>';
 // D1 replaces the built English article's <main>, so this must share the
 // same source mapping as the static five-language builder. Append *outside*
 // the article, retaining the original approved page layout and D1 content.
  const features=Array.isArray(post.featurePathways)?post.featurePathways:[];
 if(features.length){
  const labels={
   "applications/everyday-hydration":"Everyday hydration applications",
   "applications/kids-school":"Kids and school bottle applications",
   "applications/outdoor-travel":"Outdoor and travel applications",
   "applications/promotional-gifts":"Promotional gift bottle applications",
   "features/large-capacity":"Large-capacity bottle designs",
   "features/carry-handle":"Carry-handle bottle options",
   "features/gradient-colors":"Gradient-color bottle options",
   "features/straw-lid":"Straw-lid bottle options",
   "blog/bulk-water-bottles-for-school-student-programs":"School and student-program bottle buying guide",
   "blog/corporate-wellness-water-bottle-bulk-sourcing":"Corporate wellness bottle sourcing guide",
   "blog/parks-recreation-water-bottle-bulk-procurement":"Parks and recreation bottle procurement guide"
  };
  let links="";
  for(const target of features){
   if(!Object.hasOwn(labels,target))throw Error("Unexpected curated feature pathway");
   links+='<a href="/'+esc(target)+'/">'+esc(labels[target])+' →</a>';
  }
  body+='<section class="section buyer-pathways" aria-label="Explore related buyer resources"><div class="shell"><h2>Explore related buyer resources</h2><p>Compare relevant use cases, procurement guidance and bottle features before selecting a model.</p><div class="buyer-pathways__links">'+links+'</div></div></section>';
 }
 return body;
}
/**
 * Rebuild the order of localized CMS Blog cards from the exact D1 list order.
 * Card HTML is owner/localizer content: keep each complete article block
 * byte-for-byte and change only its position. No batch slug or date is hardcoded.
 */
function blogGridRange(source){
 const open='<div class="blog-listing__grid">',start=source.indexOf(open);
 if(start<0)throw Error("Localized Blog grid is missing");
 const token=/<\/?div\b[^>]*>/gi;token.lastIndex=start+open.length;
 let depth=1,match;
 while((match=token.exec(source))){
  if(/^<div\b/i.test(match[0])&&!/\/\s*>$/.test(match[0]))depth++;
  else if(/^<\/div\b/i.test(match[0]))depth--;
  if(depth===0)return {start,openEnd:start+open.length,closeStart:match.index,closeEnd:token.lastIndex};
 }
 throw Error("Localized Blog grid is not balanced");
}

// Recover leaf cards from both valid HTML and the historical malformed records
// where wrapper articles were added without matching closing tags. A card's
// own first closing tag is sufficient because real cards do not contain
// nested article elements; wrapper openings are discarded when another card
// opening appears before that first close.
function balancedBlogCards(inner){
 const open=/<article\b[^>]*class=["'][^"']*\bnews-card\b[^"']*["'][^>]*>/gi;
 const openings=[...inner.matchAll(open)].map(match=>({start:match.index,tagEnd:match.index+match[0].length}));
 const records=[],leaves=[];
 for(const item of openings){
  const close=/<\/article\b[^>]*>/i.exec(inner.slice(item.tagEnd));
  if(!close)continue;
  const candidate={start:item.start,end:item.tagEnd+close.index+close[0].length};
  records.push(candidate);
  const next=openings.find(nextItem=>nextItem.start>item.start);
  if(!next||next.start>=candidate.end)leaves.push(candidate);
 }
 if(!leaves.length)throw Error("Localized Blog cards could not be recovered");
 return {records,leaves:leaves.sort((a,b)=>a.start-b.start)};
}

function cardSlug(block){
 const hrefs=[...String(block).matchAll(/href="\/(?:[a-z]{2}\/)?blog\/([a-z0-9]+(?:-[a-z0-9]+)*)\//g)].map(x=>x[1]);
 if(hrefs.length!==3||new Set(hrefs).size!==1)throw Error("Localized Blog card identity or link count is invalid");
 return hrefs[0];
}

export function sortLocalizedBlogIndexByD1Order(currentHtml,d1OrderedSlugs,replacements=new Map()){
 const source=String(currentHtml??"");
 if(!Array.isArray(d1OrderedSlugs)||!d1OrderedSlugs.length)throw Error("D1 published Blog order is required");
 const expected=d1OrderedSlugs.map(value=>String(value??""));
 if(expected.some(slug=>!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug))||new Set(expected).size!==expected.length)
  throw Error("D1 published Blog order contains an invalid or duplicate slug");
 const grid=blogGridRange(source),parsed=balancedBlogCards(source.slice(grid.openEnd,grid.closeStart));
  if(parsed.leaves.length>expected.length||(!replacements.size&&parsed.leaves.length!==expected.length))throw Error("Localized Blog card count differs from D1 published count");
 const bySlug=new Map(),actual=[];
 for(const item of parsed.leaves){
  const block=source.slice(grid.openEnd+item.start,grid.openEnd+item.end),slug=cardSlug(block);
  if(bySlug.has(slug))throw Error("Duplicate localized Blog card: "+slug);
  bySlug.set(slug,replacements.get(slug)||block);actual.push(slug);
 }
 for(const [slug,block] of replacements){
  if(!expected.includes(slug))throw Error("Replacement is not in D1 published Blog order: "+slug);
  bySlug.set(slug,block);
 }
  for(const slug of expected)if(!bySlug.has(slug)&&!replacements.has(slug))throw Error("D1 published Blog article has no localized card: "+slug);
 const cards=expected.map(slug=>bySlug.get(slug));
 const nested=parsed.records.length!==parsed.leaves.length;
 if(!nested&&replacements.size===0&&actual.every((slug,index)=>slug===expected[index]))return source;
 return source.slice(0,grid.openEnd)+cards.join("\n")+source.slice(grid.closeStart);
}

export function blogCard(post){
 const url='/blog/'+post.slug+'/';
 return '<article class="news-card"><a href="'+url+'" class="news-card__image"><img src="'+esc(post.cover)+'" alt="'+esc(post.coverAlt||post.title)+'" width="1200" height="800" loading="lazy"></a><div class="news-card__info"><span class="news-card__category">'+esc((post.group||'Buyer Resources').toUpperCase())+'</span><h3><a href="'+url+'">'+esc(post.title)+'</a></h3><p>'+esc(post.description)+'</p><a class="news-card__read" href="'+url+'">Read Article →</a></div></article>';
}
export function composePage(template,body,post,route){
 if(!template.includes('<main id="main-content">'))throw Error('Blog page template missing');
 let html=template.replace(/<main id="main-content">[\s\S]*?<\/main>/,'<main id="main-content">'+body+'</main>');
 if(post){
  const url=SITE_ORIGIN+route;
  html=html.replace(/<title>[\s\S]*?<\/title>/,'<title>'+esc(post.title)+'</title>');
  html=html.replace(/<meta name="description" content="[^"]*">/,'<meta name="description" content="'+esc(post.description)+'">');
  html=html.replace(/<link rel="canonical" href="[^"]*">/,'<link rel="canonical" href="'+esc(url)+'">');
  html=html.replace(/<meta property="og:url" content="[^"]*">/,'<meta property="og:url" content="'+esc(url)+'">');
  const social=[['og:title',post.title],['og:description',post.description]];
  for(const [key,value] of social){
   const tag='<meta property="'+key+'" content="'+esc(value)+'">';
   const match=new RegExp('<meta property="'+key+'" content="[^"]*">');
   html=match.test(html)?html.replace(match,tag):html.replace('</head>',tag+'</head>');
  }
  // If the owner changes a D1 article cover, do not reuse dimensions of
  // the old immutable static shell's image (they may be incorrect).
  const oldOg=html.match(/<meta property="og:image" content="([^"]*)">/);
  const newOgUrl=SITE_ORIGIN+post.cover;
  if(!oldOg || oldOg[1]!==newOgUrl)
   html=html.replace(/<meta property="og:image:(?:width|height)" content="\d+">/g,'');
  html=html.replace(/<meta property="og:image" content="[^"]*">/,'');
  html=html.replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/g,'');
  const graph={'@context':'https://schema.org','@type':'BlogPosting',headline:post.title,description:post.description,inLanguage:'en',dateModified:contentModifiedDate(post),mainEntityOfPage:url,author:vettedBlogPerson(post)||{'@type':'Organization',name:'XUYI Bottles',url:SITE_ORIGIN+'/about/'},publisher:{'@type':'Organization',name:'XUYI Bottles'},image:[SITE_ORIGIN+post.cover]};
  if(actualPublishedDate(post))graph.datePublished=actualPublishedDate(post);
   if(post.editorialEvidence?.sources)graph.citation=post.editorialEvidence.sources
    .filter(s=>/^https:\/\/(?:www\.fda\.gov|support\.gs1\.org|food\.ec\.europa\.eu|eur-lex\.europa\.eu|www\.iso\.org|www\.eastman\.com|www\.uspto\.gov|www\.pantone\.com|health\.clevelandclinic\.org)\//.test(s.url))
    .map(s=>({'@type':'CreativeWork',name:s.label,url:s.url}));
  const safe=JSON.stringify(graph).replace(/</g,'\\u003c');
  // Only the actual visible CMS FAQs are marked up; no Google-rich-result promise.
  const validFaqs=Array.isArray(post.faqs)?post.faqs.filter(q=>
    typeof q?.question==="string"&&q.question.trim()&&typeof q?.answer==="string"&&q.answer.trim()):[];
  const faqMarkup=validFaqs.length
   ?'<script type="application/ld+json">'+JSON.stringify({
       '@context':'https://schema.org','@type':'FAQPage',inLanguage:'en',url,
       mainEntity:validFaqs.map(q=>({'@type':'Question',name:q.question,
         acceptedAnswer:{'@type':'Answer',text:q.answer}}))
     }).replace(/</g,'\\u003c')+'</script>':'';
  html=html.replace('</head>','<meta property="og:image" content="'+esc(SITE_ORIGIN+post.cover)+'"><script type="application/ld+json">'+safe+'</script>'+faqMarkup+'</head>');
 }
 return html;
}




