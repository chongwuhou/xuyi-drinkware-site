"""No network. Four public table interiors are evidence fixtures, not CMS records."""
import contextlib
import copy
import io
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import unittest

from handover_matrix_migration import (COPY, EN_NOTE, EN_ROWS, LOCALES, OLD, ROUTE, SECTION,
                                     SLUG, digest, plan_row, row_markup, run)

OLD_TABLES = {
  "es": "<tr><th scope=\"row\">Área</th><td>Entre el primer pedido y la reposición pueden cambiar comprador, almacén o canal. El paquete debe mostrar qué se pidió, </td><td>Proteja el próximo pedido</td></tr><tr><th scope=\"row\">Contenido mínimo</th><td>Use el SKU del distribuidor junto con el modelo del proveedor. Añada capacidad, dimensiones, materiales, cierre, color y</td><td>Haga inequívoca la identidad</td></tr><tr><th scope=\"row\">Uso</th><td>Incluya aprobación, checklist, medidas, fugas, decoración y documentos aplicables al modelo y destino. Una prueba intern</td><td>Adjunte calidad y límites</td></tr><tr><th scope=\"row\">Área</th><td>Registre unidades por paquete y caja, medidas, peso confirmado, palet, marcas y separación por modelo o color. Explique </td><td>Una caja y recepción</td></tr><tr><th scope=\"row\">Área</th><td>Anote orden, confirmación, lote, fecha, destino, transportista y cajas. Si existe código de producción, vincúlelo con mu</td><td>Cree trazabilidad</td></tr>",
  "pt": "<tr><th scope=\"row\">Área</th><td>Entre o primeiro pedido e a reposição podem mudar comprador, armazém ou canal. O pacote mostra o que foi pedido, aprovad</td><td>Proteja o próximo pedido</td></tr><tr><th scope=\"row\">Conteúdo mínimo</th><td>Use o SKU do distribuidor junto com o modelo do fornecedor. Adicione capacidade, dimensões, materiais, fechamento, cor e</td><td>Torne a identidade clara</td></tr><tr><th scope=\"row\">Uso</th><td>Inclua aprovação, checklist, medidas, vazamentos, decoração e documentos aplicáveis ao modelo e destino. Um teste intern</td><td>Anexe qualidade e limites</td></tr><tr><th scope=\"row\">Área</th><td>Registre unidades por pacote e caixa, medidas, peso confirmado, palete, marcas e separação por modelo ou cor. Explique c</td><td>Una caixa e recebimento</td></tr><tr><th scope=\"row\">Área</th><td>Anote pedido, confirmação, lote, data, destino, transportador e caixas. Se houver código de produção, ligue-o à amostra </td><td>Crie rastreabilidade</td></tr>",
  "ru": "<tr><th scope=\"row\">Область</th><td>Между первым заказом и повтором меняются покупатель, склад или канал. Пакет показывает заказанное, утверждённое, провере</td><td>Защитите следующий заказ</td></tr><tr><th scope=\"row\">Минимум</th><td>Используйте SKU дистрибьютора вместе с моделью поставщика. Добавьте объём, размеры, материалы, закрытие, цвет и версию м</td><td>Сделайте идентичность ясной</td></tr><tr><th scope=\"row\">Применение</th><td>Включите утверждение, чек-лист, размеры, течь, декор и документы для модели и рынка. Внутренняя проверка не равна незави</td><td>Приложите качество и пределы</td></tr><tr><th scope=\"row\">Область</th><td>Запишите количество в упаковке и коробе, размеры, подтверждённый вес, палету, маркировку и разделение. Объясните сверку </td><td>Объедините короб и приёмку</td></tr><tr><th scope=\"row\">Область</th><td>Запишите заказ, подтверждение, партию, дату, рынок, перевозчика и короба. Производственный код свяжите с образцом и инсп</td><td>Создайте прослеживаемость</td></tr>",
  "tr": "<tr><th scope=\"row\">Alan</th><td>İlk sipariş ile tekrar siparişi arasında alıcı, depo veya kanal değişebilir. Dosya neyin sipariş edildiğini, onaylandığı</td><td>Sonraki siparişi koruyun</td></tr><tr><th scope=\"row\">Minimum</th><td>Distribütör SKU&#x27;sunu tedarikçi modeliyle birlikte kullanın. Kapasite, ölçü, malzeme, kapak tipi, renk ve tasarım sürümün</td><td>Kimliği netleştirin</td></tr><tr><th scope=\"row\">Kullanım</th><td>Onay, kontrol listesi, ölçü, sızıntı, baskı ve model ile pazar için geçerli belgeleri ekleyin. İç kontrol bağımsız rapor</td><td>Kaliteyi sınırlarıyla ekleyin</td></tr><tr><th scope=\"row\">Alan</th><td>Paket ve ana koli adedini, ölçüleri, doğrulanmış ağırlığı, paleti, işaretleri ve ayrımı yazın. Karışık sevkiyatta kolile</td><td>Koli ve teslimi birleştirin</td></tr><tr><th scope=\"row\">Alan</th><td>Sipariş, onay, parti, sevk tarihi, hedef, taşıyıcı ve koli sayısını kaydedin. Üretim kodu varsa numune ve denetimle iliş</td><td>İzlenebilirlik oluşturun</td></tr>"
}
HEAD = SECTION + '<h2>Edited owner heading</h2><p>Custom intro.</p><div class="blog-buyer-matrix__scroll"><table><thead><tr><th>Owner column</th></tr></thead><tbody>'
MIDDLE = '</tbody></table></div><p class="blog-buyer-matrix__note">'
TAIL = '</p><nav><a href="/owner/">Keep owner link</a></nav></section>'
BEFORE = '<figure><img src="/owner.webp" alt="Owner alt"></figure>'
AFTER = '<section class="blog-faq"><h2>Owner FAQ</h2></section>'
def body(rows, note):
    return BEFORE+HEAD+rows+MIDDLE+note+TAIL+AFTER

