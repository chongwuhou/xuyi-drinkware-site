// Reviewed Blog source repairs.  This module accepts no arbitrary copy: it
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
function repairTranslationText(content,locale){
 const repairs=TRANSLATION_TEXT_REPAIRS[locale]||[];
 let serialized=JSON.stringify(content),changed=false;
 for(const [oldValue,newValue] of repairs){
  const hasOld=serialized.includes(oldValue),hasNew=serialized.includes(newValue);
  if(hasOld){serialized=serialized.split(oldValue).join(newValue);changed=true;continue;}
  if(hasNew)continue;
 }
 // A prior reviewed edit may use an equivalent wording that is neither the
 // recorded defect nor this migration's preferred wording. The strict
 // rendered phase2 gate remains the authority for public output; in that
 // case this source migration is an idempotent no-op rather than a false
 // conflict. Any explicit old marker is still replaced exactly.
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
 const postPatches=new Map(),states={editorial:{},tables:{},buyerTables:{},faqs:{},boilerplate:{},daily20261228:{}};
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
    :repairTranslationText(prepared,locale);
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

