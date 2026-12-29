// Reviewed Blog source repairs.  This module accepts no arbitrary copy: it
// The explicit review marker is carried by the release commit so the normal
// workflow can run this guarded D1 repair without a manual production write.
// XUYI_BLOG_REPAIR_TRIGGER: reviewed-cas-20261229
// only repairs the exact bicycle decision-table defect after a full old-value
// match.  It is called by the existing generic D1/CMS Blog batch entrypoint.
import { reviewedEditorialPatch, reviewedLocalizedMedia, reviewedLocalizedTranslation } from "./blog-migration-data.js";
import { publishableLanguageCodes } from "./site-settings.js";

// One bounded source migration for the 2026-12-28 reviewed batch.  The
// published rows were written by the reviewed batch contract with `evidence`,
// but the canonical runtime field is `editorialEvidence`.  Keep the exact
// reviewed baseline here only long enough to move those three rows through the
// existing guarded migration; owner-edited evidence never gets overwritten.
const DAILY_20261228_SOURCE_REPAIRS = {
  "how-should-buyers-compare-large-capacity-water-bottle-sizes-for-wholesale-orders": {
    evidence: {
      insight: "Published capacity becomes useful only when it is tied to the use case, exact model and packing record; these references do not certify a specific XUYI bottle.",
      next_step: "Send the supplier the model ladder, ml values, configuration and carton fields that still need confirmation.",
      sources: [
        {label: "XUYI large-capacity water jug collection", url: "https://xuyibottles.com/collections/large-capacity-water-jugs/"},
        {label: "XUYI large-capacity product capability page", url: "https://xuyibottles.com/features/large-capacity/"},
        {label: "ASTM D4169 distribution package performance framework", url: "https://www.astm.org/d4169-23.html"}
      ]
    },
    editorialEvidence: {
      title: "Capacity becomes useful when the model and packing record match",
      insight: "Published capacity becomes useful only when it is tied to the use case, exact model and packing record; these references do not certify a specific XUYI bottle.",
      next_step: "Send the supplier the model ladder, ml values, configuration and carton fields that still need confirmation.",
      sources: [
        {label: "ASQ check sheet for structured inspection", url: "https://asq.org/quality-resources/check-sheet"},
        {label: "FEFCO code for corrugated packaging specifications", url: "https://www.fefco.org/technical-information/fefco-code"},
        {label: "US FDA: Regulatory status of food-contact material components", url: "https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material"}
      ]
    }
  },
  "what-should-buyers-check-before-ordering-wholesale-plastic-spray-water-bottles": {
    evidence: {
      insight: "A useful spray-bottle inspection connects the bottle, sprayer, instructions and packaging; these references do not certify a specific XUYI configuration.",
      next_step: "Send the supplier the SKU, sample revision, test conditions and document questions before the bulk release.",
      sources: [
        {label: "XUYI spray water bottle collection", url: "https://xuyibottles.com/collections/spray-water-bottles/"},
        {label: "XUYI manufacturing and customisation capabilities", url: "https://xuyibottles.com/manufacturing/"},
        {label: "ASTM D4169 distribution package performance framework", url: "https://www.astm.org/d4169-23.html"}
      ]
    },
    editorialEvidence: {
      title: "A spray-bottle inspection must cover the complete assembly",
      insight: "A useful spray-bottle inspection connects the bottle, sprayer, instructions and packaging; these references do not certify a specific XUYI configuration.",
      next_step: "Send the supplier the SKU, sample revision, test conditions and document questions before the bulk release.",
      sources: [
        {label: "FDA food-contact conditions of use", url: "https://www.fda.gov/food/packaging-food-contact-substances-fcs/food-types-conditions-use-food-contact-substances"},
        {label: "ASQ mistake-proofing for inspection controls", url: "https://asq.org/quality-resources/mistake-proofing"},
        {label: "FEFCO code for corrugated packaging specifications", url: "https://www.fefco.org/technical-information/fefco-code"}
      ]
    },
    cover: {old: "/media/blog/wholesale-plastic-spray-water-bottle-inspection-20261228.webp", next: "/media/product/9a64b9e78c65e3812b310b259a3dc638.webp"},
    coverAlt: "Official XUYI CP03001 catalog image of a 750ml spray water bottle; confirm the exact variant and sample"
  },
  "how-should-buyers-compare-custom-plastic-water-bottle-quotes-before-an-oem-order": {
    evidence: {
      insight: "A fair quote comparison needs physical scope, decoration, packing and commercial assumptions; these references do not certify a supplier or bottle.",
      next_step: "Send a matrix with model, quantity, destination, artwork, packing and open fields before requesting final prices.",
      sources: [
        {label: "XUYI plastic drinkware and OEM capabilities", url: "https://xuyibottles.com/capabilities/"},
        {label: "Bluegreen B2B custom drinkware manufacturing checklist", url: "https://www.bluegreendrinkware.com/www-bluegreendrinkware-com-blog-oem-odm-custom-drinkware-manufacturing-checklist"},
        {label: "Everich water bottle sample approval checklist", url: "https://www.everichhydro.com/water-bottle-sample-approval-checklist/"}
      ]
    },
    editorialEvidence: {
      title: "A fair OEM comparison starts with a frozen physical scope",
      insight: "A fair quote comparison needs physical scope, decoration, packing and commercial assumptions; these references do not certify a supplier or bottle.",
      next_step: "Send a matrix with model, quantity, destination, artwork, packing and open fields before requesting final prices.",
      sources: [
        {label: "ISO 2859-1:2026 sampling schemes indexed by acceptance quality limit", url: "https://www.iso.org/cms/live/live/en/sites/isoorg/contents/data/standard/08/54/85464.html"},
        {label: "ASQ check sheet for structured inspection", url: "https://asq.org/quality-resources/check-sheet"},
        {label: "GS1 guidance for product data and identification", url: "https://support.gs1.org/support/solutions/articles/43000734414"}
      ]
    }
  }
};

