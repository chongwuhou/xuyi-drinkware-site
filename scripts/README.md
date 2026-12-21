# scripts 目录说明

## 日常标准入口

```text
python scripts/preflight.py
python scripts/fetch_build_snapshot.py
python scripts/build_release.py
python scripts/test_release.py
python scripts/test_repository_hygiene.py
python scripts/test_architecture_boundaries.py
```

根据改动范围再运行多语言、Blog、产品、媒体、路由和 API 回归测试。生产发布只能使用标准构建生成的 `dist/`，不能直接发布仓库根目录。

## 当前职责边界

- `build_release.py`：从 D1/CMS 快照和共享源生成干净静态发布包。
- `release_context.py`：只解析并校验一次发布的项目身份、D1 快照和输出环境；不渲染、不部署。
- `release_stages.py`：承接清理/构建、静态资源、redirect、headers 和文件预算副作用；`build_release.py` 只做校验、编排和元数据收口。
- `../build_context.py`：只提供一次构建的 `BuildContext`；`site_context.py` 仅为旧调用保留兼容导出，旧的模块级字典只是测试/兼容投影。
- `../site_page_builders.py`：英文页面组合；`../site_build_pipeline.py`：英文构建顺序、robots、sitemap 与 manifest；根目录 `build.py` 只是稳定命令入口。
- `../site_route_pipeline.py`：英文路由、正文覆盖和领域正文阶段；`../site_route_finalize.py`：canonical、OG、Schema、媒体、hreflang 等最终文档收口。前者不再承载最终文档阶段，后者不读取 D1、不写文件。
- `../site_route_enrichment.py`：按固定顺序调用来源审核、媒体、SEO、内链和信任增强规则；不要在 `site_route_pipeline.py` 或 finalizer 中重新散落添加历史规则。
- `fetch_build_snapshot.py`：读取已鉴权的 XUYI D1/CMS 快照，不向其他项目写入。
- `render_locales.py`：读取 D1 snapshot 的语言入口；`locale_route_body.py` 负责单路由正文，
  `locale_route_renderer.py` 只负责循环和写入，`locale_route_document.py` 负责最终文档收口。
- `locale_build_context.py`：一次本地化发布的显式资源上下文；`locale_route_source.py`：只做多语言单路由的通用 D1 字段预处理；`locale_editorial_rules.py` 只由 `repair_localized_source.py` 调用，负责一次性、条件写入 D1 的语言/slug 专项迁移；`locale_route_renderer.py` 只做来源/正文编排，`locale_route_document.py` 负责最终文档收口，内容/metadata/media 规则分别在对应 stage 模块。
- `locale_translation_sources.py`：只收集 D1 译文和已审核产品原生译文到内存；已有译文优先，不写 D1 或 `dist/`。
- `catalog_capacity.py`、`catalog_source_facts.py`、`catalog_seo.py`、`catalog_enrichment.py`：产品容量/来源事实、SEO 和正文增强的 canonical owners。`source_catalog_capacity_oz.py` 仅为旧脚本兼容门面。
- `functions/_shared/catalog-registry.js`：后台 API 的产品/页面身份适配器；D1 记录优先，旧 `legacy-catalog-compat.js` 只作为集中隔离的迁移兜底。
- `catalog_repository.py`：静态构建的产品目录唯一读取入口；生产 `CATALOG_SOURCE=d1`，旧 JSON/LO/G 只经 `catalog_legacy_adapter.py` 用于迁移门槛前的离线兼容。
- `site_route_enrichment.py` 与 `scripts/enrichment_*.py`：英文/多语公共源增强规则的唯一正式入口；旧 `reviewed_*`、`repair_*` 和批次命名文件只保留兼容导出，不得被新运行时代码导入。
- `test_*.py`、`test_*.mjs`：回归、隔离和审计门禁，不得把测试 fixture 写入生产。
- `publish_daily_product_reviews.py` 与 `run_publish_scheduler.py`：当前调度/评价链路的专用入口，只有对应 workflow 和授权条件满足时才运行。
- Blog 批量发布、翻译修复、图片批次和 SEO 批次统一使用当前通用 D1/CMS API；按日期拆分的一次性入口已经移除，禁止重新创建。
- `publish_blog_batch.py` 仅是四阶段编排器；`blog_batch_input.py` 负责 D1 语种读取、输入/内容契约和媒体准备，`blog_batch_render.py` 负责纯 HTML，`blog_batch_transport.py` 负责 R2/D1 网络提交。任何人工或 AI 发布都只能走这个入口。
- 翻译按 `translation-schema/settings/source/jobs/approval/runner/provider` 分域；`translation.js` 只保留旧调用兼容导出，新 API 不得再导入它。
- 任何脚本不得直接修改 `dist/`、线上 HTML 或 R2 缓存来替代源模板、D1/CMS 或 R2 正式修改。
- `test_architecture_boundaries.py` 保护构建上下文、显式导入、项目身份和 Blog 默认静态入口，防止后续整顿又退回隐式耦合。
- 产品编辑引导和事实模块的 canonical owners 是根目录 `product_editorial_openings.py`、`product_factual_sections.py`；旧 `sku_*` 文件不允许新增生产依赖。
- 历史文件名只允许出现在 `data/archive/`、迁移脚本、审计测试或兼容门面；新的运行时代码必须使用
  `catalog_repository.py`、`build_context.py`、`blog_view_model.py` 和对应的领域 stage。不要为了“看起来更短”删除仍被旧数据迁移或回滚需要的兼容层。

