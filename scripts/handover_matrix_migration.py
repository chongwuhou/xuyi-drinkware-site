"""One optional CMS migration for a reviewed article; never imported by the renderer."""
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
import re

SLUG = "how-can-distributors-build-a-water-bottle-supplier-handover-pack-for-repeat-orders"
ROUTE = "/blog/" + SLUG + "/"
LOCALES = ("es", "pt", "ru", "tr")
EN_NOTE = "Buyer decision criteria, not XUYI certification, published MOQ or guaranteed delivery times. Verify the exact model and market requirements."
EN_ROWS = [
    ["Identity", "Buyer SKU, supplier model and capacity", "Prevents the wrong bottle entering the quote."],
    ["Quality", "Sample, checks, results and limits", "Shows what was actually reviewed."],
    ["Packing", "Inner pack, carton, labels and count", "Supports receiving and shipment reconciliation."],
    ["Traceability", "PO, batch, date, destination and shipment", "Narrows a later question to the right goods."],
    ["Revision", "Changed field, reason, approver and date", "Shows whether a new sample gate is needed."],
]

# Public #181: fingerprints of exactly the bytes between <tbody> and </tbody>.
# These are guard conditions only, never a source of content to send to the CMS.
OLD = {
    "es":"d9c50ab7ef77e8a7d9888fb4d0c3498c01602de20cbbbd06959d8a9d7cdb8f0b",
    "pt":"7cd9127be1d5babc29e04f43ac99f1ae0f42d89b11a1182863cdc234bf8f4be3",
    "ru":"9c3f457315cf44542c04b4a55a78f25841d2a18e4468779c04d8e16edf6c8f90",
    "tr":"38f27325d7f5a4c82604e10f149b25ba7c6b03b57f8592ca0043728e1157dd42",
}
COPY = {
    "es": ([
        ["Identificación", "SKU del comprador, modelo del proveedor y capacidad", "Evita incluir la botella equivocada en la cotización."],
        ["Calidad", "Muestra, comprobaciones, resultados y límites", "Indica qué se revisó realmente."],
        ["Embalaje", "Embalaje interior, caja, etiquetas y cantidad", "Facilita cotejar la mercancía recibida con la enviada."],
        ["Trazabilidad", "Orden de compra, lote, fecha, destino y envío", "Permite identificar la mercancía a la que se refiere una consulta posterior."],
        ["Revisión", "Campo modificado, motivo, persona que aprobó el cambio y fecha", "Indica si hace falta aprobar una nueva muestra."],
    ], "Son criterios de decisión para el comprador, no una certificación de XUYI, una cantidad mínima de pedido publicada ni una garantía de plazo de entrega. Compruebe el modelo exacto y los requisitos del mercado."),
    "pt": ([
        ["Identificação", "SKU do comprador, modelo do fornecedor e capacidade", "Evita incluir a garrafa errada na cotação."],
        ["Qualidade", "Amostra, verificações, resultados e limites", "Mostra o que foi efetivamente verificado."],
        ["Embalagem", "Embalagem interna, caixa, etiquetas e quantidade", "Ajuda a conferir a mercadoria recebida com a enviada."],
        ["Rastreabilidade", "Pedido de compra, lote, data, destino e remessa", "Permite identificar a mercadoria a que se refere uma dúvida posterior."],
        ["Revisão", "Campo alterado, motivo, responsável pela aprovação e data", "Indica se é preciso aprovar uma nova amostra."],
    ], "São critérios de decisão para o comprador, não uma certificação da XUYI, uma quantidade mínima de pedido publicada nem uma garantia de prazo de entrega. Confira o modelo exato e os requisitos do mercado."),
    "ru": ([
        ["Идентификация", "Артикул покупателя (SKU), модель поставщика и объём", "Помогает не включить в коммерческое предложение другую бутылку."],
        ["Качество", "Образец, проверки, результаты и ограничения", "Показывает, что именно проверили."],
        ["Упаковка", "Внутренняя упаковка, коробка, этикетки и количество", "Помогает сверить полученный товар с отгруженным."],
        ["Прослеживаемость", "Заказ на закупку, партия, дата, пункт назначения и отгрузка", "Позволяет установить, к какому товару относится последующий вопрос."],
        ["Изменения", "Изменённое поле, причина, кто одобрил изменение и дата", "Показывает, нужно ли согласовать новый образец."],
    ], "Это критерии для принятия решения о закупке, а не сертификат XUYI, опубликованный минимальный объём заказа или гарантия срока поставки. Уточните конкретную модель и требования рынка."),
    "tr": ([
        ["Ürün kimliği", "Alıcının stok kodu (SKU), tedarikçinin modeli ve kapasite", "Yanlış şişenin fiyat teklifine girmesini önler."],
        ["Kalite", "Numune, kontroller, sonuçlar ve sınırlar", "Gerçekte nelerin incelendiğini gösterir."],
        ["Ambalaj", "İç ambalaj, koli, etiketler ve adet", "Teslim alınan ürünlerin sevk edilenlerle karşılaştırılmasını sağlar."],
        ["İzlenebilirlik", "Satın alma siparişi, parti, tarih, varış yeri ve sevkiyat", "Sonradan sorulan bir sorunun hangi ürünlerle ilgili olduğunu belirlemeyi sağlar."],
        ["Revizyon", "Değiştirilen alan, neden, onaylayan kişi ve tarih", "Yeni bir numunenin onaylanması gerekip gerekmediğini gösterir."],
    ], "Bunlar alıcının karar ölçütleridir; XUYI sertifikası, yayımlanmış bir asgari sipariş miktarı veya teslim süresi garantisi değildir. İlgili modeli ve pazarın gerekliliklerini doğrulayın."),
}

