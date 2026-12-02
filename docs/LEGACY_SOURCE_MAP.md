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

## 当前仍参与正式构建的兼容输入

这些文件目前有明确的读取方，不能仅凭文件名归档：

- `data/blog-guides.json`：旧 Blog 编辑内容的静态兼容回退；现在由 `blog_view_model.py` 统一合并，D1 已发布内容优先，不能作为线上 Blog 数量或状态判断。只要当前 snapshot 有已发布 D1 Blog，source-only slug 不再生成公开详情路由或列表卡片；文件仍保留到对应内容完成 D1/R2 迁移。
- `data/blog-inline-edits-reviewed-part*.json`：已审核的 Blog 源渲染补充；由 `blog_editorial_inline.py` 读取。
- `data/blog-deep-research-part*.json`、`data/blog-depth-evidence-en.json`：已审核的证据与深度内容；由 `blog_editorial.py` 读取。
- `data/phase2-*` 至 `data/phase8-*`、`data/product-*-phase*.json`：产品多语正文、事实模块和兼容基线；由 `sku_unique_openings_phase2.py`、`sku_factual_sections.py` 等正式模块读取。
- `data/factory-catalog-manifest-2026-11-03.json` 与对应 `scripts/fixtures/`：当前工厂目录导入和图片契约的固定输入；替换前必须完成 D1/R2 对照迁移。
- `data/*baseline*.json`、`data/*hashes*.json`：防止重建覆盖人工内容的证据，不得当作新的业务字段写回线上。

## 只能在迁移完成后处理的项目

只有同时满足以下条件，才允许将某个历史输入移入 `archive/` 或删除：

1. `rg` 确认没有生产脚本、Functions、工作流或门禁读取它；
2. 对应的 D1/R2 正式记录已存在并通过线上回读；
3. 干净构建前后 URL、内容、图片引用和 hreflang 均一致；
4. 有条件式、可回滚的迁移记录和删除原因；
5. 项目圣经和本清单同步更新。

在这些条件完成前，保留文件比“看起来干净”更安全。禁止创建新的日期批次文件；新内容必须进入 D1/CMS，新的模板规则进入共享源模块和测试。
