// Canonical Blog CMS stage. Historical JSON is migration-only; runtime fields come from D1.
import { esc } from './blog-cms-escape.js';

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




