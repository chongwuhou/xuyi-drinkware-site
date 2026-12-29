import assert from "node:assert/strict";
import {blogHtml} from "../functions/_shared/blog-cms-render.js";
import {composePage} from "../functions/_shared/blog-cms-page.js";
import {DAILY_OEM_REQUOTE_SOURCE, DAILY_OEM_REQUOTE_LOCALIZED, dailyOemRequoteSourcePatch, dailyOemRequoteTranslation, repairDuplicateEvidenceHeading} from "../functions/_shared/blog-source-repairs.js";
import EVIDENCE from "../data/editorial-evidence.json" with {type:"json"};

const template='<html lang="en"><head><title>Blog</title><meta name="description" content="Old"><link rel="canonical" href="https://xuyibottles.com/blog/"><meta property="og:url" content="https://xuyibottles.com/blog/"></head><body><main id="main-content">old static content</main></body></html>';
for(const [slug,evidence] of Object.entries(EVIDENCE)){
 const post={
  slug,title:"A Model-Specific Plastic Water Bottle Buyer Guide",
  description:"Check current requirements for a reusable plastic bottle order.",cover:"/media/ppt/slide-030.webp",
  intro:"This buyer guide links relevant primary rules to supplier sourcing decisions.",
  updated:"2026-10-09",editorial_reviewed_at:"2026-10-10",editorialEvidence:evidence,
  sections:[{heading:"Define the SKU",paragraph:"Specify materials and destination market for this SKU."}],
  checklist:["Confirm the assembled bottle"],faqs:[],related:[]
 };
 const body=blogHtml(post);
 assert.equal(body.match(/id="primary-sources"/g)?.length,1,slug);
 assert(body.includes("SOURCE-CHECKED BUYER NOTES"),slug);
 assert(body.includes("Published 2026-10-09")&&body.includes("Reviewed 2026-10-10"),slug);
 assert(body.includes("This buyer guide links relevant primary"),slug);
 assert(body.includes('class="blog-author-byline"')&&body.includes('rel="author" href="/about/"'),slug);
 for(const ref of evidence.sources)assert(body.includes(ref.url),slug+" "+ref.url);
 const page=composePage(template,body,post,"/blog/"+slug+"/");
 assert(page.includes('dateModified":"2026-10-10"'),slug);
 const data=JSON.parse(page.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)?.[1]||"{}");
 assert.equal(data.citation?.length,evidence.sources.length,slug);
 assert.equal(data.mainEntityOfPage,"https://xuyibottles.com/blog/"+slug+"/");
 assert.equal(data.author?.name,"XUYI Bottles",slug);
 assert.equal(data.author?.url,"https://xuyibottles.com/about/",slug);
}
const other=blogHtml({slug:"independent-buyer-guide",title:"Unrelated Blog",description:"Other content",cover:"/media/ppt/slide-030.webp",intro:"Original text",updated:"2026-10-08",sections:[],checklist:[],faqs:[]});
assert(!other.includes("id=\"primary-sources\""));

const duplicateEvidencePost={
 slug:"duplicate-evidence-heading",title:"A reorder sheet is a control document, not a copied old quote.",
 description:"A reviewed buyer note.",cover:"/media/ppt/slide-030.webp",updated:"2026-10-08",
 intro:"Original text",sections:[],checklist:[],faqs:[],
 editorialEvidence:{
  title:"A reorder sheet is a control document, not a copied old quote.",
  insight:"A reorder sheet is a control document, not a copied old quote.",
  next_step:"Compare the current sheet with the retained approval sample.",
  sources:[{label:"ASQ check sheet",url:"https://asq.org/quality-resources/check-sheet"}]
 }
};
const duplicateBody=blogHtml(duplicateEvidencePost);
assert(duplicateBody.includes('<h2 id="primary-sources-heading">SOURCE-CHECKED BUYER NOTES</h2>'));
assert.equal((duplicateBody.match(/SOURCE-CHECKED BUYER NOTES/g)||[]).length,1,
 "identical source eyebrow and H2 must render only once");
const duplicateEvidenceSection=duplicateBody.match(/<section class="blog-evidence"[\s\S]*?<\/section>/)?.[0]||"";
assert.equal((duplicateEvidenceSection.match(/A reorder sheet is a control document, not a copied old quote\./g)||[]).length,1);

const materializedPt = '<main><section class="blog-evidence" id="primary-sources"><span class="eyebrow">NOTAS DE COMPRA COM FONTES VERIFICADAS</span><h2 id="primary-sources-heading">NOTAS DE COMPRA COM FONTES VERIFICADAS</h2><p>Texto existente aprobado.</p><ul><li><a href="https://asq.org/quality-resources/check-sheet">Referencia</a></li></ul></section><p id="after">No tocar</p></main>';
const materializedPtResult = repairDuplicateEvidenceHeading(
 {slug:"how-should-buyers-build-a-custom-water-bottle-production-timeline-before-a-bulk-order",title:"Página PT",mainHtml:materializedPt},
 "page:/pt/blog/how-should-buyers-build-a-custom-water-bottle-production-timeline-before-a-bulk-order/"
);
assert.equal(materializedPtResult.state,"changed");
assert.equal(materializedPtResult.content.mainHtml,materializedPt.replace('<span class="eyebrow">NOTAS DE COMPRA COM FONTES VERIFICADAS</span>',""));
assert(materializedPtResult.content.mainHtml.includes('<h2 id="primary-sources-heading">NOTAS DE COMPRA COM FONTES VERIFICADAS</h2>'));
assert(materializedPtResult.content.mainHtml.includes('<p id="after">No tocar</p>'));