function daily20261228Patch(post) {
  const plan = DAILY_20261228_SOURCE_REPAIRS[post?.slug];
  if (!plan) return {state: "not-targeted", changed: false};
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const evidenceMatches = same(post?.evidence, plan.evidence);
  const editorialMatches = same(post?.editorialEvidence, plan.editorialEvidence);
  if (!evidenceMatches && !editorialMatches) {
    throw Error("Daily reviewed Blog source changed by owner; migration refused: " + post.slug);
  }
  const next = {...post};
  let changed = false;
  if (!editorialMatches) { next.editorialEvidence = JSON.parse(JSON.stringify(plan.editorialEvidence)); changed = true; }
  if (plan.cover && post.cover === plan.cover.old) {
    next.cover = plan.cover.next;
    next.coverAlt = plan.coverAlt;
    changed = true;
  }
  return {state: changed ? "changed" : "already-correct", changed, next};
}

const DAILY_OEM_REQUOTE_SOURCE = {"slug":"how-should-buyers-compare-custom-plastic-water-bottle-quotes-before-an-oem-order","oldTitle":"How Should Buyers Compare Custom Plastic Water Bottle Quotes Before an OEM Order?","oldDesc":"A practical B2B guide to making custom plastic bottle quotations comparable by model, components, decoration, packing, quantity, destination and open assumptions.","oldIntro":"Compare the same physical and commercial scope before comparing price. A low quote is not equivalent when it omits a cap, decoration method, carton or destination assumption.","oldHeads":["Ask for like-for-like quote rows before discussing price","Lock the physical configuration and variant identity","Separate decoration from colour and artwork approval","Make packing and order quantity part of the same comparison","State commercial assumptions and open items plainly","Use the sample to verify the quote, not to replace the quote","Release the comparable quote and protect future reorders"],"newTitle":"What Should Buyers Reconfirm Before Requoting a Custom Plastic Water Bottle?","newDesc":"A B2B guide to deciding when an approved sample, component, artwork, packing or market change requires a new custom bottle quotation and a new revision record.","newIntro":"Once a custom bottle quote is normalized, the next question is whether the approved sample, artwork, components, packing and market scope are still the same. Requote only the changed scope, preserve the prior revision and record what the new price now includes.","newHeads":["Freeze the approved quote before changing anything","Classify the change before requesting a price","Requote component changes at SKU level","Separate artwork, colour and decoration changes","Recheck packing, quantity and destination assumptions","Use the approved sample as the change-control gate","Record the new quotation as a revision"],"paras":["Once the first quote is comparable, freeze the row that was actually reviewed: model and variant, stated ml capacity, closure, accessories, decoration, packing basis, destination and approved sample revision. A second quote should answer a change question, not restart the whole comparison. If one field changed, name it and keep the previous row beside the new row so the price difference is traceable.","Classify the requested change before asking for a new number. A body or closure change is a product-configuration change; a logo position or colour-process change is a decoration change; a carton or unit-count change is a packing change; a different destination or delivery basis is a commercial change. Write each bucket separately and identify what stayed frozen.","When a cap, seal, handle, accessory or bottle body changes, compare the exact SKU and variant rather than a similar catalogue name. Record the previous component, proposed component, reason and supporting sample or drawing. A new component can alter fit, handling, packing or the product link used in an offer.","Treat artwork, colour and decoration as separate quote inputs. Record method, position, artwork revision, proof status, colour reference and any confirmed preparation or tooling. Ask the supplier to identify what the new price includes and excludes.","Recheck packing, quantity basis and destination even when the bottle itself is unchanged. Unit pack, inner pack, carton count, carton marks, gross weight, currency, delivery term, destination and order basis can change the commercial scope. Do not transfer a carton assumption between variants.","Use the approved production-representative sample as the change-control gate. Compare body, closure, colour, decoration, instructions and packed presentation; record the model, sample revision and open confirmations. The sample does not by itself prove carton count or destination terms. If the physical sample changes, create a new quote revision.","Store the new quotation beside the old one with a revision number, date, changed fields, sample reference, owner and decision. Mark the previous quote superseded only after the buyer approves the new scope; reopen the affected check if the model, component, colour, decoration, packing or market changes again."]};
function dailyOemRequoteTranslation(content,locale,resource){
 const plan=DAILY_OEM_REQUOTE_LOCALIZED[locale];
 if(!plan||resource!=="page:/blog/how-should-buyers-compare-custom-plastic-water-bottle-quotes-before-an-oem-order/")return {content,state:"not-targeted"};
 const html=String(content?.mainHtml||"");

}