def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()

def row_markup(rows):
    return "".join('<tr><th scope="row">'+escape(a)+'</th><td>'+escape(b)+'</td><td>'+escape(c)+'</td></tr>' for a,b,c in rows)

SECTION = '<section class="blog-buyer-matrix" id="buyer-decision-table">'
TARGET = re.compile(r'<tbody>(?P<rows>[^\x00]*?)</tbody></table></div><p class="blog-buyer-matrix__note">(?P<note>[^<]*)</p>')

class MatrixStart(HTMLParser):
    """Reject matches in comments, scripts and templates, rather than reparsing/serializing owner HTML."""
    def __init__(self):
        super().__init__()
        self.inert = []
        self.hits = []
    def handle_starttag(self, tag, attrs):
        if tag in ("template","pre","code","noscript","textarea","script","style"):
            self.inert.append(tag)
        if not self.inert and tag=="section" and ("id","buyer-decision-table") in attrs:
            self.hits.append(self.get_starttag_text())
    def handle_endtag(self,tag):
        if self.inert and self.inert[-1]==tag:
            self.inert.pop()

def plan_row(route, locale, current):
    if route != ROUTE or locale not in COPY or not isinstance(current,dict):
        return "out-of-scope", None
    body=current.get("mainHtml")
    if not isinstance(body,str) or body.count(SECTION)!=1:
        return "missing-or-ambiguous-block", None
    parser=MatrixStart()
    parser.feed(body)
    parser.close()
    if parser.hits != [SECTION]:
        return "missing-or-ambiguous-block", None
    pos=body.index(SECTION)
    end=body.find("</section>",pos)
    block=body[pos:end]
    # Do not identify a literal/template example as an active owner table.
    if re.search(r"<!--|<(?:script|style|template|textarea|noscript|pre|code)\b",block,re.I):
        return "unknown-block-shape", None
    if end<0 or block.count("<section")!=1 or block.count("<tbody>")!=1 or block.count("blog-buyer-matrix__note")!=1:
        return "unknown-block-shape", None
    match=TARGET.search(block)
    if not match:
        return "unknown-block-shape", None
    rows, note=match.group("rows","note")
    new_rows,new_note=COPY[locale]
    new_rows=row_markup(new_rows)
    new_note=escape(new_note)
    if rows==new_rows and note==new_note:
        return "already-correct", None
    if digest(rows)!=OLD[locale] or note!=EN_NOTE:
        return "owner-or-unknown-content", None
    i,j=match.span("rows"); k,m=match.span("note")
    return "planned", {**current,"mainHtml":body[:pos+i]+new_rows+body[pos+j:pos+k]+new_note+body[pos+m:]}