const materializedTr = '<main><section class="blog-evidence" id="primary-sources"><span class="eyebrow">KAYNAKLARI KONTROL EDİLMİŞ ALICI NOTLARI</span><h2 id="primary-sources-heading">KAYNAKLARI KONTROL EDİLMİŞ ALICI NOTLARI</h2><p>Mevcut onaylı metin.</p></section></main>';
const materializedTrResult = repairDuplicateEvidenceHeading(
 {slug:"what-should-importers-reconcile-when-a-wholesale-water-bottle-packing-list-is-ready",title:"TR sayfası",mainHtml:materializedTr},
 "page:/tr/blog/what-should-importers-reconcile-when-a-wholesale-water-bottle-packing-list-is-ready/"
);
assert.equal(materializedTrResult.state,"changed");
assert.equal((materializedTrResult.content.mainHtml.match(/class="eyebrow"/g)||[]).length,0);
assert(materializedTrResult.content.mainHtml.includes("KAYNAKLARI KONTROL EDİLMİŞ ALICI NOTLARI"));

const distinctMaterialized = materializedPt.replace(
 '<h2 id="primary-sources-heading">NOTAS DE COMPRA COM FONTES VERIFICADAS</h2>',
 '<h2 id="primary-sources-heading">La capacidad conecta uso, modelo y embalaje</h2>'
);
const distinctResult = repairDuplicateEvidenceHeading(
 {slug:"how-should-buyers-build-a-custom-water-bottle-production-timeline-before-a-bulk-order",title:"Página PT",mainHtml:distinctMaterialized},
 "page:/pt/blog/how-should-buyers-build-a-custom-water-bottle-production-timeline-before-a-bulk-order/"
);
assert.equal(distinctResult.state,"already-correct");
assert.equal(distinctResult.content.mainHtml,distinctMaterialized);

const sourcePlan=DAILY_OEM_REQUOTE_SOURCE;
const exactSource={
 slug:sourcePlan.slug,title:sourcePlan.newTitle,description:sourcePlan.newDesc,intro:sourcePlan.newIntro,
 sections:sourcePlan.newHeads.map((heading,index)=>({heading,paragraph:sourcePlan.paras[index]}))
};
assert.equal(dailyOemRequoteSourcePatch(exactSource).state,"already-correct");
const editedSource=structuredClone(exactSource);
editedSource.sections[2].paragraph += " Owner-approved wording.";
assert.equal(dailyOemRequoteSourcePatch(editedSource).changed,false,
 "an edited English paragraph must not be overwritten by a title/head match");
assert.equal(dailyOemRequoteSourcePatch(editedSource).state,"skipped-owner-edited");

const localizedPlan=DAILY_OEM_REQUOTE_LOCALIZED.es;
const localizedHtml=localizedPlan.newHeads.map((heading,index)=>
 `<section id="article-section-${index}"><h2>${heading}</h2><p>${localizedPlan.paras[index]}${index===5?' <span class="blog-editorial__product-note"><a href="/es/products/cp03001/">Modelo cp03001</a></span>':''}</p></section>`
).join("");
const exactTranslation={title:localizedPlan.newTitle,description:localizedPlan.newDesc,mainHtml:localizedHtml};
assert.equal(dailyOemRequoteTranslation(exactTranslation,"es","page:/blog/how-should-buyers-compare-custom-plastic-water-bottle-quotes-before-an-oem-order/").state,"already-correct");
const editedTranslation=structuredClone(exactTranslation);
editedTranslation.mainHtml=editedTranslation.mainHtml.replace(localizedPlan.paras[1],localizedPlan.paras[1]+" Owner-approved wording.");
const translationGuard=dailyOemRequoteTranslation(editedTranslation,"es","page:/blog/how-should-buyers-compare-custom-plastic-water-bottle-quotes-before-an-oem-order/");
assert.equal(translationGuard.changed,false,
 "an edited localized paragraph must not be overwritten by a title/head match");
assert.equal(translationGuard.state,"skipped-owner-edited");
assert.equal(translationGuard.content.mainHtml,editedTranslation.mainHtml);

const ownerChangedPost={
 slug:"owner-changed-cover",title:"Independent factory buying guide",description:"Buyer references",
 cover:"/media/ppt/slide-030.webp",updated:"2026-10-09",
 intro:"Original D1 editorial intro",sections:[],checklist:[],faqs:[]
};
const staticCoverShell=template.replace("</head>",'<meta property="og:image" content="https://xuyibottles.com/assets/blog/static-cover.webp"><meta property="og:image:width" content="960"><meta property="og:image:height" content="720"></head>');
const switched=composePage(staticCoverShell,blogHtml(ownerChangedPost),ownerChangedPost,"/blog/owner-changed-cover/");
assert(!switched.includes('property="og:image:width"')&&!switched.includes('property="og:image:height"'),
 "D1-edited cover must not retain misleading dimensions from the old static shell");
assert(switched.includes('property="og:image" content="https://xuyibottles.com/media/ppt/slide-030.webp"'));
console.log("XUYI_DYNAMIC_BLOG_EVIDENCE_PASSED",Object.keys(EVIDENCE).length,"D1 articles; originals preserved; schema citations consistent");


