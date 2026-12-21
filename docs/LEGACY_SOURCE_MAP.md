# XUYI 历史与兼容输入清单

版本：2026-12-02

这不是新的业务数据源，也不允许用它覆盖 D1。它只回答一个问题：为什么仓库里
仍然存在带日期、phase、baseline、reviewed、curated 名称的文件，以及在确认迁移
前哪些文件不能移动或删除。

## 正式线上真源

当前四字段发布记录（Pages sourceRevision、publishRevision、generatedAt、Actions run）
只维护在 [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md)。本文件中的日期、提交和 run
只表示历史迁移证据，不能被当作当前线上基线；接手者必须先回读线上
`build-meta.json` 再操作。

| 领域 | 正式来源 | 仓库文件的角色 |
| --- | --- | --- |
| 产品业务字段、Blog 状态/正文、语言与翻译审核 | Cloudflare D1/CMS | `_local_ops/build-snapshot.json` 只用于本次受审构建，不能当生产库 |
| 媒体对象 | Cloudflare R2 | `assets/` 是构建所需的已审核副本或生成输入，不是替代 R2 的业务库 |
| 模板、渲染器、门禁 | GitHub | 源码和测试必须通过正式工作流发布 |
| 公开结果 | Cloudflare Pages | `dist/` 只允许被干净构建生成，不得手动编辑 |

## 当前仍保留但不参与正式运行时构建的历史输入

这些文件只允许由一次性迁移、离线审计或历史测试读取，不能再作为线上 Blog/产品发布清单、静态回退或动态路由数据源：

- `data/archive/blog-migration-20261202/blog-guides-01..07.json` 与 `functions/_shared/blog-migration-archive.js`：一次性 Blog 迁移和离线完整性审计输入；运行时由 D1 snapshot 提供发布行。分片仅为受限仓库/API 传输的完整性，不是新的线上数据源。
- `data/blog-inline-edits-reviewed-part*.json`、`data/blog-product-proof-source.json`：一次性多语正文迁移的旧值/哈希 guard；不得被静态构建读取。
- `data/editorial-evidence.json`、`data/blog-buyer-decision-tables.json`、`data/blog-depth-evidence-en.json`、`data/blog-deep-research-part*.json`：一次性把证据、表格和深度字段写入 D1 的迁移输入；运行时只读 D1 字段。
- `data/blog-cover-overrides.json`、`data/blog-photo-corrections.json`、`data/gpt-reviewed-shaker-hd-20261013.json`、`data/search-intent-three-landing-roles.json`：一次性媒体/标题迁移输入；运行时使用 D1 的 `cover`、`coverAlt`、`title`、`description`。
- `data/product-editorial-modules.json`：一次性 D1 bootstrap payload，包含已审核的买家引导、事实模块和条件基线；正式构建从 D1 snapshot 的 `productEditorial` 读取。`product_editorial_source.py` 只有在无认证 snapshot 的离线测试，或工作流明确登记 `XUYI_PRODUCT_EDITORIAL_MIGRATION_PENDING=true` 的首发 bootstrap 阶段才读取它。原始 `phase/baseline/reviewed` 文件已移动到 `data/archive/product-editorial-20261202/`，只用于回滚审计。
- `data/factory-catalog-manifest-2026-11-03.json` 与对应 `scripts/fixtures/`：当前工厂目录导入和图片契约的固定输入；替换前必须完成 D1/R2 对照迁移。
- `data/products.json`、`data/excel-images.json`、`data/lo-products.json`、`data/gallery-reference-products.json`：完整 D1 目录投影迁移前的兼容输入。它们只能由 `catalog_legacy_adapter.py` 的显式迁移 fallback 和 `scripts/export_d1_catalog_migration.py` 读取，不能作为新产品、后台目录或正式发布的第二真源；`catalog_repository.py` 只选择 D1 或该适配器，`catalog_view_model.py` 只做兼容导出。

## 历史产品全目录 D1 迁移结果（2026-12-06；非当前基线）

生产 D1 目录投影已完成并通过线上验收：xuyi_product_catalog 为 254 个已发布型号，xuyi_catalog_categories 为 7 个分类；16 个 LO/G 身份、图片引用、分类和产品字段均已写入 D1。xuyi_product_content 仍保存 238 条可编辑产品正文，产品 SEO 与多语译文由 D1/CMS 提供。

正式发布 run `47574790489` 使用生产代码提交 `0a2d7967845e91e75e8bc398cf1db2a92c305e8b`，两次干净构建、主门禁、Pages 部署和线上回读均通过；publishRevision=1074，产品来源为 cloudflare-d1:xuyi_product_catalog+xuyi_product_content，产品编辑模块已通过 `site_state.product_editorial_modules` 条件迁移进入 D1。因此生产构建已不再需要旧目录或产品编辑 JSON 作为正式来源。

data/products.json、data/excel-images.json、data/lo-products.json、data/gallery-reference-products.json、catalog_legacy_adapter.py 继续保留，但职责已收窄为一次性迁移、离线审计和无 snapshot 的单元测试。只要构建 snapshot 存在，目录投影不完整就直接失败，不允许回退或拼接旧目录。未来若要删除这些文件，仍需独立的依赖审计和回归，不在本次顺手删除。

- `data/archive/product-editorial-20261202/*baseline*.json`、`*hashes*.json`：历史防覆盖证据的可回滚归档；当前构建只读取统一 bundle，不得把归档文件当作新的业务字段写回线上。

## 只能在迁移完成后处理的项目

只有同时满足以下条件，才允许将某个历史输入移入 `archive/` 或删除：

1. `rg` 确认没有生产脚本、Functions、工作流或门禁读取它；
2. 对应的 D1/R2 正式记录已存在并通过线上回读；
3. 干净构建前后 URL、内容、图片引用和 hreflang 均一致；
4. 有条件式、可回滚的迁移记录和删除原因；
5. 项目圣经和本清单同步更新。

在这些条件完成前，保留文件比“看起来干净”更安全。禁止创建新的日期批次文件；新内容必须进入 D1/CMS，新的模板规则进入共享源模块和测试。