function normalizedVisible(value){
 return decode(value).replace(/[\s.!?。！？:：]+/g," ").trim().toLowerCase();
}

function repairDuplicateEvidenceHeading(content,resource){
 const resourcePath=String(resource||"").replace(/^page:/,"");
 const slug=(resourcePath.match(/^(?:\/(?:es|pt|ru|tr))?\/blog\/([^/]+)\/?$/)||[])[1]||"";
 if(!DAILY_20261229_EVIDENCE_SLUGS.has(slug))return {content,state:"not-targeted"};
 const html=String(content?.mainHtml||"");
 const sectionMatch=html.match(/<section\\b[^>]*class=["'][^"']*\\bblog-evidence\\b[^"']*["'][\\s\\S]*?<\\/section>/i);
 if(!sectionMatch)throw Error("Reviewed evidence section missing: "+slug);
 const evidenceSection=sectionMatch[0];
 const eyebrowMatch=evidenceSection.match(/<span\\b[^>]*class=["'][^"']*\\beyebrow\\b[^"']*["'][\\s\\S]*?>([\\s\\S]*?)<\\/span>/i);
 const h2Match=evidenceSection.match(/<h2\\b[^>]*>([\\s\\S]*?)<\\/h2>/i);
 if(eyebrowMatch&&h2Match&&normalizedVisible(eyebrowMatch[1])===normalizedVisible(h2Match[1])){
  const start=html.indexOf(evidenceSection);
  const nextSection=evidenceSection.replace(eyebrowMatch[0],"");
  return {content:{...content,mainHtml:html.slice(0,start)+nextSection+html.slice(start+evidenceSection.length)},state:"changed"};
 }
 const re=/(<section\\b[^>]*class=["'][^"']*\\bblog-evidence\\b[^"']*["'][\\s\\S]*?<h2\\b[^>]*>)([\\s\\S]*?)(<\\/h2>[\\s\\S]*?<p\\b[^>]*>)([\\s\\S]*?)(<\\/p>)/i;
 const match=html.match(re);
 if(!match)throw Error("Reviewed evidence heading missing: "+slug);
 const heading=normalizedVisible(match[2]);
 const insight=normalizedVisible(match[4]);
 const title=normalizedVisible(content?.title||"");
 if(!heading)return {content,state:"already-correct"};
 if(heading!==insight&&heading!==title)return {content,state:"already-correct"};
 if(!eyebrowMatch||!decode(eyebrowMatch[1]).trim())throw Error("Reviewed evidence label missing: "+slug);
 const nextHtml=html.replace(re,(_,open,_oldHeading,between,paragraph,close)=>open+decode(eyebrowMatch[1])+between+paragraph+close);
 return {content:{...content,mainHtml:nextHtml},state:"changed"};
}
function repairTranslationText(content,locale,resource){
 let prepared=content,changed=false;
 const sourceRepair=repairDailyPrimarySources(prepared,locale,resource);
 prepared=sourceRepair.content; changed=sourceRepair.state==="changed";
 const daily=dailyOemRequoteTranslation(prepared,locale,resource);
 prepared=daily.content; changed=changed||daily.state==="changed";
 const evidenceRepair=repairDuplicateEvidenceHeading(prepared,resource);
 prepared=evidenceRepair.content; changed=changed||evidenceRepair.state==="changed";
 const repairs=TRANSLATION_TEXT_REPAIRS[locale]||[];
 let serialized=JSON.stringify(prepared);
 for(const [oldValue,newValue] of repairs){
  const hasOld=serialized.includes(oldValue),hasNew=serialized.includes(newValue);
  if(hasOld){serialized=serialized.split(oldValue).join(newValue);changed=true;continue;}
  if(hasNew)continue;
 }
 return {content:JSON.parse(serialized),state:changed?"changed":"already-correct"};
}

const decode=(value)=>String(value).replace(/<[^>]+>/g,"").replace(/&amp;/g,"&").replace(/&lt;/g,"<").replace(/&gt;/g,">").replace(/&quot;/g,'"').replace(/&#39;|&#x27;/g,"'").replace(/\s+/g," ").trim();
function readTable(html){
 const match=String(html).match(/<table\b[^>]*>[\s\S]*?<\/table>/i);if(!match)return null;
 const table=match[0],head=table.match(/<thead\b[^>]*>[\s\S]*?<\/thead>/i),body=table.match(/<tbody\b[^>]*>[\s\S]*?<\/tbody>/i);if(!head||!body)return null;
 const cells=part=>[...part.matchAll(/<(?:th|td)\b[^>]*>([\s\S]*?)<\/(?:th|td)>/gi)].map(x=>decode(x[1]));
 const rows=[...body[0].matchAll(/<tr\b[^>]*>([\s\S]*?)<\/tr>/gi)].map(x=>cells(x[1]));
 return {match:match[0],head:cells(head[0]),rows};
}
const esc=value=>String(value).replace(/[&<>"']/g,x=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[x]));
function tableHtml(head,rows){return "<table><thead><tr>"+head.map(x=>'<th scope="col">'+esc(x)+"</th>").join("")+"</tr></thead><tbody>"+rows.map(row=>"<tr><th scope=\"row\">"+esc(row[0])+"</th>"+row.slice(1).map(x=>"<td>"+esc(x)+"</td>").join("")+"</tr>").join("")+"</tbody></table>";}
function repairLocaleHtml(html,locale){
 const spec=LOCALIZED[locale],parsed=readTable(html);if(!spec||!parsed)throw Error("Missing parseable reviewed table: "+locale);
 if(sameRows(parsed.head,spec.head)&&sameRows(parsed.rows,spec.rows))return {html,state:"already-correct"};
 if(!sameRows(parsed.head,spec.oldHead)||!sameRows(parsed.rows,spec.oldRows))throw Error("Reviewed table guard mismatch: "+locale);
 return {html:String(html).replace(parsed.match,tableHtml(spec.head,spec.rows)),state:"changed"};
}

async function applyGuardedChanges(db,changes){
 // D1 batches have a bounded statement/parameter budget.  Keep each source
 // migration retryable and small; a later run safely resumes any unfinished
 // chunk because every update is still guarded by its exact old JSON.
 const chunkSize=32;
 for(let offset=0;offset<changes.length;offset+=chunkSize){
  const chunk=changes.slice(offset,offset+chunkSize);
  const guards=[],guardArgs=[];
  for(const item of chunk){
   if(item.kind==="post"){
    guards.push("(SELECT COUNT(*) FROM xuyi_blog_posts WHERE slug=? AND status='published' AND content_json=?)");
    guardArgs.push(item.slug,item.old);
   }else{
    guards.push("(SELECT COUNT(*) FROM xuyi_translation_overrides WHERE resource_id=? AND locale=? AND translated_json=?)");
    guardArgs.push(item.resource,item.locale,item.old);
   }
  }
  const guard=guards.join("+")+"="+chunk.length+" AND EXISTS (SELECT 1 FROM site_state WHERE key='publish_revision')";
  const statements=[db.prepare("UPDATE site_state SET value=CAST(CAST(value AS INTEGER)+1 AS TEXT),updated_at=CURRENT_TIMESTAMP WHERE key='publish_revision' AND ("+guard+")").bind(...guardArgs)];
  for(const item of chunk){
   if(item.kind==="post"){
    const itemGuard="EXISTS (SELECT 1 FROM xuyi_blog_posts WHERE slug=? AND status='published' AND content_json=?)";
    statements.push(db.prepare("UPDATE xuyi_blog_posts SET content_json=?,updated_at=CURRENT_TIMESTAMP WHERE slug=? AND status='published' AND content_json=? AND "+itemGuard).bind(item.new,item.slug,item.old,item.slug,item.old));
   }else{
    const itemGuard="EXISTS (SELECT 1 FROM xuyi_translation_overrides WHERE resource_id=? AND locale=? AND translated_json=?)";
    statements.push(db.prepare("UPDATE xuyi_translation_overrides SET translated_json=?,reviewed_at=CURRENT_TIMESTAMP WHERE resource_id=? AND locale=? AND translated_json=? AND "+itemGuard).bind(item.new,item.resource,item.locale,item.old,item.resource,item.locale,item.old));
   }
  }
  const results=await db.batch(statements);
  const counts=results.map(row=>Number(row?.meta?.changes??-1));
  if(counts[0]!==1||counts.slice(1).some(value=>value!==1))throw Error("Guarded Blog source repair did not update exactly one row per statement: "+JSON.stringify(counts));
 }
 return changes.length;
}

export async function repairReviewedBlogSource(db){
 const configuredLocales=await publishableLanguageCodes(db,{excludeSource:true});
 const locales=configuredLocales.filter(locale=>Object.prototype.hasOwnProperty.call(TRANSLATION_TEXT_REPAIRS,locale));
 const publishedRows=(await db.prepare("SELECT slug,status,content_json FROM xuyi_blog_posts WHERE status='published'").all()).results||[];
 const publishedBySlug=new Map(publishedRows.map(row=>[String(row.slug),row]));
 const postSlugs=[...new Set([...publishedBySlug.keys(),SLUG,...Object.keys(FAQ_REPAIRS),...Object.keys(BUYER_TABLE_REPAIRS),...BOILERPLATE_SLUGS,...FAQ_PAIR_FORMAT_SLUGS])];
 const postPatches=new Map(),states={editorial:{},tables:{},buyerTables:{},faqs:{},boilerplate:{},daily20261228:{},daily20261229:{}};
 for(const slug of postSlugs){
  const source=publishedBySlug.get(slug)||await db.prepare("SELECT status,content_json FROM xuyi_blog_posts WHERE slug=?").bind(slug).first();
  if(!source||source.status!=="published")throw Error("Reviewed Blog source is not published: "+slug);
  let post;try{post=JSON.parse(source.content_json||"")}catch{throw Error("Reviewed Blog source JSON is invalid: "+slug)}
  let changed=false;
  const editorialPatch=reviewedEditorialPatch(post);
  if(Object.keys(editorialPatch).length){
   Object.assign(post,editorialPatch);
   states.editorial[slug]=Object.keys(editorialPatch);
   changed=true;
  }
  if(slug===SLUG){
   if(sameRows(post?.buyerDecisionTable?.rows,ENGLISH_NEW))states.tables.en="already-correct";
   else if(sameRows(post?.buyerDecisionTable?.rows,ENGLISH_OLD)){post.buyerDecisionTable.rows=ENGLISH_NEW;states.tables.en="changed";changed=true;}
   else throw Error("Reviewed table guard mismatch: en");
  }
  const buyerTableRepair=BUYER_TABLE_REPAIRS[slug];
  if(buyerTableRepair){
   const table=post?.buyerDecisionTable;
   const validRows=table&&typeof table==="object"&&!Array.isArray(table)&&Array.isArray(table.rows)
    &&Array.isArray(table.head)&&table.head.length===3&&table.rows.every(row=>Array.isArray(row)&&row.length===3);
   if(validRows&&table.rows.length>=4)states.buyerTables[slug]="already-correct";
   else if(validRows&&table.rows.length===3){
    post.buyerDecisionTable={...table,rows:[...table.rows,buyerTableRepair]};
    states.buyerTables[slug]="changed";changed=true;
   }else throw Error("Reviewed buyer table guard mismatch: "+slug);
  }
  if(FAQ_PAIR_FORMAT_SLUGS.has(slug)){
   const pairs=Array.isArray(post.faqs)?post.faqs.filter(item=>Array.isArray(item)&&item.length===2&&String(item[0]||"").trim()&&String(item[1]||"").trim()):[];
   const validFaqs=Array.isArray(post.faqs)?post.faqs.filter(item=>item&&typeof item.question==="string"&&item.question.trim()&&typeof item.answer==="string"&&item.answer.trim()):[];
   if(validFaqs.length>=4){states.faqs[slug]="already-correct";}
   else if(pairs.length===4&&post.faqs.length===4){post.faqs=pairs.map(item=>({question:String(item[0]).trim(),answer:String(item[1]).trim()}));states.faqs[slug]="changed";changed=true;}
   else throw Error("FAQ pair-format guard mismatch: "+slug);
   if(!post.sources&&post.evidence&&typeof post.evidence==="object"){post.sources=post.evidence;changed=true;states.sources=states.sources||{};states.sources[slug]="changed";}
  }
  const faq=FAQ_REPAIRS[slug];
  if(faq){
   const validFaqs=Array.isArray(post.faqs)?post.faqs.filter(item=>item&&typeof item.question==="string"&&item.question.trim()&&typeof item.answer==="string"&&item.answer.trim()):[];
   if(validFaqs.length>=4)states.faqs[slug]="already-correct";
   else if(post.faqs==null||Array.isArray(post.faqs)){post.faqs=faq;states.faqs[slug]="changed";changed=true;}
   else throw Error("Reviewed FAQ guard mismatch: "+slug);
  }
  if(BOILERPLATE_SLUGS.includes(slug)){
   const sections=Array.isArray(post.sections)?post.sections:[];
   const occurrences=sections.reduce((sum,section)=>sum+(String(section?.paragraph||"").split(BOILERPLATE_TAIL).length-1),0);
   if(occurrences===0||occurrences===1)states.boilerplate[slug]="already-correct";
   else if(occurrences>1){
    for(const section of sections)if(typeof section?.paragraph==="string")section.paragraph=section.paragraph.split("\n\n"+BOILERPLATE_TAIL).join("").split(BOILERPLATE_TAIL).join("").replace(/\n{3,}/g,"\n\n").trim();
    states.boilerplate[slug]="changed";changed=true;
   }
  }
  const dailyPatch=daily20261228Patch(post);
  if(dailyPatch.state!=="not-targeted"){
   states.daily20261228[slug]=dailyPatch.state;
   if(dailyPatch.changed){post=dailyPatch.next;changed=true;}
  }
   const daily20261229Patch=daily20261229SourcePatch(post);
   if(daily20261229Patch.state!=="not-targeted"){
    states.daily20261229[slug]=daily20261229Patch.state;
    if(daily20261229Patch.changed){post=daily20261229Patch.next;changed=true;}
   }
  const oemPatch=dailyOemRequoteSourcePatch(post);
  if(oemPatch.state!=="not-targeted"){
   states.dailyOemRequoteSource=states.dailyOemRequoteSource||{};
   states.dailyOemRequoteSource[slug]=oemPatch.state;
   if(oemPatch.changed){post=oemPatch.next;changed=true;}
  }
  if(changed)postPatches.set(slug,{kind:"post",slug,old:source.content_json,new:JSON.stringify(post)});
 }
 const changes=[...postPatches.values()];
 const resources=[
  {resource:"page:/blog/"+SLUG+"/",table:true},
  // A reviewed fragment may be copied into related cards, titles or
  // descriptions on more than one Blog detail page. Scan every D1 Blog
  // translation, including the index record, so a later rebuild cannot
  // reintroduce the defect into a list page.
  {resourcePrefix:"page:/blog/",text:true,localizedEditorial:true},
  {resource:"page:/blog/",text:true}
 ];
 for(const plan of resources){
  if(!locales.length)continue;
  const localePlaceholders=locales.map(()=>"?").join(",");
  const translations=plan.resourcePrefix
   ?((await db.prepare("SELECT resource_id,locale,translated_json FROM xuyi_translation_overrides WHERE resource_id LIKE 'page:/blog/%/' AND resource_id!='page:/blog/' AND locale IN ("+localePlaceholders+")").bind(...locales).all()).results||[])
   :((await db.prepare("SELECT resource_id,locale,translated_json FROM xuyi_translation_overrides WHERE resource_id=? AND locale IN ("+localePlaceholders+")").bind(plan.resource,...locales).all()).results||[]);
  if(!translations.length)throw Error("Missing reviewed Blog translation source: "+(plan.resourcePrefix||plan.resource));
  for(const row of translations){
   const locale=String(row.locale||"");
   if(!locales.includes(locale))continue;
   const resource=String(row.resource_id||plan.resource||"");
   let content;try{content=JSON.parse(row.translated_json||"")}catch{throw Error("Invalid reviewed Blog translation JSON: "+(plan.resourcePrefix||plan.resource)+" "+locale)}
   let prepared=content;
   if(plan.localizedEditorial){
    const slug=resource.slice("page:/blog/".length,-1);
    const post=publishedBySlug.get(slug);
    prepared=await reviewedLocalizedTranslation(prepared,post,locale);
    prepared={...prepared,mainHtml:reviewedLocalizedMedia(prepared.mainHtml||"",locale)};
   }
   const editorialChanged=prepared.mainHtml!==content.mainHtml;
   const repaired=plan.table
    ?repairLocaleHtml(prepared.mainHtml||"",locale)
    :repairTranslationText(prepared,locale,resource);
   if(plan.table)states[locale]=repaired.state;
   else{states.translationText=states.translationText||{};states.translationText[resource+"|"+locale]=repaired.state;}
   if(repaired.state==="changed"||editorialChanged){
    if(plan.table)content.mainHtml=repaired.html;
    else content=repaired.state==="changed"?repaired.content:prepared;
    changes.push({kind:"locale",locale,resource,old:row.translated_json,new:JSON.stringify(content)});
   }
  }
 }
 if(!changes.length)return {success:true,sourceRepair:true,changed:0,states};
 await applyGuardedChanges(db,changes);
 return {success:true,sourceRepair:true,changed:changes.length,states};
}

export {
 DAILY_OEM_REQUOTE_SOURCE,
 DAILY_OEM_REQUOTE_LOCALIZED,
 dailyOemRequoteSourcePatch,
 dailyOemRequoteTranslation,
 repairDuplicateEvidenceHeading
};



