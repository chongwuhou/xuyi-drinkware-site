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
const DAILY_20261229_SOURCE_REPAIRS = {
 "what-should-buyers-put-in-a-wholesale-water-bottle-reorder-sheet": {
  old: "without changing the article URL or relying on a memory of the previous order.",
  next: "without relying on a memory of the previous order."
 }
};
const DAILY_20261229_EVIDENCE_SLUGS = new Set([
 "what-should-buyers-put-in-a-wholesale-water-bottle-reorder-sheet",
 "how-should-buyers-build-a-custom-water-bottle-production-timeline-before-a-bulk-order",
 "what-should-importers-reconcile-when-a-wholesale-water-bottle-packing-list-is-ready"
]);

const DAILY_20261231_RELATED_LINK_REPAIR = {
 slug: "what-should-buyers-check-in-a-water-bottle-aql-inspection-plan-before-shipment",
 old: "how-can-buyers-check-water-bottle-leak-resistance-before-a-wholesale-order",
 next: "wholesale-water-bottle-leak-test-sample-approval-guide",
 localized: {
  es: {oldTitle:"Resistencia a fugas",oldDescription:"Cómo revisar muestras antes del pedido",newTitle:"¿Cómo pueden comprobar los compradores la resistencia a fugas antes de un pedido mayorista?",newDescription:"Guía B2B para aprobar muestras y revisar botella, tapa, sello, transporte, limpieza y controles de fugas antes de comprar al por mayor."},
  pt: {oldTitle:"Resistência a fugas",oldDescription:"Como verificar amostras antes do pedido",newTitle:"Como compradores podem verificar vazamentos antes de um pedido de garrafas no atacado?",newDescription:"Guia B2B de aprovação de amostra para verificar garrafa, tampa, vedante, transporte, limpeza e testes antes da compra no atacado."},
  ru: {oldTitle:"Герметичность",oldDescription:"Как проверить образцы до заказа",newTitle:"Как покупателям проверить герметичность бутылок до оптового заказа?",newDescription:"B2B-руководство по утверждению образца: корпус, крышка, уплотнитель, перевозка, очистка и производственная проверка до закупки."},
  tr: {oldTitle:"Sızıntı direnci",oldDescription:"Sipariş öncesi numune kontrolü",newTitle:"Alıcılar toptan siparişten önce su şişesi sızdırmazlığını nasıl kontrol etmeli?",newDescription:"Toptan alımdan önce şişe, kapak, conta, taşıma, temizlik ve üretim sızdırmazlık şartlarını inceleyen B2B numune onay rehberi."}
 }
};
function daily20261231RelatedPostPatch(post){
 const plan=DAILY_20261231_RELATED_LINK_REPAIR;
 if(post?.slug!==plan.slug)return {state:"not-targeted",changed:false,next:post};
 const related=Array.isArray(post?.related)?post.related:[];
 const index=related.indexOf(plan.old);
 if(index<0){
  if(related.includes(plan.next))return {state:"already-correct",changed:false,next:post};
  throw Error("Reviewed related-link guard mismatch: "+plan.slug);
 }
 const next={...post,related:[...related]};
 next.related[index]=plan.next;
 return {state:"changed",changed:true,next};
}
function daily20261231RelatedTranslationPatch(html,locale){
 const plan=DAILY_20261231_RELATED_LINK_REPAIR;
 const spec=plan.localized[locale];
 if(!spec)return {state:"not-targeted",changed:false,html};
 const oldHref="/"+locale+"/blog/"+plan.old+"/";
 const newHref="/"+locale+"/blog/"+plan.next+"/";
 const body=String(html||"");
 if(body.includes(newHref))return {state:"already-correct",changed:false,html:body};
 if(!body.includes(oldHref))return {state:"not-targeted",changed:false,html:body};
 let next=body.split(oldHref).join(newHref);
 if(spec.oldTitle)next=next.split(spec.oldTitle).join(spec.newTitle);
 if(spec.oldDescription)next=next.split(spec.oldDescription).join(spec.newDescription);
 return {state:"changed",changed:true,html:next};
}

function daily20261229SourcePatch(post){
 const plan=DAILY_20261229_SOURCE_REPAIRS[post?.slug];
 if(!plan)return {state:"not-targeted",changed:false,next:post};
 const sections=Array.isArray(post?.sections)?post.sections:[];
 const matches=sections.filter(section=>String(section?.paragraph||"").includes(plan.old));
 if(matches.length===0){
  const already=sections.some(section=>String(section?.paragraph||"").includes(plan.next));
  if(already)return {state:"already-correct",changed:false,next:post};
  throw Error("Reviewed 2026-12-29 source guard mismatch: "+post.slug);
 }
 if(matches.length!==1)throw Error("Reviewed 2026-12-29 source marker is not unique: "+post.slug);
 return {state:"changed",changed:true,next:{...post,sections:sections.map(section=>({...section,paragraph:String(section?.paragraph||"").split(plan.old).join(plan.next)}))}};
}