class Store:
    """Simulate the contracts returned by the real JS routes, including response.revision."""
    def __init__(self):
        self.rev=1103
        self.rows={loc:{"title":"Owner","description":"Other","mainHtml":body(OLD_TABLES[loc],EN_NOTE),
                        "custom":{"retain":[1,2]}} for loc in LOCALES}
        self.raw={loc:json.dumps(row,ensure_ascii=False,indent=2) for loc,row in self.rows.items()}
        self.posts=[{"slug":SLUG,"buyerDecisionTable":{"rows":copy.deepcopy(EN_ROWS)}}]
        self.actions=[]; self.conflict=None; self.bad_readback=False; self.shift=False
    def request(self,path,payload=None):
        if path=="/api/build-snapshot":
            translations=[{"resourceId":"other:a","locale":"es","content":{}},
                          {"resourceId":"page:/about/","locale":"es","content":{}}]
            translations.extend({"resourceId":"page:"+ROUTE,"locale":l,"content":copy.deepcopy(self.rows[l])} for l in LOCALES)
            return {"site":"xuyi-drinkware-site","publishRevision":self.rev,"blogPosts":self.posts,"translations":translations}
        if path=="/api/publish-state":
            return {"publishRevision":self.rev}
        if payload is None:
            params=parse_qs(urlsplit(path).query)
            assert params["raw"]==["1"] and params["limit"]==["1"]
            offset=int(params["offset"][0])
            loc=LOCALES[offset-1]
            return {"items":[{"route":"/shifted/" if self.shift else ROUTE,"locale":loc,"content":copy.deepcopy(self.rows[loc]),"rawJson":self.raw[loc]}]}
        assert path=="/api/admin/page-translations" and payload["action"]=="conditional-source-migration"
        change,=payload["changes"]
        loc=change["locale"]
        assert change["route"]==ROUTE and change["expectedRaw"]==self.raw[loc]
        if self.conflict==loc:
            raise RuntimeError("CAS conflict")
        self.actions.append(loc)
        if not self.bad_readback:
            self.rows[loc]=copy.deepcopy(change["next"])
            self.raw[loc]=json.dumps(self.rows[loc],ensure_ascii=False,separators=(",",":"))
        self.rev+=1
        return {"success":True,"changed":1,"alreadyCorrect":0,"revision":self.rev}

