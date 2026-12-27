"""Source-authored protein shaker wholesale buying guidance.

The English source is shared with localized collection routes, but the linked
model block is rendered from the active locale and D1 catalog. Any D1/CMS
body override retains owner priority; this module only replaces its own
source-authored block when that block is present.
"""
from site_template_render import e

SECTIONS = [
    {
        "eyebrow": "SHAKER SELECTION",
        "title": "Compare Protein Shaker Bottle Models Before Requesting Bulk Pricing",
        "lead": (
            "Protein shaker bottles are purchased for different routines: gym membership kits, "
            "fitness retail programs, sports-club giveaways and private-label nutrition campaigns. "
            "A wholesale comparison should begin with an identifiable factory model rather than "
            "a generic photograph. Match the bottle's documented capacity and construction with "
            "the intended buyer, then inspect a physical sample before approving any functional claim."
        ),
        "items": [
            ("Use the catalog capacity as a starting point",
             "XUYI lists model 501 at 500 ml and model 502 at 700 ml, while model 509 is listed at 400 ml. "
             "Compare these source-listed options with the expected drink portion and available storage space. "
             "The catalog capacity is not a promise of usable fill volume below the rim; confirm the practical "
             "fill level and markings with the actual sample before printing a label or online size chart."),
            ("Check every mixing and drinking component",
             "A shaker listing should identify the body, lid, spout or drinking opening, sealing parts and any "
             "removable mixing accessory. Do not assume a whisk ball, mesh insert, carry loop or graduated scale "
             "is included merely because another shaker has one. Request the exact parts list and sample photos "
             "for each model and variant; pay particular attention to how easily the lid and gasket can be cleaned."),
            ("Compare model variants without assuming interchangeability",
             "The source catalog also carries shaker models 507 and 510 and separate references 5247 and 5248. "
             "Treat each identifier as its own quotation line. Different-looking lids or bottles do not establish "
             "that closures, seals or mixing inserts can be swapped between models. Check the real assembled "
             "sample, packing configuration and model-specific product page before consolidating a shortlist.")
        ]
    },
    {
        "eyebrow": "OEM & PRIVATE LABEL",
        "title": "Plan Logo Printing, Shaker Colors and Wholesale Packaging",
        "lead": (
            "For branded protein shaker bottles, decoration and fulfillment details can matter as much as the "
            "body shape. A quotation for a plain catalog model is not automatically comparable with a "
            "multi-color logo or retail-ready packaged program. Submit the same written brief to the "
            "supplier for every candidate SKU and record which options have actually been confirmed."
        ),
        "items": [
            ("Approve decoration on the real bottle",
             "Provide vector artwork, the proposed print dimensions, color references, placement and intended "
             "quantity per design. Printing feasibility depends on the selected polymer, curvature and surface "
             "finish, so a screen mockup alone should not be the final approval. Ask for a decorated sample and "
             "compare logo position, edge sharpness, appearance after normal handling and the agreed color reference."),
            ("Separate stock colors from custom production",
             "Ask which model and color combinations can be sourced as existing variants and which require "
             "a separate production run. A request for a new body color, changed closure or matching lid may "
             "alter sampling, minimum quantities and costing. None of these terms should be assumed across "
             "the whole shaker collection: obtain them in writing for the exact model and artwork revision."),
            ("Specify the sales channel and outer carton",
             "A gym giveaway may favor simple protective bulk packing; a retail or private-label launch may "
             "need a labeled unit pack, barcode, instructions and a consistent assortment by color. Specify "
             "the carton count, inner protection, unit-pack dimensions and destination so the supplier can "
             "review packing feasibility and freight space rather than quote from bottle weight alone.")
        ]
    },
    {
        "eyebrow": "QUALITY & PROCUREMENT",
        "title": "Use a Model-Specific Shaker Bottle Approval Checklist",
        "lead": (
            "A useful protein shaker wholesale quotation is more than a price per bottle. Attach the "
            "identified SKU, ordered quantities, sample reference, selected material and lid configuration, "
            "artwork version, packing requirements, requested delivery destination and any market-specific "
            "documents. Confirm the applicable inspection approach before production rather than discovering "
            "an unclear requirement when goods are already packed."
        ),
        "items": [
            ("Inspect fit, sealing and cleanability",
             "Check the actual body and lid fit, gasket seating, drinking closure, mixing components and "
             "surface condition against an approved sample. Any leakage, drop or dishwasher claims need a "
             "defined test method and evidence for the selected model; do not imply universal leakproof or "
             "dishwasher-safe performance from the category name. Document the agreed checks and acceptance "
             "criteria in the purchase specification."),
            ("Confirm materials and destination requirements",
             "A generic plastic name is not enough for food-contact assessment. Request identification of "
             "the actual body, lid, seal and accessory materials, the intended beverage and use conditions, "
             "and relevant documentation for the destination market. A statement about a polymer family is "
             "not a finished-product certificate; testing scope and product configuration must match."),
            ("Keep quote, sample and shipment details aligned",
             "Before placing the purchase order, reconcile model code, capacity, color split, approved print "
             "sample, quantities, outer carton markings, payment terms and delivery terms. For repeat orders, "
             "confirm whether any lid, resin, decoration or packaging revision has occurred. This creates "
             "a clearer basis for comparing wholesale offers and checking the shipment on arrival.")
        ]
    }
]

