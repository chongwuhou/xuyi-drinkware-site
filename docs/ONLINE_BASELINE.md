# XUYI 线上基线记录

更新时间：2026-12-30（本轮架构门禁修复已上线；当前值始终以线上 `build-meta.json` 实时回读为准）。

这份文件只记录线上实际版本。任何本地构建、旧 snapshot 或未部署提交都不能替代线上证据。

## 当前线上摘要

| 项目 | 实际值 |
| --- | --- |
| Pages 项目 | xuyi-drinkware-site |
| sourceRevision | `b00b7c0e1ebffb6ec3bcdba6f62d5089d6c57939` |
| publishRevision | 1175 |
| generatedAt | 2026-12-29T06:50:53.846540+00:00（北京时间 14:50:53） |
| 发布语言 | en, es, pt, ru, tr |
| 产品页存储 | static |
| 线上静态型号 | 254；溢出 0 |
| build-meta 文件数量 | 全站 3024；产品 254；Blog 206；以同一 build-meta / D1 快照实时回读为准 |
| 线上产品目录与内容来源 | cloudflare-d1:xuyi_product_catalog+xuyi_product_content |

## 2026-12-29 | 高频 Blog 发布错误根治与架构审计收口

- **正式变更：** [PR #223](https://github.com/chongwuhou/xuyi-drinkware-site/pull/223) 将 Blog 批次的语义合同接入 D1 写入前、CI 输入预检和 Pages 部署后线上回读；同时新增 [架构演变与历史包袱审计](ARCHITECTURE_EVOLUTION.md)，明确当前设计、迁移兼容边界和可安全清理条件。
- **生产流程：** [GitHub Actions #1489](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/52467258655) 的 `build-and-validate` 与 `deploy-and-verify` 均成功；主门禁 62 项、第二次干净构建 18 项通过。
- **线上版本：** `sourceRevision=b00b7c0e1ebffb6ec3bcdba6f62d5089d6c57939`，D1 `publishRevision=1175`，五语、254 个静态型号、0 溢出、3,024 个构建文件。此次没有写入 D1/R2 业务内容，D1 revision 保持不变。
- **高频错误防线：** 新合同逐项拒绝小语种 FAQ 问答/采购清单英文复制、缺失或错误的 3 个同语产品内链、重复长段落和缺失 UI 字段；同一合同同时用于批次写入前和上线后验证。正反例测试已进入正式 release gate。
- **独立线上回读：** 本批既有三篇的 EN/ES/PT/RU/TR 共 15 个详情页全部 HTTP 200；每页唯一 H1、6 个 hreflang、FAQPage、3 个产品链接和自指 canonical 均通过；五个 Blog 列表均包含三篇，15 个语种 URL 均在 sitemap 中。线上内容、URL、发布日期、媒体和人工字段未被改写。
- **历史清理边界：** 旧目录适配器、兼容门面、历史批次和受控 CAS 修复桥已分类并隔离；在没有“无正式调用者、D1 行已线上回读、可恢复备份、普通构建回归”四项证据前，不删除它们，避免把迁移兼容误删成线上事故。

## 2026-12-28 | 三篇 B2B 采购文章最终线上验收

- **正式发布：** [GitHub Actions #1462](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/52223995444) 的 `build-and-validate` 与 `deploy-and-verify` 均成功，包含第二次干净构建、Pages 部署和线上版本校验。
- **线上版本：** `sourceRevision=6a9739ff2ae7c0c1723b4be3e249fb7f18427e7a`，D1 `publishRevision=1170`，五语，254 个静态型号，溢出 0，3,009 个构建文件。
- **D1 修复：** 既有受控后台 CAS 来源迁移对本批三篇各返回 `changed`；仅更新审核来源证据和喷雾篇封面字段，未改变 URL、发布日期、正文产品事实或无关人工字段。临时来源桥在最终构建前已从白名单和 AGENTS.md 移除。
- **线上回读：** 三篇 × 五语共 15 个详情页全部 HTTP 200、唯一 H1、7 个正文分节、4 个 FAQ 问答与 FAQPage JSON-LD、3 个同语产品内链、自指 canonical、6 个 hreflang；非英语 FAQ 与采购清单未复用英文原句。
- **列表与 sitemap：** en/es/pt/ru/tr 五个 Blog 列表各包含三篇；三篇每篇均在 sitemap 中有 5 个语种 URL，并有 lastmod。喷雾篇五语首图使用 CP03001 官方产品图 `/media/product/9a64b9e78c65e3812b310b259a3dc638.webp`，线上返回 200。
- **发布边界：** 未使用浏览器发布、Google 翻译/API、直接静态 HTML 或直接 D1 SQL；后续重建仍从 D1/R2 真源读取。

## 2026-12-28 | D1 source repair before final static rebuild（历史中间步骤）

- The guarded source-repair route was deployed in [GitHub Actions #1457](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/52220662062) from code commit `eb27ed059aad208f521735a1a41b77fd715475d8`.
- The existing admin CAS repair returned `success: true`, changed the three 2026-12-28 reviewed posts, and advanced D1 `publishRevision` to **1169**. The spray article now points to the verified CP03001 catalog image; no new R2 object was uploaded.
- The same guarded route reported 48 pre-existing `editorial_source_version` metadata migrations; it did not rewrite translation rows, product data, URLs or dates. The next standard static rebuild must be the source of the current online baseline.
- Static rebuild trigger: this PR merge; final `sourceRevision` and generated timestamp will be read back from production before the baseline is finalized.

## 2026-12-16 | Three B2B procurement guides published to D1/R2

- **Production workflow:** [run #1333](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/49693175258) passed both `build-and-validate` and `deploy-and-verify`, including the second clean source rebuild, Pages deployment and online revision fence.
- **Source/deployment revision:** `1838373af620c07d0dbdf8ad51c98503cf724cba`; D1 publishRevision **1127**; five configured public locales; 254 static product models; 2,856 generated files.
- **Published guides:** [sample retention file for repeat orders](https://xuyibottles.com/blog/how-should-b2b-buyers-build-a-water-bottle-sample-retention-file-for-repeat-orders/), [multi-market artwork changes](https://xuyibottles.com/blog/what-should-importers-confirm-when-water-bottle-artwork-changes-between-markets/) and [ERP unit-of-measure and case-pack approval](https://xuyibottles.com/blog/how-can-retailers-approve-water-bottle-unit-of-measure-and-case-pack-data-before-erp-upload/). Each has seven substantive English sections, ten buyer checks, four FAQs, a decision matrix, three cited sources, three product links and three related guides; ES/PT/RU/TR have localized content blocks and UI labels.
- **Online readback:** 15/15 detail pages returned HTTP 200 with one H1, seven article sections, four FAQ questions in visible/structured content, three product links, three related cards, self canonical and six hreflang links. All five Blog lists contain all three slugs; sitemap contains each new slug in five locale URLs.
- **Media:** all three reviewed R2 covers returned HTTP 200, `image/webp`, exact SHA-256 bytes and sizes 72,370 / 80,968 / 108,452 bytes. The visual approval ledger and machine metadata are committed in `data/blog-cover-editorial-approvals.json` and `data/blog-images-reviewed-20261216.json`.
- **Release safety:** #1332 was correctly blocked by the production revision fence because its artifact was built for 1126 while D1 had advanced to 1127; no partial static deployment was accepted. #1333 rebuilt from the fresh 1127 snapshot and passed. No browser publishing, Google translation API, direct static HTML edit or direct D1 SQL was used.

## 发布与回读证据

- [正式 #1315](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48931627650) 的 `build-and-validate` 与 `deploy-and-verify` 均成功；标准双干净构建、Pages 部署和线上校验完成。
- 线上 `build-meta.json` 回读确认 sourceRevision=523660b392d3c7a65ed04ca720f99aff83f45d55、publishRevision=1118、五语、254 个静态型号、0 溢出。
- 本批 3 篇文章的 EN/ES/PT/RU/TR 共 15 个详情页均 HTTP 200；每页唯一 H1、自 canonical、6 个 hreflang、FAQPage JSON-LD、7 个正文分节、3 个产品内链、3 个相关文章卡片。FAQ 可见内容与结构化数据由同一 D1 翻译内容生成。
- 五个博客列表均包含这 3 篇，顺序一致且按最新发布在前；sitemap 含 15 个新语种 URL，并为本批写入 2026-12-12 的 lastmod。
- 三张 R2 封面均 HTTP 200、MIME 为 image/webp，实际线上字节数分别为 121966、102180、125614；源图和封面审计记录已随同一提交保存。
- 未使用浏览器发布、未直接修改静态 HTML；写入顺序为 R2 媒体成功后 D1 批量写入，已保留已存在内容和发布日期。

- [正式 #1288（第二次执行）](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48229907333) 两个发布 Job 成功，同一份认证 D1 快照通过两次干净构建。真实产物逐页校对 10 个双容量比较区、2 个英文限定尺寸单元格、20 个本语参考尺寸单元格。自定义域对 7 款 × 5 语共 35 页逐页复核，确认 200、唯一 H1、本语 canonical/hreflang 和这些修复值。5247/5248 两种容量全列；700 mL 未被赋予未经核实的尺寸。
- 首次 #1288 被同组定时 #1289 抢占；[#1289](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48230281912) 仅检查版本并跳过构建及部署，**不是上线证据**。重跑原 push 才触发实际产物门禁和部署。
- [#1287](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48228364488) 上线后核对复购交接篇 EN/ES/PT/RU/TR。四语采购表五行和说明逐项匹配、同页 FAQ／链接／封面 ALT／canonical／hreflang 不变。此处唯一业务写入是 [正式四语 CAS](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48228269606)，逐条复读版本 1104–1107；代码批次没有改动产品资料、R2 或人工 CMS 其他字段。
- [#1284](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48224594197) 对应的首页透明款标注已按五语检查，原型号及链接保持。#1285 另外在四语目录各确认三条导读、六个推荐链接与 19 个本语容量徽标，博客封面 ALT 保持与同一素材匹配。
- 先前 2026-12-07 的 [#1257](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/47759796870) 是 1081 的历史记录，不能替代现在的线上基线。

## 生产数据源边界

- D1/CMS 是产品、Blog、SEO、语言和发布状态真源；R2 是媒体对象真源；GitHub 只保存模板、规则、测试和工作流。
- 生产构建只接受完整鉴权 D1 snapshot。snapshot 存在但产品投影不完整时直接失败。
- 旧 JSON、LO/G 目录适配器仅保留给一次性迁移、离线审计和无 snapshot 单元测试，不能补充或覆盖生产 D1。
- `data/product-editorial-modules.json` 仅保留为一次性 bootstrap payload；认证 snapshot 下缺少 `productEditorial` 会直接失败。

## 验收规则

只有 GitHub main、CI 两个 Job、Pages build-meta、D1 publish revision、代表性 URL 和媒体/多语言回读同时通过，才可更新本文件。后续任何提交都会改变 `sourceRevision`；本文件中的 SHA 只表示对应验收时刻，不能替代实时 `build-meta.json`。

## 禁止的捷径

- 不直接改线上 HTML、静态产物、Cloudflare 缓存或本地旧 snapshot。
- 不用 force-push，不把旧分支或历史审计文件当新的业务入口。
- 新产品、翻译、SEO、Blog 和导航更新必须先写正式 D1/R2 源，再走标准构建与线上回读。

## 当前代码收口证据

- 英文路由正文已按首页、Blog、目录、产品、普通页五类 owner 分开；`site_route_body.py` 只做分发。
- 生产路径使用显式 `BuildContext` / `LocaleRenderContext`；旧全局变量和兼容门面仅服务旧测试、迁移或旧调用方。
- `site-navigation-defaults.json` 仅作为一次性 bootstrap 输入；正式构建的导航展示配置来自 D1，迁移只在目标不存在时插入，绝不覆盖后台已有值。
- `scripts/test_source_buyer_decision_content.py` 与 `scripts/test_blog_listing_single_header.py` 已跟随 canonical owner 更新，避免重构后门禁继续绑定旧文件或旧字符串格式。
- `scripts/test_current_blog_seo.py` 是当前多语言 Blog SEO 正式门禁，已包含已知跨语种坏译文回归；`test_phase2_blog_seo.py` 仅作历史审计。`scripts/test_pages_editor_contract.mjs` 覆盖 D1 自定义路由、未知路由拒绝和非空库不回落旧目录；土语术语回归已接入正式门禁并从 canonical 规则 owner 读取。
- 页面外壳的正式 owner 是 `site_shell_navigation.py`、`site_shell_contact.py`、`site_shell_document.py`；`site_page_shell.py` 只保留兼容导出。
- 产品编辑规则统一由 `product_editorial_registry.py` 暴露；文档/多语言规则统一由 `document_rule_registry.py` 暴露，历史规则文件不再被正式路由直接调用。
- Blog 静态与动态入口共同遵守 `blog_d1_contract.py` 与 `functions/_shared/blog-d1-contract.js`；历史 JSON 只允许迁移和离线审计读取。


## 2026-12-12 | Three B2B procurement guides published to D1/R2

- D1 publishRevision: **1118**; 3 new reviewed source posts and 12 target-locale overrides were written through the generic batch endpoint. Existing rows were preserved by conditional writes; the four non-English indexes were reordered from the same D1 order.
- The guides are [after-sales service policy](https://xuyibottles.com/blog/how-can-distributors-set-a-wholesale-water-bottle-after-sales-service-policy/), [marketplace product data](https://xuyibottles.com/blog/what-should-importers-prepare-before-listing-custom-water-bottles-on-an-online-marketplace/) and [small retail colour-range testing](https://xuyibottles.com/blog/how-should-retailers-test-a-small-water-bottle-color-range-before-reordering/). Each has a distinct B2B buyer question and avoids the immediately preceding sample-comparison, replacement-lid-stock and packing-change themes.
- R2 media: `after-sales-service-policy-20261212.webp`, `marketplace-product-data-20261212.webp`, `retail-color-range-test-20261212.webp`; each is 1200×800 WebP, visually inspected after compression and recorded in `data/blog-cover-editorial-approvals.json` with contextual-image disclosure.
- Each article uses seven substantive English sections, ten checklist items, four FAQ answers, a five-row buyer matrix, three method references and three product links. ES/PT/RU/TR have complete localized titles, descriptions, sections, checklist, FAQ, matrix, evidence labels and product notes; no English fallback was used for these new pages.
- Production readback after [GitHub Actions #1315](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48931627650): sourceRevision=523660b392d3c7a65ed04ca720f99aff83f45d55, publishRevision=1118, generatedAt=2026-12-12T04:38:25.906491+00:00, five published locales, 254 static models, 0 overflow, 2,787 generated files and 164 blog files.
- Online acceptance: 15/15 localized detail URLs returned HTTP 200; each had the required SEO and editorial markers. All five blog lists contained the three new slugs in the same newest-first order; all 15 localized sitemap URLs were present; all three R2 covers returned HTTP 200 with `image/webp`.

## 2026-12-10 | Three B2B procurement guides published to D1/R2

- D1 publishRevision: **1110**; the three new published slugs and 12 reviewed locale overrides were written through the generic CMS batch endpoint. Existing rows were preserved by conditional writes.
- R2 media: retail-water-bottle-peg-hook-display-trial.webp, seasonal-wholesale-water-bottle-storage-check.webp, water-bottle-supplier-change-notice-review.webp; all three were visually reviewed as 1200x800 WebP and read back as HTTP 200 with image/webp.
- The three guides cover a peg-hook store trial, a seasonal stored-stock release decision and supplier change-notice approval. The static build uses the corrected D1 evidence fields and approved reference origins.
- Production readback after [GitHub Actions #1302](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48446926131): sourceRevision=e513eb4b9db5e2e3701241064885ee24e68055ec, publishRevision=1110, generatedAt=2026-12-10T01:18:56.172277+00:00, five published locales, 254 static models, 0 overflow, 2,751 generated files and 158 blog files.
- Online acceptance: 15/15 EN/ES/PT/RU/TR detail URLs returned HTTP 200; each had 7 article sections, 4 FAQ details, 3 product links, 3 related guides, one primary-evidence block, self-canonical and six hreflang links. All five blog lists contained all three new slugs; all 15 localized sitemap URLs were present; all three R2 covers returned HTTP 200 with the correct MIME. The 35 linked product pages for models 501, 502, 507, 509, 510, 5247 and 5248 also returned HTTP 200 in all five locales.
- Runs #1299-#1301 failed closed on missing evidence fields or unsupported reference origins; no deployment occurred from those attempts. The problems were corrected in D1/CMS and the source batch, then #1302 passed build-and-validate and deploy-and-verify.


## 2026-12-11 | Three B2B procurement guides published to D1/R2

- D1 publishRevision: **1116**. The three source posts and 12 reviewed locale overrides are present in the canonical D1 snapshot; the three source `product_notes` records were corrected to the canonical section/SKU/label/text shape without changing the article URLs or publication dates.
- R2 media: `wholesale-sample-comparison-variants-20261211.webp`, `replacement-lid-stock-planning-20261211.webp`, `packing-change-approval-20261211.webp`; all are compressed 1200x800 WebP objects and returned HTTP 200 with `image/webp`.
- The guides cover variant-safe sample comparison, replacement-lid stock planning and packing-change approval. Each article uses a distinct buyer question, seven substantive sections, a ten-item checklist, four FAQs, a four-row buyer decision matrix, three evidence sources and three traceable product references.
- Production readback after [GitHub Actions #1311](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/48685621368): sourceRevision=f0060c9d7b8876992507b6ad882411873a7be107, publishRevision=1116, generatedAt=2026-12-11T00:56:28.013020+00:00, five published locales, 254 static models, 0 overflow, 2,769 generated files and 161 blog files.
- Online acceptance: 15/15 EN/ES/PT/RU/TR detail URLs returned HTTP 200; each had one H1, self-canonical, six hreflang links, FAQPage JSON-LD, seven article sections and three product links. All five blog lists contained all three new slugs; all 15 localized sitemap URLs were present; all three R2 covers returned HTTP 200 with the correct MIME and localized ALT text.
- Build-and-validate and deploy-and-verify both succeeded. The release also completed the standard second clean rebuild and live verification; no browser publishing or direct static HTML edits were used.

## 2026-12-13 | Three B2B procurement guides published to D1/R2

- D1 publishRevision: **1120**. The three source posts and 12 reviewed locale translations were written through the generic batch publisher; the production snapshot advanced from 1119 to 1120 without changing existing Blog publication dates or URLs.
- Topics: measurement-marked bottle approval, carry-handle use-case testing, and multilingual packaging-label handoff. Each source article has seven substantive sections (all over 650 characters), ten checklist items, four authored FAQ objects, a five-row buyer matrix, three evidence references, three contextual product links and three related guides. The three topics were checked against the full 163-post published D1 catalog before writing.
- Reviewed media: measurement-marked-bottle-bulk-check-20261213.webp, bottle-carry-handle-wholesale-test-20261213.webp, and multilingual-bottle-label-handoff-20261213.webp; each is 1200x800 WebP, 30–350 KB, and the exact production bytes match the reviewed SHA-256 recorded in data/blog-cover-editorial-approvals.json.
- Production readback after [GitHub Actions #1320](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/49059655992): sourceRevision=03fd4bbb661965a3c82f8fa0bd03cb86594f9e2f, publishRevision=1120, generatedAt=2026-12-13T03:07:47.482597+00:00, five published locales, 254 static models, 0 overflow, 2,805 generated files and 167 Blog files.
- Online acceptance: 15/15 EN/ES/PT/RU/TR detail URLs returned HTTP 200. Every page had one title, one H1, self-canonical, six hreflang links, FAQPage JSON-LD, seven article sections, three product links and three related-guide cards; the article FAQ block contained four visible FAQ details. All five Blog lists contained the three new slugs in the same newest-first order (multilingual labels, carry handles, measurement marks); all 15 localized sitemap URLs were present with lastmod 2026-12-13.
- All three public R2 media URLs returned HTTP 200 with image/webp; production byte counts and SHA-256 matched the reviewed files. No browser publishing or direct static HTML editing was used.

## 2026-12-14 | Three B2B procurement guides published

- **Production workflow:** GitHub Actions [run #1323](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/49187601979), with `build-and-validate` and `deploy-and-verify` both successful.
- **Source/deployment revision at content release:** `0db441cdf5ee4a2025d0fe06962310922bbdd8fe`.
- **D1:** Blog batch `2026-12-14-b2b-procurement-guides` published from revision 1121 to **1122**; 3 English posts plus 12 configured-locale translations, 169 published Blog records after the write. R2 media was uploaded and SHA-verified before the D1 commit.
- **Published English guides:** [neck finish and cap thread before a bulk order](https://xuyibottles.com/blog/what-should-buyers-confirm-about-water-bottle-neck-finish-and-cap-thread-before-a-bulk-order/), [distributor stability testing before a wholesale order](https://xuyibottles.com/blog/how-should-distributors-test-reusable-water-bottle-stability-before-a-wholesale-order/), and [surface finish and scratch acceptance before production](https://xuyibottles.com/blog/what-should-importers-define-for-water-bottle-surface-finish-and-scratch-acceptance-before-production/).
- **Content scope:** 7 substantive sections, 10 buyer checks, 4 FAQs, a 5-row decision matrix, 3 evidence references, 3 contextual product links and 3 related guides per article; no invented MOQ, price, lead time, certification, customer, factory or test claims.
- **Media:** 1200×800 WebP covers, 91,412 / 106,390 / 104,730 bytes; SHA-256: `11114bea8ddba045c0f06ef89ab2be1079b9c71819dcea41707d0d0029def581`, `5a4f55bda69418f4fd390df9556a6947b76614d2b5d1d2cee3853e65ba210f3d`, `76403ec37cf5544d5636f84f3129fea2c554310a7e70abeed903449daf8592a3`.
- **Independent online readback:** 15/15 locale detail URLs HTTP 200 with one H1, self-canonical, six hreflang values, FAQPage JSON-LD, seven article sections, three product links, three related links and four visible FAQs; all five Blog lists show newest-first order; 15/15 sitemap URLs have `2026-12-14` lastmod; all three public R2 covers return `image/webp` with matching SHA.
- **Build meta at verification:** `publishRevision=1122`, `staticModelCount=254`, `fileCount=2823`. Search-engine indexing or ranking is not claimed.

## 2026-12-15 | Three B2B procurement guides and multilingual correction

- **Production workflow:** GitHub Actions [run #1329](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/49437742551); `build-and-validate` and `deploy-and-verify` both succeeded, including the second clean rebuild, Pages deployment and live revision fence.
- **Source/deployment revision at this release:** `f1fcd0d649630654fb51829965ee9b213127f6c0`; the reviewed correction record is `data/reviewed-blog-batches/2026-12-15-b2b-translation-correction.json`.
- **D1:** Three new English articles plus 12 configured-locale translations were published at revision 1124. A guarded CMS `bulk-update` then corrected only the FAQ and buyer-decision-matrix blocks for the 12 ES/PT/RU/TR pages, advancing D1 to **1125**. Existing titles, descriptions, publication dates,正文、封面、产品内链、相关阅读和列表顺序 were preserved.
- **Published English guides:** [wholesale water bottle specification sheet](https://xuyibottles.com/blog/what-should-buyers-put-in-a-wholesale-water-bottle-technical-specification-sheet-before-requesting-quotes/), [supplier capability questionnaire](https://xuyibottles.com/blog/how-should-importers-use-a-water-bottle-supplier-capability-questionnaire-before-an-oem-order/) and [conference delegate kit sourcing](https://xuyibottles.com/blog/what-should-conference-organizers-confirm-before-ordering-custom-water-bottles-for-delegate-kits/).
- **Content scope:** Each article has seven substantive English sections, ten buyer checks, four FAQs, a five-row decision matrix, three evidence references, three contextual product links and three related guides. The four target locales received localized FAQ questions/answers and localized decision-matrix titles, headings and rows; no English fallback remains in those blocks.
- **Media:** `wholesale-water-bottle-spec-sheet-oem-quote-20261215.webp` 95,474 bytes, SHA-256 `7338121c8e4d20994424249560137cb6d0ea8d63e481e06efe28b4c1ba6a9030`; `water-bottle-supplier-capability-questionnaire-20261215.webp` 120,802 bytes, SHA-256 `27329bc1c7a055d5ec1b77b403e3fa29c58f3deff2f23beaceb01fdc924ee735`; `conference-delegate-water-bottle-kit-sourcing-20261215.webp` 109,646 bytes, SHA-256 `978efae1e95f4724ceaeea2dcd3648b45eff0b5a41d172e7b979f780733de195`.
- **Final online readback:** sourceRevision=`f1fcd0d649630654fb51829965ee9b213127f6c0`, publishRevision=`1125`, five locales, 254 static models, 0 overflow and 2,841 generated files. 15/15 detail pages, 5/5 Blog lists and 15/15 sitemap URLs passed; every detail had one H1, self-canonical, six hreflang links, FAQPage JSON-LD, seven article sections, four visible FAQs, three product links and three related-guide cards. All three R2 covers returned HTTP 200, `image/webp`, and exact reviewed SHA-256 bytes. Search-engine indexing or ranking is not claimed.
- **Publishing boundary:** no browser publishing, Google translation API, direct static HTML edit, direct D1 SQL or duplicate R2 upload was used. The multilingual correction used the existing authenticated CMS page-translation endpoint with pre-write readback and guarded scope.