function sectionParagraph(html,index){
 const re=new RegExp('<section\\b[^>]*id=["\\\']article-section-'+index+'["\\\'][\\s\\S]*?<p\\b[^>]*>([\\s\\S]*?)</p>','i');
 const match=String(html||"").match(re);
 const body=match?String(match[1]).replace(/<span\b[^>]*class=["'][^"']*\bblog-editorial__product-note\b[^"']*["'][\s\S]*?<\/span>/i,""):"";
 return body?decode(body):"";
}

function dailyOemRequoteSourcePatch(post){
 const plan=DAILY_OEM_REQUOTE_SOURCE;
 if(post?.slug!==plan.slug)return {state:"not-targeted",changed:false,next:post};
 const sections=Array.isArray(post?.sections)?post.sections:[];
 const heads=sections.map(x=>String(x?.heading||""));
 const paragraphs=sections.map(x=>String(x?.paragraph||""));
 const ready=post?.title===plan.newTitle&&post?.description===plan.newDesc&&post?.intro===plan.newIntro&&heads.length===7&&heads.every((x,i)=>x===plan.newHeads[i])&&paragraphs.every((x,i)=>x===plan.paras[i]);
 if(ready)return {state:"already-correct",changed:false,next:post};
 // This historical source migration is complete in production. A title/head
 // match is not permission to replace a buyer's edited paragraph: CAS protects
 // concurrency, not editorial ownership. Leave every non-exact row untouched.
 return {state:"skipped-owner-edited",changed:false,next:post};
}
const SLUG = "bicycle-shop-water-bottle-cage-fit-wholesale-buying";
// Exact, reviewed translation repairs for one legacy article. These are
// source migrations, not render-time substitutions: after the guarded D1
// update, a future admin/API republish keeps the corrected translation.
const TRANSLATION_TEXT_REPAIRS = {
 es: [["gorras deportivas", "botellas deportivas"]],
 pt: [["especificar it", "especificar o material"], ["depende depende", "depende do formato"]],
 ru: [["спортивных кепок", "спортивных крышек"], ["оба понятны, но не являются синонимами", "оба могут быть прозрачными, но это не синонимы"]],
 tr: [
  ["Şeffaf şişeler, spor şapkalar ve uygun fiyatlı içecek takımları planlayan OEM alıcıları için dört plastiğin pratik bir karşılaştırması.", "Şeffaf su şişeleri, spor şişesi kapakları ve ekonomik plastik içecek ürünlerini değerlendiren OEM alıcıları için Tritan, PP, PETG ve PC karşılaştırması."],
  ["anlaşılır olabilir", "şeffaf olabilir"],
  ["spor şapkalar", "spor şişesi kapakları"],
  ["spor şapka", "spor şişesi kapağı"]
 ]
};
// Three D1-only buyer guides were published with a three-row decision matrix.
// The shared CMS contract requires four or more rows. Extend only these
// reviewed slugs with one topic-specific approval row; never invent a matrix
// for an unrelated article or overwrite a valid owner edit.
const BUYER_TABLE_REPAIRS = {
 "how-can-distributors-write-reusable-water-bottle-defect-returns-policy-before-wholesale-order": ["Close the claim with a root-cause action", "Disposition, affected quantity, cause, corrective action and next-order check", "Approve claim closure"],
 "what-should-a-wholesale-water-bottle-commercial-invoice-packing-list-include-before-export": ["Run a three-way document reconciliation", "Purchase order, commercial invoice, packing list, cartons, weights and delivery term", "Approve shipment documents"],
 "what-should-buyers-include-in-wholesale-water-bottle-carton-drop-test-plan-before-shipment": ["Set acceptance and escalation rules", "Carton, bottle, closure, decoration, test record and release decision", "Approve release or retest"]
};
const FAQ_PAIR_FORMAT_SLUGS = new Set([
 "how-can-buyers-compare-wholesale-water-bottle-closure-cleaning-routines",
 "what-should-importers-record-for-wholesale-water-bottle-batch-traceability",
 "how-do-retailers-plan-a-reusable-water-bottle-launch-with-sample-gates"
]);
const FAQ_REPAIRS = {
 "clear-plastic-water-bottle-quality-wholesale-check":[
  {question:"What should a buyer check before ordering clear plastic water bottles wholesale?",answer:"Inspect transparency, haze, molding marks, base stability, cap fit, seals and the approved color under the same lighting used for the sample review. Record the exact SKU and finish before comparing bulk quotes."},
  {question:"Can a product photo prove which resin a clear bottle uses?",answer:"No. A photo can show appearance, not the resin grade or food-contact status. Ask for the exact material specification and applicable documentation for the offered assembly and destination market."},
  {question:"Should a buyer approve a bulk order from one attractive sample?",answer:"No. Approve a production-representative sample, freeze the body, cap, seal, color and decoration details, then define receiving checks for the delivered cartons."},
  {question:"Which clear-bottle details belong in a wholesale RFQ?",answer:"List the model, capacity, dimensions, material, cap and seal, color or clarity target, logo method, packaging, quantity, destination and the evidence required for approval."}
 ],
 "car-cup-holder-water-bottle-fit-wholesale-checklist":[
  {question:"Will one reusable bottle fit every car cup holder?",answer:"No. Vehicle cup holders vary in diameter, depth, taper and surrounding clearance. Test the complete production-representative bottle in the target vehicles before using a fit claim in wholesale listings."},
  {question:"What should a buyer measure during a cup-holder fit check?",answer:"Record the bottle base diameter, overall height, lid and handle clearance, filled stability, removal grip and any contact with the vehicle controls. Name the vehicle and holder tested with the result."},
  {question:"Does a mounted product photo prove compatibility?",answer:"No. A photo illustrates a use context but does not verify the exact SKU, fill state or every vehicle holder. Use a signed physical sample and a documented test set."},
  {question:"What should be frozen before a wholesale reorder?",answer:"Freeze the exact bottle, cap, seal, dimensions, color, decoration and packaging configuration. A lid or body change can alter clearance even when the catalog model name stays similar."}
 ],
 "recycled-plastic-water-bottle-food-contact-wholesale":[
  {question:"Can recycled plastic be assumed food-contact safe?",answer:"No. Recycled content does not by itself prove suitability for food contact. Verify the exact resin, process, assembly and destination-market documentation before making a claim."},
  {question:"Does recycled content guarantee the same performance as virgin resin?",answer:"No. Clarity, color, odor, impact behavior and cleaning performance depend on the specified material and process. Compare production-representative samples and the supplier's evidence for the offered SKU."},
  {question:"What evidence should an importer request?",answer:"Request the material specification, applicable food-contact declaration or test records, component scope, production reference and any use or cleaning limits that apply to the complete bottle and closure."},
  {question:"How should a recycled-content claim be written for a product listing?",answer:"Use only the percentage, material name and scope that the supplier has documented for the exact product. Do not turn a general recycled-material statement into a certification or safety claim."}
 ],
 "water-bottle-dimension-tolerance-sheet-wholesale":[
  {question:"Why is a capacity number not enough to confirm bottle fit?",answer:"Capacity describes nominal volume, not the bottle's height, base diameter, shoulder shape, neck or cap clearance. A buyer should compare the complete dimensional record with the target shelf, bag, holder or carton."},
  {question:"Which dimensions should a wholesale tolerance sheet include?",answer:"List the measurement point, nominal value, permitted tolerance, unit and measurement method for height, body or base diameter, neck and closure interfaces, plus any feature that affects packaging or use."},
  {question:"Is a supplier's nominal measurement enough for approval?",answer:"No. Measure the production-representative sample and confirm the supplier's method. Keep the signed drawing or sheet with the approved SKU so future reorders can be compared consistently."},
  {question:"How does a tolerance sheet help with repeat orders?",answer:"It gives purchasing, quality and receiving teams one agreed reference. Record any approved change separately rather than silently replacing the old dimension or treating a similar-looking bottle as identical."}
 ],
 "wholesale-water-bottle-cap-opening-force-checklist":[
  {question:"How should a buyer compare bottle cap opening force?",answer:"Use the complete cap, seal and bottle assembly, define one repeatable test method, and record the sample configuration, test conditions and results. Do not compare loose caps or photos as if they were the finished product."},
  {question:"Can the cap type alone predict opening force?",answer:"No. Thread fit, gasket compression, valve or hinge design, surface finish and the assembled bottle can all affect handling. Approve the exact closure configuration offered for production."},
  {question:"What should a supplier include in the cap test record?",answer:"The exact SKU and closure parts, test method, sample identification, test conditions, result record and any acceptance range agreed for the intended users and market."},
  {question:"Can one cap sample prove every production lot?",answer:"No. Keep the approved reference and define receiving or lot checks for repeat orders, especially after a material, mold, gasket or closure change."}
 ],
 "wholesale-water-bottle-handle-strap-test":[
  {question:"Can a bottle handle or strap be assumed to carry the full bottle?",answer:"No. The attachment, handle, strap, cap and bottle body form one assembly. Test the offered configuration with the intended filled condition and record the result before making a carrying claim."},
  {question:"What should a wholesale handle test cover?",answer:"Check attachment points, stitching or molded features, grip, interference with the lid, repeated handling and the condition after testing. Use the same parts and decoration as the production sample."},
  {question:"Does bottle material alone determine strap durability?",answer:"No. Durability also depends on the attachment geometry, strap material, hardware, load path and use conditions. Request evidence for the complete assembly rather than relying on the body resin name."},
  {question:"What belongs in the sample approval record?",answer:"Record the exact model, handle or strap parts, filled condition, test method, observed result, artwork or color variant and any care or use limit that must follow the shipment."}
 ]
};
const BOILERPLATE_SLUGS = [
 "construction-site-crew-water-bottles-bulk-procurement",
 "bicycle-shop-water-bottle-cage-fit-wholesale-buying",
 "university-bookstore-custom-water-bottles-wholesale",
 "workplace-refill-station-reusable-bottle-bulk-sourcing"
];
const BOILERPLATE_TAIL = "Assign one accountable buyer to verify the exact evidence and record the approval before moving to the next purchasing stage. Confirm all performance or material claims against the actual assembled sample, and maintain the approved purchase specification for the destination market.";
const ENGLISH_OLD = [
 ["Segment cycling retail customers before ordering","Buyer roster or demand forecast","Approve quantity"],
 ["Test actual bicycle cage fit and frame clearance","Signed assembled bottle sample","Approve configuration"],
 ["Check closure handling and complete sample parts","Authorized art and variant plan","Approve artwork"],
 ["Plan store logos, colors and shelf barcode labels","Written care and component rules","Approve procedure"],
 ["Compare shelf margin and seasonal assortment risks","Equivalent landed-cost quote","Approve commercial terms"],
 ["Inspect wholesale cartons and test retail labeling","Receiving checks and carton record","Approve receipt"]
];
const ENGLISH_NEW = [
 ["Segment cycling retail customers before ordering","Buyer roster or demand forecast","Approve quantity"],
 ["Test actual bicycle cage fit and frame clearance","Signed assembled bottle sample","Approve configuration"],
 ["Check closure handling and complete sample parts","Complete cap, seal and removable-part sample review","Approve closure and care instructions"],
 ["Plan store logos, colors and shelf barcode labels","Approved artwork, color split and barcode layout","Approve artwork and label set"],
 ["Compare shelf margin and seasonal assortment risks","Equivalent landed-cost quote","Approve commercial terms"],
 ["Inspect wholesale cartons and test retail labeling","Receiving checks and carton record","Approve receipt"]
];
const LOCALIZED = {
 es: {
  oldHead:["Planificar la demanda y la distribución","Revisar la muestra completa en el entorno real","Aprobar los logotipos y las variantes"],
  oldRows:[["Planificar la demanda y la distribución","Revisar la muestra completa en el entorno real","Aprobar los logotipos y las variantes"],["Revisar la muestra completa en el entorno real","Aprobar los logotipos y las variantes","Definir higiene, piezas y responsabilidades"],["Aprobar los logotipos y las variantes","Definir higiene, piezas y responsabilidades","Comparar los costes entregados"],["Definir higiene, piezas y responsabilidades","Comparar los costes entregados","Verificar el embalaje y la recepción"],["Comparar los costes entregados","Verificar el embalaje y la recepción","Guardar el registro de reposición"],["Verificar el embalaje y la recepción","Guardar el registro de reposición","Planificar la demanda y la distribución"]],
  head:["Etapa","Evidencia requerida","Aprobación"],
  rows:[["Segmentar a los clientes ciclistas antes de pedir","Registro de compradores o previsión de demanda","Aprobar cantidad"],["Probar el ajuste en el portabidón y el espacio del cuadro","Muestra completa ensamblada y firmada","Aprobar configuración"],["Comprobar el cierre y todas las piezas de la muestra","Revisión de tapa, junta y piezas desmontables","Aprobar cierre e instrucciones de cuidado"],["Planificar logotipos, colores y códigos de barras del estante","Diseño aprobado, reparto de colores y formato de código de barras","Aprobar diseño y etiquetado"],["Comparar el margen del estante y el riesgo estacional del surtido","Cotización del coste total entregado","Aprobar condiciones comerciales"],["Inspeccionar las cajas al por mayor y el etiquetado minorista","Control de recepción y registro de cajas","Aprobar recepción"]]
 },
 pt: {
  oldHead:["Definir a demanda e a distribuição","Testar a amostra completa em uso real","Aprovar marca e variantes"],
  oldRows:[["Definir a demanda e a distribuição","Testar a amostra completa em uso real","Aprovar marca e variantes"],["Testar a amostra completa em uso real","Aprovar marca e variantes","Definir limpeza, peças e responsabilidades"],["Aprovar marca e variantes","Definir limpeza, peças e responsabilidades","Comparar o custo total entregue"],["Definir limpeza, peças e responsabilidades","Comparar o custo total entregue","Inspecionar caixas e recebimento"],["Comparar o custo total entregue","Inspecionar caixas e recebimento","Documentar o pedido seguinte"],["Inspecionar caixas e recebimento","Documentar o pedido seguinte","Definir a demanda e a distribuição"]],
  head:["Etapa","Evidência necessária","Aprovação"],
  rows:[["Segmentar clientes de ciclismo antes do pedido","Lista de compradores ou previsão de demanda","Aprovar quantidade"],["Testar o encaixe no suporte e a folga no quadro","Amostra completa montada e assinada","Aprovar configuração"],["Verificar o fechamento e todas as peças da amostra","Revisão da tampa, vedação e peças removíveis","Aprovar fechamento e instruções de cuidado"],["Planejar logotipos, cores e códigos de barras da prateleira","Arte aprovada, divisão de cores e layout do código de barras","Aprovar arte e etiquetagem"],["Comparar margem de prateleira e riscos sazonais do mix","Cotação do custo total entregue","Aprovar condições comerciais"],["Inspecionar caixas de atacado e a etiquetagem para varejo","Controle de recebimento e registro da caixa","Aprovar recebimento"]]
 },
 ru: {
  oldHead:["Рассчитать спрос и распределение","Проверить полный образец на месте","Согласовать брендирование и варианты"],
  oldRows:[["Рассчитать спрос и распределение","Проверить полный образец на месте","Согласовать брендирование и варианты"],["Проверить полный образец на месте","Согласовать брендирование и варианты","Определить уход и заменяемые детали"],["Согласовать брендирование и варианты","Определить уход и заменяемые детали","Сравнить полную стоимость поставки"],["Определить уход и заменяемые детали","Сравнить полную стоимость поставки","Проверить маркировку и приемку"],["Сравнить полную стоимость поставки","Проверить маркировку и приемку","Сохранить данные для повторной закупки"],["Проверить маркировку и приемку","Сохранить данные для повторной закупки","Рассчитать спрос и распределение"]],
  head:["Этап","Требуемое подтверждение","Согласование"],
  rows:[["Сегментировать покупателей велосипедных магазинов до заказа","Список покупателей или прогноз спроса","Согласовать количество"],["Проверить посадку в держателе и зазор у рамы","Подписанный полный собранный образец","Согласовать конфигурацию"],["Проверить крышку и все детали образца","Проверка крышки, уплотнителя и съемных деталей","Согласовать закрытие и инструкции по уходу"],["Спланировать логотипы, цвета и штрихкоды на полке","Утвержденный макет, распределение цветов и формат штрихкода","Согласовать макет и маркировку"],["Сравнить полочную маржу и сезонные риски ассортимента","Расчет полной стоимости поставки","Согласовать коммерческие условия"],["Проверить оптовые коробки и розничную маркировку","Приемочный контроль и запись по коробам","Согласовать приемку"]]
 },
 tr: {
  oldHead:["Talebi ve dağıtımı planlayın","Gerçek ortamda tam numuneyi kontrol edin","Marka izinleri ve varyantları onaylayın"],
  oldRows:[["Talebi ve dağıtımı planlayın","Gerçek ortamda tam numuneyi kontrol edin","Marka izinleri ve varyantları onaylayın"],["Gerçek ortamda tam numuneyi kontrol edin","Marka izinleri ve varyantları onaylayın","Temizlik ve yedek parça sorumluluğunu belirleyin"],["Marka izinleri ve varyantları onaylayın","Temizlik ve yedek parça sorumluluğunu belirleyin","Toplam teslim maliyetini karşılaştırın"],["Temizlik ve yedek parça sorumluluğunu belirleyin","Toplam teslim maliyetini karşılaştırın","Kolileri ve teslimatı doğrulayın"],["Toplam teslim maliyetini karşılaştırın","Kolileri ve teslimatı doğrulayın","Yeniden sipariş kayıtlarını saklayın"],["Kolileri ve teslimatı doğrulayın","Yeniden sipariş kayıtlarını saklayın","Talebi ve dağıtımı planlayın"]],
  head:["Aşama","Gerekli kanıt","Onay"],
  rows:[["Bisiklet mağazası müşterilerini siparişten önce segmentlere ayırın","Alıcı listesi veya talep tahmini","Miktarı onaylayın"],["Şişenin kafese oturuşunu ve kadro boşluğunu test edin","İmzalı, monte edilmiş tam numune","Konfigürasyonu onaylayın"],["Kapağın kapanmasını ve numunenin tüm parçalarını kontrol edin","Kapak, conta ve çıkarılabilir parçaların incelemesi","Kapanış ve bakım talimatlarını onaylayın"],["Mağaza logolarını, renklerini ve raf barkodlarını planlayın","Onaylı tasarım, renk dağılımı ve barkod düzeni","Tasarım ve etiketlemeyi onaylayın"],["Raf marjını ve sezonluk ürün karması risklerini karşılaştırın","Teslim edilmiş toplam maliyet teklifi","Ticari koşulları onaylayın"],["Toptan kolileri ve perakende etiketlerini inceleyin","Teslim alma kontrolü ve koli kaydı","Teslim almayı onaylayın"]]
 }
};

const sameRows=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const DAILY_PRIMARY_SOURCE_REPAIRS = {"how-should-buyers-compare-large-capacity-water-bottle-sizes-for-wholesale-orders":{"es":[["https://xuyibottles.com/collections/large-capacity-water-jugs/","https://asq.org/quality-resources/check-sheet"],["https://xuyibottles.com/features/large-capacity/","https://www.fefco.org/technical-information/fefco-code"],["https://www.astm.org/d4169-23.html","https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material"],["Colección XUYI de botellas de gran capacidad ↗","Hoja de verificación ASQ para inspección estructurada ↗"],["Página de capacidades de XUYI ↗","Código FEFCO para especificaciones de embalaje corrugado ↗"],["Marco de rendimiento de embalajes de distribución ASTM D4169 ↗","FDA de EE. UU.: estado regulatorio de componentes en contacto con alimentos ↗"]],"pt":[["https://xuyibottles.com/collections/large-capacity-water-jugs/","https://asq.org/quality-resources/check-sheet"],["https://xuyibottles.com/features/large-capacity/","https://www.fefco.org/technical-information/fefco-code"],["https://www.astm.org/d4169-23.html","https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material"],["Coleção XUYI de garrafas de grande capacidade ↗","Folha de verificação da ASQ para inspeção estruturada ↗"],["Página de capacidades da XUYI ↗","Código FEFCO para especificações de embalagens de papelão ondulado ↗"],["Quadro de desempenho de embalagens de distribuição ASTM D4169 ↗","FDA dos EUA: status regulatório de componentes em contacto com alimentos ↗"]],"ru":[["https://xuyibottles.com/collections/large-capacity-water-jugs/","https://asq.org/quality-resources/check-sheet"],["https://xuyibottles.com/features/large-capacity/","https://www.fefco.org/technical-information/fefco-code"],["https://www.astm.org/d4169-23.html","https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material"],["Коллекция XUYI больших бутылок ↗","Контрольный лист ASQ для структурированной проверки ↗"],["Страница объёмов XUYI ↗","Код FEFCO для спецификаций гофроупаковки ↗"],["Рамка характеристик транспортной упаковки ASTM D4169 ↗","FDA США: регуляторный статус компонентов, контактирующих с пищей ↗"]],"tr":[["https://xuyibottles.com/collections/large-capacity-water-jugs/","https://asq.org/quality-resources/check-sheet"],["https://xuyibottles.com/features/large-capacity/","https://www.fefco.org/technical-information/fefco-code"],["https://www.astm.org/d4169-23.html","https://www.fda.gov/food/packaging-food-contact-substances-fcs/determining-regulatory-status-components-food-contact-material"],["XUYI büyük kapasiteli şişe koleksiyonu ↗","Yapılandırılmış denetim için ASQ kontrol listesi ↗"],["XUYI kapasite bilgileri sayfası ↗","Oluklu ambalaj spesifikasyonları için FEFCO kodu ↗"],["ASTM D4169 dağıtım ambalajı performans çerçevesi ↗","ABD FDA: gıda ile temas eden bileşenlerin mevzuat durumu ↗"]]},"what-should-buyers-check-before-ordering-wholesale-plastic-spray-water-bottles":{"es":[["https://xuyibottles.com/collections/spray-water-bottles/","https://www.fda.gov/food/packaging-food-contact-substances-fcs/food-types-conditions-use-food-contact-substances"],["https://xuyibottles.com/manufacturing/","https://asq.org/quality-resources/mistake-proofing"],["https://www.astm.org/d4169-23.html","https://www.fefco.org/technical-information/fefco-code"],["Fuente de catálogo ↗","FDA: condiciones de uso para contacto con alimentos ↗"],["Referencia de fabricación ↗","ASQ: poka-yoke para controles de inspección ↗"],["Marco de embalaje ↗","Código FEFCO para especificaciones de embalaje corrugado ↗"]],"pt":[["https://xuyibottles.com/collections/spray-water-bottles/","https://www.fda.gov/food/packaging-food-contact-substances-fcs/food-types-conditions-use-food-contact-substances"],["https://xuyibottles.com/manufacturing/","https://asq.org/quality-resources/mistake-proofing"],["https://www.astm.org/d4169-23.html","https://www.fefco.org/technical-information/fefco-code"],["Fonte de catálogo ↗","FDA: condições de uso para contacto com alimentos ↗"],["Referência de fabrico ↗","ASQ: poka-yoke para controles de inspeção ↗"],["Quadro de embalagem ↗","Código FEFCO para especificações de embalagens de papelão ondulado ↗"]],"ru":[["https://xuyibottles.com/collections/spray-water-bottles/","https://www.fda.gov/food/packaging-food-contact-substances-fcs/food-types-conditions-use-food-contact-substances"],["https://xuyibottles.com/manufacturing/","https://asq.org/quality-resources/mistake-proofing"],["https://www.astm.org/d4169-23.html","https://www.fefco.org/technical-information/fefco-code"],["Источник каталога ↗","FDA: условия использования материалов в контакте с пищей ↗"],["Справочник производства ↗","ASQ: защита от ошибок в контроле инспекции ↗"],["Рамка упаковки ↗","Код FEFCO для спецификаций гофроупаковки ↗"]],"tr":[["https://xuyibottles.com/collections/spray-water-bottles/","https://www.fda.gov/food/packaging-food-contact-substances-fcs/food-types-conditions-use-food-contact-substances"],["https://xuyibottles.com/manufacturing/","https://asq.org/quality-resources/mistake-proofing"],["https://www.astm.org/d4169-23.html","https://www.fefco.org/technical-information/fefco-code"],["Katalog kaynağı ↗","FDA: gıda temaslı kullanım koşulları ↗"],["Üretim referansı ↗","ASQ: denetim kontrollerinde hata önleme ↗"],["Ambalaj çerçevesi ↗","Oluklu ambalaj spesifikasyonları için FEFCO kodu ↗"]]},"how-should-buyers-compare-custom-plastic-water-bottle-quotes-before-an-oem-order":{"es":[["https://xuyibottles.com/capabilities/","https://www.iso.org/cms/live/live/en/sites/isoorg/contents/data/standard/08/54/85464.html"],["https://www.bluegreendrinkware.com/www-bluegreendrinkware-com-blog-oem-odm-custom-drinkware-manufacturing-checklist","https://asq.org/quality-resources/check-sheet"],["https://www.everichhydro.com/water-bottle-sample-approval-checklist/","https://support.gs1.org/support/solutions/articles/43000734414"],["Fuente de capacidades ↗","ISO 2859-1: esquemas de muestreo por límite de calidad aceptable ↗"],["Lista de fabricación B2B ↗","Hoja de verificación ASQ para inspección estructurada ↗"],["Checklist de aprobación de muestras ↗","Orientación GS1 para datos e identificación de productos ↗"]],"pt":[["https://xuyibottles.com/capabilities/","https://www.iso.org/cms/live/live/en/sites/isoorg/contents/data/standard/08/54/85464.html"],["https://www.bluegreendrinkware.com/www-bluegreendrinkware-com-blog-oem-odm-custom-drinkware-manufacturing-checklist","https://asq.org/quality-resources/check-sheet"],["https://www.everichhydro.com/water-bottle-sample-approval-checklist/","https://support.gs1.org/support/solutions/articles/43000734414"],["Fonte de capacidades ↗","ISO 2859-1: planos de amostragem por limite de qualidade aceitável ↗"],["Checklist de fabrico B2B ↗","Folha de verificação da ASQ para inspeção estruturada ↗"],["Checklist de aprovação de amostras ↗","Orientação GS1 para dados e identificação de produtos ↗"]],"ru":[["https://xuyibottles.com/capabilities/","https://www.iso.org/cms/live/live/en/sites/isoorg/contents/data/standard/08/54/85464.html"],["https://www.bluegreendrinkware.com/www-bluegreendrinkware-com-blog-oem-odm-custom-drinkware-manufacturing-checklist","https://asq.org/quality-resources/check-sheet"],["https://www.everichhydro.com/water-bottle-sample-approval-checklist/","https://support.gs1.org/support/solutions/articles/43000734414"],["Источник возможностей ↗","ISO 2859-1: планы выборочного контроля по пределу приемлемого качества ↗"],["B2B-проверка производства ↗","Контрольный лист ASQ для структурированной проверки ↗"],["Проверка утверждения образца ↗","Рекомендации GS1 по данным и идентификации товара ↗"]],"tr":[["https://xuyibottles.com/capabilities/","https://www.iso.org/cms/live/live/en/sites/isoorg/contents/data/standard/08/54/85464.html"],["https://www.bluegreendrinkware.com/www-bluegreendrinkware-com-blog-oem-odm-custom-drinkware-manufacturing-checklist","https://asq.org/quality-resources/check-sheet"],["https://www.everichhydro.com/water-bottle-sample-approval-checklist/","https://support.gs1.org/support/solutions/articles/43000734414"],["Yetenek kaynağı ↗","Kabul edilebilir kalite sınırına göre ISO 2859-1 örnekleme planları ↗"],["B2B üretim kontrolü ↗","Yapılandırılmış denetim için ASQ kontrol listesi ↗"],["Numune onay kontrolü ↗","Ürün verileri ve tanımlama için GS1 rehberi ↗"]]}};
function repairDailyPrimarySources(content,locale,resource){
 const slug=resource?.startsWith("page:/blog/")?resource.slice("page:/blog/".length,-1):"";
 const pairs=DAILY_PRIMARY_SOURCE_REPAIRS[slug]?.[locale];
 if(!pairs)return {content,state:"not-targeted"};
 let serialized=JSON.stringify(content),changed=false;
 for(const [oldValue,newValue] of pairs){
  if(serialized.includes(oldValue)){serialized=serialized.split(oldValue).join(newValue);changed=true;}
  else if(!serialized.includes(newValue))throw Error("Reviewed primary-source guard mismatch: "+slug+" "+locale+" missing source marker");
 }
 return {content:JSON.parse(serialized),state:changed?"changed":"already-correct"};
}
const DAILY_OEM_REQUOTE_LOCALIZED = {"es":{"oldTitle":"¿Cómo deben comparar los compradores cotizaciones de botellas plásticas personalizadas antes de un pedido OEM?","newTitle":"¿Qué cambios obligan a volver a cotizar una botella plástica personalizada?","oldDesc":"Guía B2B para normalizar modelo, componentes, color, logo, embalaje, cantidades y supuestos antes de comparar cotizaciones OEM.","newDesc":"Guía B2B para decidir cuándo una muestra, componente, arte, embalaje o mercado cambiado exige una nueva cotización OEM y un nuevo control de versión.","oldIntro":"Compare filas con el mismo alcance físico y comercial: una cotización barata no es comparable si omite cap, decoración, caja o destino.","newIntro":"Una cotización ya comparable no queda aprobada para siempre: si cambia la muestra, el componente, el arte, el embalaje o el mercado, vuelva a cotizar solo el alcance afectado y conserve la revisión anterior.","oldHeads":["Pida filas comparables antes de hablar de precio","Fije la configuración y la variante","Separe decoración, color y prueba de arte","Incluya embalaje y base de cantidad","Declare supuestos comerciales","Use la muestra para verificar la cotización","Libere la oferta comparable y la reposición"],"newHeads":["Congele la cotización aprobada antes de cambiar nada","Clasifique el cambio antes de pedir precio","Vuelva a cotizar componentes a nivel de SKU","Separe cambios de arte, color y decoración","Revise embalaje, cantidad y destino","Use la muestra aprobada como puerta de control","Registre la nueva oferta como una revisión"],"paras":["Congele la fila realmente revisada: modelo, variante, capacidad en ml, cierre, accesorios, decoración, base de embalaje, destino y revisión de la muestra. La siguiente cotización debe responder a un cambio concreto. Si cambia un campo, nómbrelo y conserve la fila anterior junto a la nueva.","Clasifique el cambio antes de pedir un nuevo importe. Un cambio de cuerpo o cierre afecta la configuración; la posición del logotipo o el proceso de color afecta la decoración; el cartón o las unidades por caja afectan el embalaje; otro destino cambia el alcance comercial. Separe cada cambio y deje claro qué permanece congelado.","Cuando cambien tapa, junta, asa, accesorio o cuerpo, compare el SKU y la variante exactos. Registre la pieza anterior, la propuesta nueva, el motivo y la muestra o plano que la respalda. Una pieza nueva puede cambiar el ajuste, el manejo o el embalaje.","Trate arte, color y decoración como entradas separadas. Registre método, posición, revisión del arte, estado de la prueba, referencia de color y cualquier herramienta confirmada. Pida que la oferta indique qué incluye y qué excluye.","Revise embalaje, base de cantidad y destino aunque la botella no cambie. Unidad, embalaje interior, caja, marcas, peso, moneda, condición de entrega y destino forman parte del alcance comercial. No transfiera supuestos entre variantes.","Use la muestra representativa de producción como control de cambio. Compare cuerpo, cierre, color, decoración, instrucciones y presentación embalada; registre modelo, revisión y pendientes. La muestra no prueba por sí sola el cartón ni las condiciones de entrega. Si cambia la muestra física, abra una nueva revisión.","Guarde la nueva oferta junto a la anterior con número de revisión, fecha, campos cambiados, muestra, responsable y decisión. Sustituya la anterior solo después de aprobar el nuevo alcance y vuelva a abrir la comprobación si cambia otra condición."]},"pt":{"oldTitle":"Como devem os compradores comparar cotações de garrafas plásticas personalizadas antes de um pedido OEM?","newTitle":"Que mudanças exigem uma nova cotação para uma garrafa plástica personalizada?","oldDesc":"Guia B2B para normalizar modelo, componentes, cor, logo, embalagem, quantidade e pressupostos antes de comparar propostas OEM.","newDesc":"Guia B2B para decidir quando uma amostra, componente, arte, embalagem ou mercado alterado exige nova cotação OEM e novo controlo de versão.","oldIntro":"Compare linhas com o mesmo âmbito físico e comercial: uma proposta barata não é comparável se omitir tampa, decoração, caixa ou destino.","newIntro":"Uma cotação já comparável não fica aprovada para sempre: se mudar a amostra, o componente, a arte, a embalagem ou o mercado, peça nova cotação apenas para o âmbito afetado e preserve a revisão anterior.","oldHeads":["Peça linhas comparáveis antes do preço","Fixe a configuração e a variante","Separe decoração, cor e prova","Inclua embalagem e base de quantidade","Declare pressupostos comerciais","Use a amostra para conferir a proposta","Liberte a proposta e a reposição"],"newHeads":["Congele a cotação aprovada antes de mudar qualquer coisa","Classifique a mudança antes de pedir preço","Volte a cotar alterações de componentes por SKU","Separe mudanças de arte, cor e decoração","Reveja embalagem, quantidade e destino","Use a amostra aprovada como porta de controlo","Registe a nova proposta como uma revisão"],"paras":["Congele a linha revista: modelo, variante, capacidade em ml, fecho, acessórios, decoração, base da embalagem, destino e revisão da amostra. A cotação seguinte deve responder a uma mudança concreta. Se um campo mudou, nomeie-o e mantenha a linha anterior ao lado da nova.","Classifique a mudança antes de pedir um novo valor. Corpo ou fecho afetam a configuração; posição do logótipo ou processo de cor afetam a decoração; caixa ou unidades por caixa afetam a embalagem; outro destino muda o âmbito comercial. Separe cada alteração e diga o que fica congelado.","Se mudar tampa, vedante, asa, acessório ou corpo, compare o SKU e a variante exatos. Registe a peça anterior, a proposta, o motivo e a amostra ou desenho. Uma peça nova pode alterar encaixe, manuseio ou embalagem.","Trate arte, cor e decoração como entradas separadas. Registe método, posição, revisão da arte, estado da prova, cor e preparação ou ferramenta confirmada. Peça que a proposta indique o que inclui e exclui.","Reveja embalagem, quantidade e destino mesmo que a garrafa não mude. Unidade, embalagem interior, caixa, marcas, peso, moeda, condição de entrega e destino formam o âmbito comercial. Não copie pressupostos entre variantes.","Use a amostra representativa de produção como controlo de mudança. Compare corpo, fecho, cor, decoração, instruções e apresentação; registe modelo, revisão e pendências. A amostra não prova sozinha a caixa nem as condições de entrega. Se a amostra mudar, abra uma nova revisão.","Guarde a nova proposta junto da anterior com número de revisão, data, campos alterados, amostra, responsável e decisão. Substitua a anterior só depois de aprovar o novo âmbito e reabra a verificação se outra condição mudar."]},"ru":{"oldTitle":"Как сравнить предложения на кастомные пластиковые бутылки до OEM-заказа?","newTitle":"Какие изменения требуют нового расчёта для кастомной пластиковой бутылки?","oldDesc":"B2B-руководство по сопоставлению модели, компонентов, цвета, логотипа, упаковки, количества и условий OEM-предложений.","newDesc":"B2B-руководство о том, когда изменение образца, детали, макета, упаковки или рынка требует нового OEM-расчёта и новой версии записи.","oldIntro":"Сравнивайте одинаковый физический и коммерческий объём: низкая цена не сопоставима, если не включает крышку, декор, короб или рынок.","newIntro":"Даже сопоставимое предложение не утверждается навсегда: при изменении образца, детали, макета, упаковки или рынка пересчитайте только затронутый объём и сохраните предыдущую версию.","oldHeads":["Попросите одинаковые строки до обсуждения цены","Зафиксируйте конфигурацию и вариант","Разделите декор, цвет и проверку макета","Включите упаковку и основу количества","Ясно опишите коммерческие условия","Сверьте предложение с образцом","Выпустите сопоставимое предложение"],"newHeads":["Зафиксируйте утверждённое предложение до изменений","Классифицируйте изменение до запроса цены","Пересчитайте изменение детали на уровне SKU","Отдельно проверьте макет, цвет и декор","Повторно проверьте упаковку, количество и рынок","Используйте утверждённый образец как контрольную точку","Запишите новый расчёт как новую версию"],"paras":["Зафиксируйте проверенную строку: модель, вариант, объём в мл, крышку, аксессуары, декор, основу упаковки, рынок и версию утверждённого образца. Следующий расчёт должен отвечать на изменение. Если изменилось одно поле, назовите его и сохраните прежнюю строку рядом.","Классифицируйте изменение до запроса новой цены. Изменение корпуса или крышки относится к конфигурации; логотип или процесс цвета — к декору; короб и количество в коробе — к упаковке; другой рынок меняет коммерческий объём. Укажите, что остаётся неизменным.","Если меняются крышка, прокладка, ручка, аксессуар или корпус, сравнивайте точный SKU и вариант. Запишите прежнюю деталь, новую деталь, причину и образец или чертёж. Новая деталь может изменить посадку, использование или упаковку.","Рассматривайте макет, цвет и декор как отдельные входные данные. Запишите метод, позицию, версию макета, статус пробы, цвет и подтверждённую оснастку. Попросите указать, что новая цена включает и исключает.","Повторно проверьте упаковку, количество и рынок, даже если бутылка не менялась. Единичная и внутренняя упаковка, короб, маркировка, вес, валюта и условия поставки меняют коммерческий объём. Не переносите допущение между вариантами.","Используйте образец, близкий к производственному, как контроль изменения. Сопоставьте корпус, крышку, цвет, декор, инструкции и упакованный вид; запишите модель, версию и открытые вопросы. Образец сам не доказывает короб или условия поставки. При изменении образца создайте новую версию.","Сохраните новый расчёт рядом с прежним, указав версию, дату, изменённые поля, образец, ответственного и решение. Старый расчёт заменяйте только после утверждения нового объёма и вновь открывайте проверку при следующем изменении."]},"tr":{"oldTitle":"Alıcılar OEM siparişinden önce özel plastik şişe tekliflerini nasıl karşılaştırmalı?","newTitle":"Özel plastik şişede hangi değişiklikler yeniden teklif gerektirir?","oldDesc":"OEM tekliflerini karşılaştırmadan önce model, parça, renk, logo, ambalaj, miktar ve varsayımları eşitleyen B2B rehberi.","newDesc":"Numune, parça, artwork, ambalaj veya pazar değiştiğinde yeni OEM teklifi ve yeni sürüm kaydı gerekip gerekmediğini açıklayan B2B rehberi.","oldIntro":"Aynı fiziksel ve ticari kapsamı karşılaştırın: kapak, dekorasyon, koli veya hedef pazar eksikse düşük fiyat eşdeğer değildir.","newIntro":"Karşılaştırılabilir bir teklif sonsuza kadar onaylı sayılmaz: numune, parça, artwork, ambalaj veya pazar değişirse yalnızca etkilenen kapsamı yeniden fiyatlayın ve önceki sürümü koruyun.","oldHeads":["Fiyattan önce karşılaştırılabilir satır isteyin","Yapı ve varyantı kilitleyin","Dekorasyon, renk ve prova kapsamını ayırın","Ambalaj ve miktar temelini ekleyin","Ticari varsayımları açık yazın","Teklifi numuneyle doğrulayın","Teklifi ve yeniden siparişi serbest bırakın"],"newHeads":["Değişiklikten önce onaylı teklifi dondurun","Fiyat istemeden önce değişikliği sınıflandırın","Parça değişikliğini SKU düzeyinde yeniden fiyatlayın","Artwork, renk ve dekorasyon değişikliklerini ayırın","Ambalaj, miktar ve hedef pazarı yeniden kontrol edin","Onaylı numuneyi değişiklik kontrolü olarak kullanın","Yeni teklifi yeni bir sürüm olarak kaydedin"],"paras":["Gerçekten incelenen satırı dondurun: model, varyant, ml kapasitesi, kapak, aksesuar, dekorasyon, ambalaj temeli, hedef pazar ve numune sürümü. Sonraki teklif yeni bir değişikliğe cevap vermeli. Tek alan değiştiyse onu adlandırın ve eski satırı yeni satırın yanında saklayın.","Yeni fiyat istemeden önce değişikliği sınıflandırın. Gövde veya kapak değişimi yapıyı; logo konumu veya renk süreci dekorasyonu; koli veya koli içi adet ambalajı; farklı pazar ticari kapsamı değiştirir. Her değişikliği ayrı yazın ve sabit kalanları belirtin.","Kapak, conta, sap, aksesuar veya gövde değiştiğinde tam SKU ve varyantı karşılaştırın. Eski parçayı, önerilen parçayı, nedeni ve numune veya çizimi kaydedin. Yeni parça uyumu, kullanımı veya ambalajı değiştirebilir.","Artwork, renk ve dekorasyonu teklif girdileri olarak ayrı tutun. Yöntem, konum, artwork sürümü, prova durumu, renk referansı ve doğrulanmış araç kalemini kaydedin. Yeni teklifin neyi içerdiğini yazmasını isteyin.","Şişe değişmese bile ambalajı, miktar temelini ve hedef pazarı yeniden kontrol edin. Birim ve iç ambalaj, koli, koli işareti, ağırlık, para birimi, teslim koşulu ve pazar kapsamı değiştirir. Koli varsayımını başka varyanta aktarmayın.","Üretimi temsil eden onaylı numuneyi değişiklik kontrolü olarak kullanın. Gövdeyi, kapağı, rengi, dekorasyonu, talimatı ve paketlenmiş görünümü karşılaştırın; model, numune sürümü ve açık noktaları yazın. Numune tek başına koli veya teslim şartını kanıtlamaz. Fiziksel numune değişirse yeni bir sürüm açın.","Yeni teklifi eski teklifin yanında sürüm, tarih, değişen alanlar, numune referansı, sorumlu ve kararla saklayın. Yeni kapsam onaylanana kadar eski teklifi temel kabul edin; başka bir alan değişirse yeniden kontrol açın."]}};

function dailyOemRequoteTranslation(content,locale,resource){
 const plan=DAILY_OEM_REQUOTE_LOCALIZED[locale];
 if(!plan||resource!=="page:/blog/how-should-buyers-compare-custom-plastic-water-bottle-quotes-before-an-oem-order/")return {content,state:"not-targeted"};
 const html=String(content?.mainHtml||"");
 const paragraphsReady=plan.paras.every((paragraph,index)=>sectionParagraph(html,index)===paragraph);
 const sectionFive=(html.match(/<section\b[^>]*id=["']article-section-5["'][\s\S]*?<\/section>/i)||[])[0]||"";
 const productReady=locale==="en"||sectionFive.includes('href="/'+locale+'/products/cp03001/"')||sectionFive.includes("href='/"+locale+"/products/cp03001/'");
 const ready=content?.title===plan.newTitle&&content?.description===plan.newDesc&&plan.newHeads.every(x=>html.includes(x))&&paragraphsReady&&productReady;
 if(ready)return {content,state:"already-correct"};
 // The historical localized migration is complete in production. A title/head
 // match is not permission to replace a buyer's edited paragraph.
 return {content,changed:false,state:"skipped-owner-edited"};
}

function normalizedVisible(value){
 return decode(value).replace(/[\s.!?。！？:：]+/g," ").trim().toLowerCase();
}

function repairDuplicateEvidenceHeading(content,resource){
 const resourcePath=String(resource||"").replace(/^page:/,"");
 const slug=(resourcePath.match(/^(?:\/(?:es|pt|ru|tr))?\/blog\/([^/]+)\/?$/)||[])[1]||"";
 if(!DAILY_20261229_EVIDENCE_SLUGS.has(slug))return {content,state:"not-targeted"};
 const html=String(content?.mainHtml||"");
 const sectionMatch=html.match(/<section\b[^>]*class=["'][^"']*\bblog-evidence\b[^"']*["'][\s\S]*?<\/section>/i);
 if(!sectionMatch)throw Error("Reviewed evidence section missing: "+slug);
 const evidenceSection=sectionMatch[0];
 const eyebrowMatch=evidenceSection.match(/<span\b[^>]*class=["'][^"']*\beyebrow\b[^"']*["'][\s\S]*?>([\s\S]*?)<\/span>/i);
 const h2Match=evidenceSection.match(/<h2\b[^>]*>([\s\S]*?)<\/h2>/i);
 if(eyebrowMatch&&h2Match&&normalizedVisible(eyebrowMatch[1])===normalizedVisible(h2Match[1])){
  const start=html.indexOf(evidenceSection);
  const nextSection=evidenceSection.replace(eyebrowMatch[0],"");
  return {content:{...content,mainHtml:html.slice(0,start)+nextSection+html.slice(start+evidenceSection.length)},state:"changed"};
 }
 const re=/(<section\b[^>]*class=["'][^"']*\bblog-evidence\b[^"']*["'][\s\S]*?<h2\b[^>]*>)([\s\S]*?)(<\/h2>[\s\S]*?<p\b[^>]*>)([\s\S]*?)(<\/p>)/i;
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
const DAILY_20261230_PACKAGING_COMPONENT_REPAIRS = {
 "page:/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/|es": {
  old: "Marque cada componente temporal, sin etiqueta o sustituido en el registro de aprobación.",
  next: "Marque en el registro de aprobación cada componente temporal, sin imprimir o sin marcar, o sustituido."
 },
 "page:/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/|pt": {
  old: "Marque cada componente temporário, sem etiqueta ou substituído no registo de aprovação.",
  next: "Assinale no registo de aprovação cada componente temporário, sem impressão ou sem marcação, ou substituído."
 },
 "page:/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/|ru": {
  old: "Отметьте временные, белые или заменённые детали.",
  next: "Отметьте в записи об утверждении все временные, немаркированные или заменённые компоненты."
 },
 "page:/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/|tr": {
  old: "Geçici, beyaz veya ikame parçaları işaretleyin.",
  next: "Onay kaydında geçici, etiketi veya baskısı olmayan ya da ikame edilen her bileşeni işaretleyin."
 }
};
function daily20261230PackagingComponentPatch(content,locale,resource){
 const plan=DAILY_20261230_PACKAGING_COMPONENT_REPAIRS[String(resource||"")+"|"+String(locale||"")];
 if(!plan)return {content,state:"not-targeted"};
 const html=String(content?.mainHtml||"");
 const oldHtmlCount=html.split(plan.old).length-1;
 const nextHtmlCount=html.split(plan.next).length-1;
 const hasChecklist=Array.isArray(content?.checklist)&&content.checklist.length>2;
 const checklistValue=hasChecklist?String(content.checklist[2]||""):"";
 if(oldHtmlCount===0&&nextHtmlCount===2&&(!hasChecklist||checklistValue===plan.next))return {content,state:"already-correct"};
 if(oldHtmlCount!==2||nextHtmlCount!==0||(hasChecklist&&checklistValue!==plan.old))return {content,state:"skipped-owner-edited"};
 const nextContent={...content,mainHtml:html.split(plan.old).join(plan.next)};
 if(hasChecklist){nextContent.checklist=[...content.checklist];nextContent.checklist[2]=plan.next;}
 return {content:nextContent,state:"changed"};
};
const DAILY_20261230_META_DESCRIPTION_REPAIRS = {
 "page:/blog/what-should-buyers-confirm-about-custom-water-bottle-mold-ownership-before-tooling-costs/|ru": {
  old: "Практическое B2B-руководство для проверки поставщика, образца и доказательств до оптового заказа.",
  next: "Практический B2B-чек-лист: что проверить в объёме работ, праве собственности, хранении, образцах и переносе формы до оплаты оснастки."
 },
 "page:/blog/what-should-buyers-confirm-about-custom-water-bottle-mold-ownership-before-tooling-costs/|tr": {
  old: "OEM ve toptan siparişlerde tedarikçi, numune ve kanıtları kontrol etmek için pratik B2B rehberi.",
  next: "Özel su şişesi kalıbı için ödeme yapmadan önce kapsamı, mülkiyeti, saklamayı, numuneyi ve devir şartlarını kontrol eden B2B liste."
 },
 "page:/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/|ru": {
  old: "Практическое B2B-руководство для проверки поставщика, образца и доказательств до оптового заказа.",
  next: "Практический B2B-чек-лист для проверки бутылки, аксессуаров, макета, кода, комплектации и короба до массовой печати."
 },
 "page:/blog/what-should-buyers-verify-on-a-custom-water-bottle-packaging-sample-before-bulk-printing/|tr": {
  old: "OEM ve toptan siparişlerde tedarikçi, numune ve kanıtları kontrol etmek için pratik B2B rehberi.",
  next: "Seri baskıdan önce şişe, aksesuar, artwork, kod alanı, koli içeriği ve master koliyi kontrol eden B2B ambalaj listesi."
 }
};
function daily20261230MetaDescriptionPatch(content,locale,resource){
 const plan=DAILY_20261230_META_DESCRIPTION_REPAIRS[String(resource||"")+"|"+String(locale||"")];
 if(!plan)return {content,state:"not-targeted"};
 const current=String(content?.description||"");
 if(current===plan.next)return {content,state:"already-correct"};
 if(current!==plan.old)return {content,state:"skipped-owner-edited"};
 return {content:{...content,description:plan.next},state:"changed"};
}

function repairTranslationText(content,locale,resource){
 const metaDescription=daily20261230MetaDescriptionPatch(content,locale,resource);
 let prepared=metaDescription.content,changed=metaDescription.state==="changed";
 const packagingComponent=daily20261230PackagingComponentPatch(prepared,locale,resource);
 let skippedOwnerEdit=packagingComponent.state==="skipped-owner-edited";
 prepared=packagingComponent.content; changed=changed||packagingComponent.state==="changed";
 const sourceRepair=repairDailyPrimarySources(prepared,locale,resource);
 prepared=sourceRepair.content; changed=changed||sourceRepair.state==="changed";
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
 return {content:JSON.parse(serialized),state:changed?"changed":skippedOwnerEdit?"skipped-owner-edited":"already-correct"};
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
 const postPatches=new Map(),states={editorial:{},tables:{},buyerTables:{},faqs:{},boilerplate:{},daily20261228:{},daily20261229:{},relatedLinks:{}};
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
  const relatedLinkPatch=daily20261231RelatedPostPatch(post);
  if(relatedLinkPatch.state!=="not-targeted"){
   states.relatedLinks[slug]=relatedLinkPatch.state;
   if(relatedLinkPatch.changed){post=relatedLinkPatch.next;changed=true;}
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
   const relatedTranslationPatch=plan.localizedEditorial&&resource==="page:/blog/"+DAILY_20261231_RELATED_LINK_REPAIR.slug+"/"
    ?daily20261231RelatedTranslationPatch(prepared.mainHtml||"",locale)
    :{state:"not-targeted",changed:false,html:prepared.mainHtml||""};
   if(relatedTranslationPatch.state!=="not-targeted"){
    states.relatedLinks[resource+"|"+locale]=relatedTranslationPatch.state;
    if(relatedTranslationPatch.changed)prepared={...prepared,mainHtml:relatedTranslationPatch.html};
   }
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
 repairDuplicateEvidenceHeading,
 daily20261230MetaDescriptionPatch,
 daily20261230PackagingComponentPatch,
 repairTranslationText
};