# Reviewed translations of the three source-owned buyer guides, in source order.
GUIDE_COPY = {
    "es": [
        {
            "eyebrow": "SELECCIÓN DE COCTELERAS",
            "title": "Cómo comparar modelos antes de pedir precios al por mayor",
            "lead": "Una coctelera para un gimnasio no se elige igual que una destinada al comercio minorista, un club deportivo o una marca de nutrición. Compare referencias concretas de fábrica, no solo fotos. Contraste la capacidad y la construcción documentadas con el uso previsto y compruebe las prestaciones en una muestra física.",
            "items": [
                ("Distinga la capacidad nominal del volumen útil",
                 "El catálogo indica 500 ml para el modelo 501, 700 ml para el 502 y 400 ml para el 509. Compare esos valores con la ración prevista y el espacio de almacenamiento. No son necesariamente el volumen que cabe sin llegar al borde: antes de imprimir la etiqueta o la tabla de tallas, compruebe el nivel de llenado y las marcas en la muestra."),
                ("Compruebe qué piezas se suministran",
                 "Pida el despiece y fotos de la variante exacta: cuerpo, tapa, boquilla, junta y accesorio mezclador, si lo incluye. Que otro modelo lleve bola, rejilla, asa o escala graduada no significa que formen parte de este. Desmonte la tapa y la junta de la muestra para comprobar cómo se limpian."),
                ("Compare las variantes sin suponer que sus piezas son intercambiables",
                 "Los modelos 507 y 510 y las referencias 5247 y 5248 deben cotizarse en líneas separadas. El parecido entre tapas no demuestra que encajen las mismas juntas o rejillas. Antes de agrupar referencias, contraste la ficha de cada producto, la muestra montada y la configuración del embalaje."),
            ],
        },
        {
            "eyebrow": "FABRICACIÓN OEM Y MARCA PROPIA",
            "title": "Planifique la impresión del logotipo, los colores y el embalaje",
            "lead": "Un precio para una coctelera sin decorar no es directamente comparable con el de una unidad impresa a varios colores y lista para la venta. Envíe a cada proveedor la misma ficha por referencia e identifique qué opciones le ha confirmado por escrito.",
            "items": [
                ("Apruebe la impresión sobre la botella real",
                 "Entregue el archivo vectorial, las medidas y la posición de impresión, las referencias de color y la cantidad por diseño. El polímero, la curvatura y el acabado condicionan el resultado. En una muestra decorada compruebe la posición, la definición de los bordes, el color y el aspecto tras la manipulación habitual."),
                ("Separe los colores de catálogo de los de fabricación especial",
                 "Confirme qué combinaciones de modelo y color existen y cuáles requieren una tirada propia. Un cuerpo de otro color, un cierre modificado o una tapa a juego pueden cambiar el coste, el mínimo de pedido y el plazo de muestreo. Pida la confirmación por escrito para ese modelo y esa versión del diseño."),
                ("Defina el canal de venta y la caja de envío",
                 "Un obsequio de gimnasio puede ir a granel con protección; la venta minorista puede requerir envase individual, código de barras, instrucciones y surtido por color. Indique unidades por caja, protección interior, medidas del envase y destino. Así el proveedor puede calcular el espacio de transporte, no solo el peso."),
            ],
        },
        {
            "eyebrow": "CALIDAD Y COMPRAS",
            "title": "Lista de aprobación para cada modelo de coctelera",
            "lead": "Adjunte a la solicitud de precio la referencia, las cantidades, la muestra, el material, la tapa, la versión del diseño, el embalaje, el destino y los documentos exigidos por ese mercado. Acuerde el método de inspección antes de fabricar, no cuando la mercancía ya esté embalada.",
            "items": [
                ("Revise el ajuste, el cierre y la limpieza",
                 "Compare con la muestra aprobada el acoplamiento de la tapa, el asiento de la junta, la boquilla, el mezclador y la superficie. Toda afirmación sobre fugas, caídas o lavavajillas requiere un método de ensayo y pruebas del modelo elegido. Especifique por escrito los controles y criterios de aceptación."),
                ("Verifique los materiales y las exigencias del destino",
                 "Para evaluar el contacto alimentario, pida los materiales concretos del cuerpo, la tapa, la junta y los accesorios, las bebidas previstas y las condiciones de uso. Una declaración sobre una familia de plásticos no certifica el producto acabado. Compruebe que los informes cubran esa configuración y el mercado de destino."),
                ("Concilie oferta, muestra y expedición",
                 "Antes del pedido revise modelo, capacidad, reparto por colores, muestra de impresión aprobada, cantidades, marcas de caja y condiciones de pago y entrega. En una reposición, pregunte si han cambiado la tapa, la resina, la decoración o el embalaje. Use la misma ficha para verificar la entrega."),
            ],
        },
    ],
    "pt": [
        {
            "eyebrow": "SELEÇÃO DA COQUETELEIRA",
            "title": "Compare os modelos antes de pedir preços no atacado",
            "lead": "Uma ação em academia, uma rede de varejo e uma marca de nutrição podem precisar de coqueteleiras diferentes. Comece pela referência de fábrica, não pela foto. Verifique se a capacidade e a construção documentadas atendem ao público e confirme as características funcionais em uma amostra física.",
            "items": [
                ("Diferencie a capacidade de catálogo do volume útil",
                 "O catálogo informa 500 ml para o modelo 501, 700 ml para o 502 e 400 ml para o 509. Compare esses valores com a porção da bebida e o espaço disponível. O volume nominal não garante o enchimento útil abaixo da borda. Confira o nível real e as marcações da amostra antes de imprimir o rótulo ou publicar a tabela de medidas."),
                ("Confira as peças de cada versão",
                 "Solicite a lista de peças e fotos da versão exata: corpo, tampa, bocal, vedação e eventual misturador removível. A presença de esfera, tela, alça ou escala graduada em outro modelo não garante sua inclusão. Desmonte a tampa e a vedação da amostra para avaliar a facilidade de limpeza."),
                ("Não presuma que as peças de modelos diferentes encaixam",
                 "Os modelos 507 e 510 e as referências 5247 e 5248 precisam de linhas separadas na cotação. Tampas parecidas não garantem a compatibilidade de fechos, vedações ou misturadores. Confira a amostra montada, a embalagem e a ficha específica antes de consolidar a seleção."),
            ],
        },
        {
            "eyebrow": "FABRICAÇÃO OEM E MARCA PRÓPRIA",
            "title": "Planeje a aplicação do logotipo, as cores e a embalagem de atacado",
            "lead": "O preço de uma coqueteleira sem impressão não é diretamente comparável ao de um produto com logotipo em várias cores e embalagem de varejo. Envie a mesma especificação escrita para cada referência e registre quais opções o fornecedor confirmou.",
            "items": [
                ("Aprove a impressão no produto real",
                 "Envie a arte vetorial, dimensões e posição da impressão, referências de cor e quantidade por arte. O polímero, a curvatura e o acabamento influenciam a aplicação. Em uma amostra impressa, verifique alinhamento, nitidez das bordas, correspondência de cor e aspecto após o manuseio habitual."),
                ("Separe cores de linha das que exigem produção especial",
                 "Pergunte quais combinações de modelo e cor já existem e quais exigem um lote próprio. Uma mudança no corpo ou no fecho e uma tampa da mesma cor podem alterar amostragem, pedido mínimo e custo. Solicite confirmação por escrito para o modelo e a revisão da arte escolhidos."),
                ("Informe o canal de venda e a caixa de transporte",
                 "Um brinde de academia pode usar embalagem coletiva com proteção; o varejo pode exigir embalagem individual, código de barras, instruções e sortimento por cor. Informe unidades por caixa, proteção interna, dimensões da embalagem e destino para avaliar a viabilidade e o volume do frete, além do peso."),
            ],
        },
        {
            "eyebrow": "QUALIDADE E COMPRAS",
            "title": "Use uma lista de aprovação específica para cada modelo",
            "lead": "Anexe à cotação o código do produto, as quantidades, a amostra, o material, a tampa, a revisão da arte, a embalagem, o destino e a documentação exigida. Combine o método de inspeção antes de iniciar a produção, não depois de a mercadoria estar embalada.",
            "items": [
                ("Inspecione o encaixe, a vedação e a limpeza",
                 "Compare com a amostra aprovada o encaixe do corpo e da tampa, a posição da vedação, o bocal, as peças misturadoras e a superfície. Alegações sobre vazamentos, quedas ou uso em lava-louças exigem método de ensaio e evidências do modelo escolhido. Registre os critérios de aceitação no pedido."),
                ("Confirme os materiais e as exigências do destino",
                 "Para avaliar contato com alimentos, identifique os materiais do corpo, da tampa, da vedação e dos acessórios, assim como a bebida e as condições de uso. Uma declaração genérica sobre o plástico não certifica o produto acabado. Verifique se os ensaios e documentos abrangem aquela configuração e aquele mercado."),
                ("Alinhe cotação, amostra e embarque",
                 "Antes de emitir o pedido, confira código, capacidade, divisão por cores, amostra impressa aprovada, quantidades, marcações das caixas e condições de pagamento e entrega. Em reposições, confirme se houve mudança de tampa, resina, impressão ou embalagem. Use esses dados para conferir o lote recebido."),
            ],
        },
    ],
    "ru": [
        {
            "eyebrow": "ВЫБОР ШЕЙКЕРА",
            "title": "Как сравнить модели спортивных шейкеров до запроса оптовой цены",
            "lead": "Для подарка клиентам фитнес-клуба, розничной сети и линейки спортивного питания нужны разные шейкеры. Сравнивайте конкретные заводские артикулы, а не фотографии. Сопоставьте заявленный объём и конструкцию со сценарием использования, а рабочие свойства проверьте на физическом образце.",
            "items": [
                ("Не путайте объём по каталогу с полезным объёмом",
                 "В каталоге для модели 501 указан объём 500 мл, для 502 — 700 мл, для 509 — 400 мл. Сопоставьте эти значения с размером порции и местом для хранения. Номинал не равен уровню, до которого удобно наливать напиток. До печати этикетки или публикации размерной таблицы проверьте на образце уровень наполнения и деления шкалы."),
                ("Запросите перечень комплектующих для каждой версии",
                 "Уточните состав поставки: корпус, крышка, питьевой носик, уплотнения и съёмная вставка для смешивания, если она есть. Шарик, сетка, петля или мерная шкала у другого шейкера не означают, что они входят в эту комплектацию. Запросите фотографии и проверьте, удобно ли снимать и мыть крышку и уплотнитель."),
                ("Не считайте детали разных моделей взаимозаменяемыми",
                 "Модели 507 и 510, а также артикулы 5247 и 5248 указывайте отдельными строками в запросе цены. Похожая крышка не доказывает совместимость затворов, уплотнений и вставок. До окончательного выбора сравните собранный образец, вариант упаковки и карточку каждого артикула."),
            ],
        },
        {
            "eyebrow": "КОНТРАКТНОЕ ПРОИЗВОДСТВО И СОБСТВЕННАЯ МАРКА",
            "title": "Согласуйте нанесение логотипа, цвета и оптовую упаковку",
            "lead": "Цена каталожного изделия без печати не равнозначна цене шейкера с многоцветным логотипом в розничной упаковке. Чтобы сравнить предложения, передайте поставщикам одинаковое техническое задание по каждому артикулу и зафиксируйте подтверждённые варианты.",
            "items": [
                ("Утверждайте нанесение на настоящем шейкере",
                 "Передайте векторный макет, размеры и расположение рисунка, цветовые эталоны и тираж для каждого дизайна. Результат зависит от полимера, кривизны стенки и фактуры поверхности. На образце с нанесением проверьте положение логотипа, чёткость краёв, соответствие цвету и вид после обычного использования."),
                ("Отделите серийные цвета от заказных",
                 "Выясните, какие сочетания модели и цвета уже выпускаются, а для каких нужен отдельный тираж. Другой цвет корпуса, изменённый затвор или крышка в тон могут повлиять на изготовление образца, минимальную партию и цену. Попросите письменное подтверждение для конкретной модели и версии макета."),
                ("Укажите канал продаж и параметры транспортной коробки",
                 "Для подарочной раздачи в клубе может подойти групповая упаковка с защитой. Для розницы могут потребоваться индивидуальная коробка, штрихкод, инструкция и согласованный набор цветов. Укажите число изделий в коробке, внутреннюю защиту, габариты индивидуальной упаковки и место доставки: стоимость перевозки зависит не только от веса."),
            ],
        },
        {
            "eyebrow": "КОНТРОЛЬ КАЧЕСТВА И ЗАКУПКИ",
            "title": "Составьте лист приёмки для конкретной модели шейкера",
            "lead": "Приложите к запросу артикул, количество, обозначение образца, материал, исполнение крышки, версию макета, требования к упаковке, место доставки и документы для рынка назначения. Согласуйте порядок проверки до запуска партии, а не после её упаковки.",
            "items": [
                ("Проверьте посадку деталей, уплотнение и удобство мойки",
                 "Сверьте с утверждённым образцом посадку крышки, положение уплотнителя, закрывание носика, смешивающие элементы и состояние поверхности. Для заявлений о герметичности, стойкости к падению или машинной мойке нужны методика и результаты испытаний именно этой модели. Зафиксируйте проверки и критерии приёмки в спецификации."),
                ("Уточните состав материалов и требования рынка",
                 "Для оценки контакта с пищей недостаточно общего названия пластика. Запросите материалы корпуса, крышки, уплотнения и аксессуаров, перечень напитков и условия применения. Декларация на семейство полимеров не заменяет документ на готовое изделие. Проверьте, что протоколы охватывают выбранную комплектацию и страну поставки."),
                ("Сверьте предложение, образец и отгрузку",
                 "До оформления заказа сверьте артикул, объём, распределение по цветам, утверждённую печать, количество, маркировку коробок и условия оплаты и поставки. При повторном заказе уточните, не менялись ли крышка, полимер, нанесение или упаковка. По тем же параметрам проверьте полученную партию."),
            ],
        },
    ],
    "tr": [
        {
            "eyebrow": "SHAKER SEÇİMİ",
            "title": "Toptan fiyat istemeden önce protein shaker modellerini karşılaştırın",
            "lead": "Spor salonu üyelerine verilecek bir hediye, mağazada satılacak bir ürün ve bir sporcu beslenmesi markasının kampanyası aynı ihtiyacı karşılamaz. Karşılaştırmaya fotoğrafla değil, fabrika model koduyla başlayın. Katalogdaki hacim ve yapıyı kullanım amacıyla eşleştirin; işlevle ilgili iddiaları fiziksel numune üzerinden kontrol edin.",
            "items": [
                ("Katalog hacmi ile kullanılabilir dolum hacmini ayırın",
                 "Katalogda 501 modeli 500 ml, 502 modeli 700 ml, 509 modeli ise 400 ml olarak belirtilir. Bu değerleri içecek porsiyonu ve saklama alanıyla karşılaştırın. Nominal hacim, ağzına kadar doldurmadan kullanılabilecek miktarı garanti etmez. Etiket veya çevrim içi ölçü tablosu hazırlamadan önce numunedeki dolum seviyesini ve ölçü çizgilerini kontrol edin."),
                ("Karıştırma ve içme parçalarını tek tek sorun",
                 "Gövde, kapak, içme ağzı, conta ve varsa çıkarılabilir karıştırıcı için tam parça listesi ve seçilen varyantın fotoğraflarını isteyin. Başka bir modelde karıştırma topu, süzgeç, taşıma halkası veya ölçek olması, bunların bu sete dahil olduğu anlamına gelmez. Kapağın ve contanın sökülüp temizlenmesini numunede deneyin."),
                ("Modeller arasında parça uyumluluğu varsaymayın",
                 "507 ve 510 modelleri ile 5247 ve 5248 referanslarını teklifte ayrı satırlar halinde gösterin. Benzer görünen kapaklar, contaların veya karıştırıcı parçaların diğer gövdeye uyduğunu göstermez. Kısa listeyi kesinleştirmeden önce her modelin monte edilmiş numunesini, ambalaj düzenini ve ürün sayfasını inceleyin."),
            ],
        },
        {
            "eyebrow": "OEM ÜRETİM VE ÖZEL MARKA",
            "title": "Logo baskısını, shaker renklerini ve toptan ambalajı planlayın",
            "lead": "Baskısız katalog ürünü için verilen fiyat, çok renkli logolu ve perakende ambalajlı bir ürünün fiyatıyla doğrudan karşılaştırılamaz. Her ürün kodu için tedarikçilere aynı yazılı şartnameyi gönderin ve hangi seçenekleri gerçekten teyit ettiklerini kaydedin.",
            "items": [
                ("Logo uygulamasını gerçek şişe üzerinde onaylayın",
                 "Vektör çizimini, baskı ölçülerini, konumu, renk referanslarını ve tasarım başına adedi bildirin. Polimer, yüzey eğriliği ve dokusu baskıyı etkiler. Ekrandaki tasarımla yetinmeyin: baskılı numunede konumu, kenar netliğini, renk uyumunu ve normal kullanım sonrası görünümü kontrol edin."),
                ("Mevcut renklerle özel üretim renkleri ayırın",
                 "Hangi model ve renklerin standart seçenek olduğunu, hangilerinin ayrı bir üretim partisi gerektirdiğini sorun. Yeni gövde rengi, değişen kilit veya gövdeyle aynı renk kapak; numuneyi, asgari sipariş adedini ve maliyeti etkileyebilir. Teyidi seçilen model ve çizim sürümü için yazılı alın."),
                ("Satış kanalını ve sevkiyat kolisini tanımlayın",
                 "Spor salonu hediyesi için korumalı toplu ambalaj yeterli olabilir; perakendede tekli ambalaj, barkod, talimat ve renge göre belirli bir dağılım gerekebilir. Koli içi adedi, iç korumayı, tekli ambalaj ölçülerini ve teslim yerini bildirin. Böylece navlun alanı yalnızca şişenin ağırlığına göre hesaplanmaz."),
            ],
        },
        {
            "eyebrow": "KALİTE VE SATIN ALMA",
            "title": "Her shaker modeli için ayrı bir onay listesi kullanın",
            "lead": "Fiyat talebine ürün kodunu, miktarı, numune referansını, seçilen malzemeyi, kapak tipini, çizim sürümünü, ambalaj şartlarını, teslim yerini ve hedef pazarın belgelerini ekleyin. Kontrol yöntemini mallar paketlendikten sonra değil, üretim başlamadan kararlaştırın.",
            "items": [
                ("Parça uyumunu, sızdırmazlığı ve temizlenebilirliği inceleyin",
                 "Gövde ve kapak uyumunu, contanın yuvasını, içme ağzının kapanmasını, karıştırıcıyı ve yüzeyi onaylı numuneyle karşılaştırın. Sızdırmazlık, düşmeye dayanım veya bulaşık makinesinde yıkanabilme iddiaları seçilen model için tanımlı deney yöntemi ve kanıt gerektirir. Kontrolleri ve kabul ölçütlerini satın alma şartnamesine yazın."),
                ("Malzemeleri ve hedef pazarın şartlarını doğrulayın",
                 "Gıda teması değerlendirmesi için genel bir plastik adı yeterli değildir. Gövde, kapak, conta ve aksesuar malzemelerini; kullanılacak içeceği, kullanım koşullarını ve hedef pazara ait belgeleri isteyin. Polimer ailesine ilişkin bir beyan, bitmiş ürün belgesi değildir. Test kapsamını sipariş edilen ürün yapısıyla karşılaştırın."),
                ("Teklif, numune ve sevkiyat kayıtlarını eşleştirin",
                 "Siparişten önce model kodunu, hacmi, renklere göre adetleri, onaylı baskı numunesini, miktarı, koli işaretlerini ve ödeme ile teslim koşullarını kontrol edin. Tekrar siparişte kapak, reçine, baskı veya ambalaj değişikliği olup olmadığını sorun. Gelen partiyi aynı kayıtlarla karşılaştırın."),
            ],
        },
    ],
}