def read_raw(request, locale, offset):
    batch=request(f"/api/admin/page-translations?raw=1&limit=1&offset={offset}").get("items")
    if not isinstance(batch,list) or len(batch)!=1:
        raise RuntimeError(f"{locale}: missing unique raw source row; stop")
    row=batch[0]
    if not isinstance(row,dict) or (row.get("route"),row.get("locale"))!=(ROUTE,locale):
        raise RuntimeError(f"{locale}: source order or identity changed; stop")
    raw=row.get("rawJson")
    if not isinstance(raw,str) or not isinstance(row.get("content"),dict) or json.loads(raw)!=row["content"]:
        raise RuntimeError(f"{locale}: raw source fingerprint unavailable or inconsistent; stop")
    return raw,row["content"]

def revision(value):
    if type(value) is not int or value<0:
        raise RuntimeError("Missing or invalid source revision; stop")
    return value

def run(request, approved_digest=None):
    snap=request("/api/build-snapshot")
    if snap.get("site")!="xuyi-drinkware-site":
        raise RuntimeError("Wrong source site; stop")
    rev=revision(snap.get("publishRevision"))
    posts=[p for p in snap["blogPosts"] if p.get("slug")==SLUG]
    if len(posts)!=1 or not isinstance(posts[0].get("buyerDecisionTable"),dict) or posts[0]["buyerDecisionTable"].get("rows")!=EN_ROWS:
        raise RuntimeError("English source matrix no longer matches reviewed five rows; stop")
    # Both existing endpoints order by locale,resource_id. The raw view filters
    # to page:%; validate identity at every offset and never accept a neighbour.
    pages=[r for r in snap["translations"] if r["resourceId"].lower().startswith("page:")]
    states={}; changes=[]; tokens=[]
    for loc in LOCALES:
        found=[(i,r) for i,r in enumerate(pages) if (r["resourceId"],r["locale"])==("page:"+ROUTE,loc)]
        if len(found)!=1:
            raise RuntimeError(f"{loc}: missing/duplicate snapshot row; stop before writes")
        i,item=found[0]; raw,cur=read_raw(request,loc,i)
        if item["content"]!=cur:
            raise RuntimeError(f"{loc}: snapshot and raw row differ; stop")
        state,nxt=plan_row(ROUTE,loc,cur)
        states[loc]=state
        tokens.append([loc,digest(raw),digest(json.dumps(nxt,ensure_ascii=False,sort_keys=True))])
        if nxt is not None:
            changes.append((loc,i,raw,nxt))
    token=digest(json.dumps([ROUTE,rev,tokens],separators=(",",":")))
    print("XUYI_HANDOVER_MATRIX_PLAN",json.dumps({"revision":rev,"states":states,"planSha256":token},sort_keys=True))
    if any(v not in ("planned","already-correct") for v in states.values()):
        raise RuntimeError("Owner or unrecognized CMS content; no changes submitted")
    if approved_digest is None:
        return 0
    if token!=approved_digest:
        raise RuntimeError("Plan fingerprint changed; no changes submitted")
    changed=0
    # Do not claim four-row atomicity. Stop after any conflict/uncertain response;
    # inspect all four via plan mode before retrying. Never auto-roll back an owner.
    for loc,i,raw,nxt in changes:
        if revision(request("/api/publish-state").get("publishRevision"))!=rev or read_raw(request,loc,i)[0]!=raw:
            raise RuntimeError(f"{loc}: revision/source changed; stop before this row, prior verified={changed}")
        response=request("/api/admin/page-translations",{"action":"conditional-source-migration","changes":[{"route":ROUTE,"locale":loc,"expectedRaw":raw,"next":nxt}]})
        if response.get("success") is not True or type(response.get("changed")) is not int or response["changed"]!=1:
            raise RuntimeError(f"{loc}: uncertain CMS write; re-read all four rows, do not automatically retry")
        if read_raw(request,loc,i)[1]!=nxt:
            raise RuntimeError(f"{loc}: CMS re-read did not match; stop and reconcile all four")
        after=revision(response.get("revision"))
        if after!=rev+1:
            raise RuntimeError(f"{loc}: unexpected revision after CAS; stop and reconcile all four")
        rev=after
        changed+=1
        print("XUYI_HANDOVER_MATRIX_ROW_VERIFIED",loc,"revision",rev)
    return changed
