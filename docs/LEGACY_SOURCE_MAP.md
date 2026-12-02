# XUYI 历史与兼容输入清单

版本：2026-12-02

这不是新的业务数据源，也不允许用它覆盖 D1。它只回答一个问题：为什么仓库里
仍然存在带日期、phase、baseline、reviewed、curated 名称的文件，以及在确认迁移
前哪些文件不能移动或删除。

## 正式线上真源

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
- `data/product-editorial-modules.json`：当前唯一的产品编辑模块源，包含已审核的买家引导、事实模块和条件基线；由 `product_editorial_source.py` 统一读取。原始 `phase/baseline/reviewed` 文件已移动到 `data/archive/product-editorial-20261202/`，只用于回滚审计，不参与正式构建。
- `data/factory-catalog-manifest-2026-11-03.json` 与对应 `scripts/fixtures/`：当前工厂目录导入和图片契约的固定输入；替换前必须完成 D1/R2 对照迁移。
- `data/archive/product-editorial-20261202/*baseline*.json`、`*hashes*.json`：历史防覆盖证据的可回滚归档；当前构建只读取统一 bundle，不得把归档文件当作新的业务字段写回线上。

## 只能在迁移完成后处理的项目

只有同时满足以下条件，才允许将某个历史输入移入 `archive/` 或删除：

1. `rg` 确认没有生产脚本、Functions、工作流或门禁读取它；
2. 对应的 D1/R2 正式记录已存在并通过线上回读；
3. 干净构建前后 URL、内容、图片引用和 hreflang 均一致；
4. 有条件式、可回滚的迁移记录和删除原因；
5. 项目圣经和本清单同步更新。

在这些条件完成前，保留文件比“看起来干净”更安全。禁止创建新的日期批次文件；新内容必须进入 D1/CMS，新的模板规则进入共享源模块和测试。