MODEL_LINKS = (
    ("/products/501/", "501"),
    ("/products/502/", "502"),
    ("/products/509/", "509"),
)

# Compatibility export for offline source-contract tests and older tools.
# Runtime rendering uses ``render_links`` for localized labels and D1-derived
# capacity text.
LINKS = (
    ("/products/501/", "Model 501 — source-listed 500 ml shaker"),
    ("/products/502/", "Model 502 — source-listed 700 ml shaker"),
    ("/products/509/", "Model 509 — source-listed 400 ml shaker"),
    ("/capabilities/custom-logo/", "Review custom logo options"),
    ("/request-sample/", "Plan a shaker bottle sample"),
    ("/faq/", "Read wholesale purchasing FAQs"),
)

LINK_COPY = {
    "en": {
        "eyebrow": "NEXT STEPS",
        "title": "Browse Real Shaker Models and Prepare Your Quote",
        "lead": "Use individual model pages for the correct sample reference, then send quantities, logo artwork and destination details for a comparable project quotation.",
        "model": "Model {model} — source-listed {volume} shaker",
        "custom": "Review custom logo options",
        "sample": "Plan a shaker bottle sample",
        "faq": "Read wholesale purchasing FAQs",
    },
    "es": {
        "eyebrow": "PRÓXIMOS PASOS",
        "title": "Consulte modelos reales de cocteleras y prepare su cotización",
        "lead": "Use las páginas de cada modelo para confirmar la muestra correcta y envíe las cantidades, el diseño del logotipo y el destino para comparar la cotización del proyecto.",
        "model": "Modelo {model} — coctelera de catálogo de {volume}",
        "custom": "Revisar opciones de logotipo personalizado",
        "sample": "Planificar una muestra de coctelera",
        "faq": "Leer las preguntas frecuentes de compra mayorista",
    },
    "pt": {
        "eyebrow": "PRÓXIMOS PASSOS",
        "title": "Consulte modelos reais de coqueteleiras e prepare sua cotação",
        "lead": "Use as páginas de cada modelo para confirmar a amostra correta e envie quantidades, arte do logotipo e destino para comparar uma cotação de projeto equivalente.",
        "model": "Modelo {model} — coqueteleira de catálogo de {volume}",
        "custom": "Consultar opções de logotipo personalizado",
        "sample": "Planejar uma amostra de coqueteleira",
        "faq": "Ler as perguntas frequentes de compra no atacado",
    },
    "ru": {
        "eyebrow": "СЛЕДУЮЩИЕ ШАГИ",
        "title": "Просмотрите реальные модели шейкеров и подготовьте запрос цены",
        "lead": "Используйте страницы отдельных моделей, чтобы выбрать правильный образец, затем укажите количество, макет логотипа и страну назначения для сопоставимого расчёта проекта.",
        "model": "Модель {model} — шейкер из каталога, {volume}",
        "custom": "Уточнить варианты нанесения логотипа",
        "sample": "Запланировать образец шейкера",
        "faq": "Читать часто задаваемые вопросы об оптовой закупке",
    },
    "tr": {
        "eyebrow": "SONRAKİ ADIMLAR",
        "title": "Gerçek shaker modellerini inceleyin ve teklifinizi hazırlayın",
        "lead": "Doğru numune referansını doğrulamak için model sayfalarını kullanın; karşılaştırılabilir bir proje teklifi için adetleri, logo çalışmasını ve teslimat ülkesini gönderin.",
        "model": "Model {model} — katalogdaki {volume} shaker",
        "custom": "Özel logo seçeneklerini inceleyin",
        "sample": "Shaker şişesi numunesi planlayın",
        "faq": "Toptan satın alma SSS bölümünü okuyun",
    },
}