def plan(s):
    stream=io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert run(s.request)==0
    return json.loads(stream.getvalue().split(" ",1)[1])["planSha256"]

class TestHandover(unittest.TestCase):
    def test_four_exact_rows_only_and_owner_retained(self):
        for loc in LOCALES:
            old=OLD_TABLES[loc]; self.assertEqual(digest(old),OLD[loc])
            cur={"mainHtml":body(old,EN_NOTE),"note":{"untouched":"✓"}}
            state,nxt=plan_row(ROUTE,loc,cur)
            self.assertEqual(state,"planned"); rows,note=COPY[loc]
            self.assertEqual(len(rows),5); self.assertTrue(all(len(c)==3 for c in rows))
            self.assertEqual(nxt,{"mainHtml":body(row_markup(rows),note),"note":cur["note"]})
            self.assertEqual(plan_row(ROUTE,loc,nxt),("already-correct",None))
            self.assertEqual(cur["mainHtml"],body(old,EN_NOTE))
            for altered in [body(old+" ",EN_NOTE),body(old,EN_NOTE+" "),body(old.replace("<td>","<td data-owner=\"1\">",1),EN_NOTE),
                            body(old,EN_NOTE)*2,body(old,EN_NOTE).replace("<tbody>","<!--<tbody>").replace("</tbody>","</tbody>-->"),"<!--"+body(old,EN_NOTE)+"-->","<template>"+body(old,EN_NOTE)+"</template>"]:
                self.assertIsNone(plan_row(ROUTE,loc,{"mainHtml":altered})[1])
        self.assertEqual(plan_row("/blog/other/","es",cur)[0],"out-of-scope")
        self.assertEqual(plan_row(ROUTE,"en",cur)[0],"out-of-scope")
    def test_preview_apply_readback_resume(self):
        s=Store(); sha=plan(s); self.assertEqual(s.actions,[])
        with self.assertRaisesRegex(RuntimeError,"fingerprint"): run(s.request, approved_digest="0"*64)
        with self.assertRaisesRegex(RuntimeError,"CAS conflict"):
            s.conflict="pt"; run(s.request,approved_digest=sha)
        self.assertEqual(s.actions,["es"])
        s.conflict=None
        self.assertEqual(run(s.request,approved_digest=plan(s)),3)
        self.assertEqual(s.actions,list(LOCALES))
        self.assertEqual(run(s.request,approved_digest=plan(s)),0)
    def test_source_guards(self):
        s=Store(); s.posts[0]["buyerDecisionTable"]["rows"][0][1]="New approved field"
        with self.assertRaisesRegex(RuntimeError,"English"): plan(s)
        s=Store(); s.shift=True
        with self.assertRaisesRegex(RuntimeError,"identity"): plan(s)
        s=Store(); s.rows["pt"]["mainHtml"]+="new"; s.raw["pt"]="{}"
        with self.assertRaisesRegex(RuntimeError,"inconsistent"): plan(s)
        s=Store(); s.rows["pt"]["mainHtml"]=s.rows["pt"]["mainHtml"].replace(EN_NOTE,"Manual note"); s.raw["pt"]=json.dumps(s.rows["pt"])
        with self.assertRaisesRegex(RuntimeError,"Owner"): plan(s)
        self.assertEqual(s.actions,[])
        s=Store(); sha=plan(s); s.bad_readback=True
        with self.assertRaisesRegex(RuntimeError,"re-read"): run(s.request,approved_digest=sha)
        self.assertEqual(s.actions,["es"])

if __name__=="__main__": unittest.main()