## 产品目录全量 D1 迁移

完整目录的 D1 投影由 `functions/api/admin/catalog-migration.js` 写入
`xuyi_product_catalog` 和 `xuyi_catalog_categories`。一次性 payload 只能由
`export_d1_catalog_migration.py` 从鉴权 snapshot 生成：

```text
设置 XUYI_BUILD_SNAPSHOT 为本次鉴权 D1 snapshot
python scripts/export_d1_catalog_migration.py  # stdout 作为 API 请求体，不提交仓库
```

这个 payload 不是正式构建输入，不能提交为新的业务源；通过已认证后台请求发送到
`/api/admin/catalog-migration` 后，必须检查产品/分类读回、重新取 snapshot，再做两次
干净构建。没有 `XUYI_BUILD_SNAPSHOT` 时 exporter 会拒绝运行，避免只导出旧文件中的
101 个兼容型号。迁移接口只新增、不覆盖，任一已有值不一致都会整批停止。

`test_repository_hygiene.py` 会阻止已清理的一次性发布入口和日期批次脚本重新进入仓库。若确实需要新能力，先扩展通用入口、字段所有权、幂等条件、回滚方式和回归测试，再接入 workflow。

2026-12-04 已完成首次完整目录投影：`xuyi_product_catalog` 读回 254 个已发布型号，
`xuyi_catalog_categories` 读回 7 个分类。后续构建以这两张 D1 表为目录真源；旧 JSON/LO/G
文件只允许迁移和审计读取，不得恢复为正式运行时目录。

## 测试顺序与隔离

完整分层、每层目的和失败处理见 [`docs/TEST_SUITES.md`](../docs/TEST_SUITES.md)。

- 不得把所有 `test_*.py` 并发执行，或按文件名无条件串行执行。部分 E2E 测试会临时替换 `_local_ops/build-snapshot.json` 并重建 `dist/`；多个测试同时运行会互相覆盖快照，产生大量假失败。
- 先运行源代码门禁，再运行一次 `build_release.py`，然后运行 `test_release.py` 及依赖 `dist/` 的回归。会修改快照或产物的合成 E2E 测试必须单独运行，结束后确认快照恢复并重新构建。
- `build_release.py` 没有 D1 snapshot 会直接失败；生产发布前先运行 `fetch_build_snapshot.py`。需要无数据库的单元测试时运行 `build.py` 或相应 fixture 测试，不得把它当生产发布。
- 看到大量“缺少 dist 文件”时，先检查前一个测试是否清理了产物；不能把级联缺失当成全站数据丢失，也不能用修改 D1/静态页面的方式绕过测试。