def _catalog_product(catalog, slug):
    if catalog is None:
        return None
    return next(
        (product for product in catalog.SERIES.values()
         if str(product.get("slug") or "").strip("/") == slug),
        None,
    )


def _model_link_label(locale, model, catalog):
    from scripts.catalog_capacity import catalog_volume_numbers, volume_terms

    product = _catalog_product(catalog, model)
    numbers = catalog_volume_numbers(product) if product else []
    volume = volume_terms(numbers, locale) if numbers else ""
    if not volume:
        # Offline compatibility only. Production receives the complete D1
        # catalog and therefore always uses verified numbers.
        volume = {"501": "500ml", "502": "700ml", "509": "400ml"}[model]
    return LINK_COPY[locale]["model"].format(model=model, volume=volume)


def render_links(locale="en", catalog=None):
    """Render the source-authored model/CTA block in the active language."""

    copy = LINK_COPY.get(locale, LINK_COPY["en"])
    prefix = "" if locale == "en" else "/" + locale
    links = [
        (prefix + href, _model_link_label(locale, model, catalog))
        for href, model in MODEL_LINKS
    ] + [
        (prefix + "/capabilities/custom-logo/", copy["custom"]),
        (prefix + "/request-sample/", copy["sample"]),
        (prefix + "/faq/", copy["faq"]),
    ]
    return _render_links_block(copy, links)


