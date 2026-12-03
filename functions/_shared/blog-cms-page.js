// Canonical Blog CMS stage. Historical JSON is migration-only; runtime fields come from D1.
import SITE_CONFIG from '../../deployment/site.config.json' with {type:'json'};
import { esc } from './blog-cms-escape.js';
import { actualPublishedDate, contentModifiedDate, vettedBlogPerson } from './blog-cms-records.js';
const SITE_ORIGIN=SITE_CONFIG.site.origin;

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