def _render_links_block(copy, links):
    output = (
        '<section class="section section--soft shaker-wholesale-links"><div class="shell">'
        '<div class="section__head"><div><span class="eyebrow">' + e(copy["eyebrow"])
        + '</span><h2 class="section__title">' + e(copy["title"])
        + '</h2><p class="copy-muted">' + e(copy["lead"])
        + '</p></div></div><div class="grid grid--3">'
    )
    output += "".join(
        '<a class="benefit" href="' + e(href) + '"><strong>' + e(label) + '</strong></a>'
        for href, label in links
    )
    return output + "</div></div></section>"


def replace_links_block(body, locale, catalog=None, *, project_hrefs=None):
    """Only replace exact source recommendations, never authored CMS copy."""

    source_blocks = (
        render_links("en", catalog),
        render_links("en"),
        _render_links_block(LINK_COPY["en"], LINKS),
    )
    if locale in LINK_COPY and locale != "en":
        # One historical CMS pass prefixed routes without translating the block.
        prefixed_legacy = (("/" + locale + href, label) for href, label in LINKS)
        source_blocks += (_render_links_block(LINK_COPY["en"], prefixed_legacy),)
    # A production route passes the same published-link projection that has
    # already run on the document. Compare whole reviewed blocks, not classes,
    # individual CTA labels, or a permissively normalized owner fragment.
    if body.count('<section class="section section--soft shaker-wholesale-links">') != 1:
        return body
    for source in source_blocks:
        if project_hrefs is not None:
            source = project_hrefs(source)
        if source in body:
            translated = render_links(locale, catalog)
            if project_hrefs is not None:
                translated = project_hrefs(translated)
            return body.replace(source, translated, 1)
    return body


def _render_guide(section):
    """Keep the exact English source markup: it is also the ownership signature."""
    head = (
        '<section class="section shaker-wholesale-guide"><div class="shell">'
        '<div class="section__head"><div><span class="eyebrow">'+e(section["eyebrow"])+
        '</span><h2 class="section__title">'+e(section["title"])+
        '</h2><p class="copy-muted">'+e(section["lead"])+'</p></div></div>'
        '<div class="grid grid--3">'
    )
    cards = "".join(
        '<article class="benefit"><h3>'+e(heading)+'</h3><p>'+e(description)+'</p></article>'
        for heading, description in section["items"]
    )
    return head + cards + '</div></div></section>'


def localize_source_guides(body, locale):
    """Replace only byte-identical source-owned blocks; CMS edits win at block level."""
    for source, translated in zip(SECTIONS, GUIDE_COPY.get(locale, ())):
        body = body.replace(_render_guide(source), _render_guide(translated))
    return body


def render(locale="en", catalog=None):
    sections = GUIDE_COPY.get(locale, SECTIONS)
    return "".join(_render_guide(section) for section in sections) + render_links(locale, catalog)
