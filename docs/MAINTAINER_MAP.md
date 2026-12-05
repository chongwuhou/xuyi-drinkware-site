# XUYI 维护者地图

这是一页式接手说明。它只描述当前正式代码边界，不把历史方案或聊天结论当作入口。
当前基线、分支和迁移状态先看 [`CURRENT_STATE.md`](CURRENT_STATE.md)。

## 先记住数据流

```text
D1/CMS（产品、Blog、语言、发布状态） + R2（媒体）
        ↓ 受审 snapshot / 引用
GitHub 源码（模板、owner 模块、测试、workflow）
        ↓ 两次干净构建
Cloudflare Pages 静态产物
        ↓ 仅显式 dynamic 时的备用读取
Pages Functions
```

`dist/`、线上 HTML 和 R2 缓存都是结果，不是修复入口。

## 正式入口和职责

| 任务 | 正式 owner | 维护规则 |
| --- | --- | --- |
| 产品目录和 D1 覆盖 | `catalog_repository.py` → `catalog_d1_projection.py` | 生产 `CATALOG_SOURCE` 必须为 `d1`；D1 模式不加载旧 JSON/LO/G 适配器；旧源只经 `catalog_legacy_adapter.py` 进入迁移/离线边界；不要在渲染器复制产品源表 |
| 后台产品/页面身份注册 | `functions/_shared/catalog-registry.js` | 先读 D1 产品/页面记录；旧 `legacy-catalog-compat.js` 只能作为集中隔离的迁移兜底 |
| 产品容量、单位和来源事实 | `scripts/catalog_capacity.py`、`scripts/catalog_source_facts.py` | mL 是事实，oz 只按审核 size class/approximate 输出 |
| 产品 SEO、H1、meta | `scripts/catalog_seo.py` | D1 人工值优先；旧入口只兼容，不再接新调用 |
| 产品正文/卡片增强 | `scripts/catalog_enrichment.py` | 只在源渲染阶段组合，不改生成 HTML |
| 产品编辑引导 | `product_editorial_openings.py` → `product_editorial_source.py` | 生产从 D1 `site_state.product_editorial_modules` 读取；`data/product-editorial-modules.json` 仅允许一次性 bootstrap，D1 条件写入且人工值优先 |
| 产品事实模块/FAQ | `product_factual_sections.py` | 统一聚合 90 个已审核 SKU；旧 `sku_factual_sections.py` 只是门面 |
| 英文页面组件 | `site_page_builders.py` | 只负责页面组合和局部组件 |
| 英文构建编排 | `site_build_pipeline.py` | 负责 URL 顺序、robots、sitemap、manifest 和发布统计 |
| 构建输入上下文 | `build_context.py`、`scripts/release_context.py` | 快照、输出目录、项目身份和发布环境统一由显式 context 解析；`site_context.py` 仅兼容导出，禁止新模块导入 |
| 发布阶段副作用 | `scripts/release_stages.py` | 负责清理/构建/静态资源、redirect、headers 和文件预算；`build_release.py` 只做校验、编排和元数据收口 |
| 英文路由入口与头部覆盖 | `site_route_pipeline.py` | 负责路由识别、D1 头部覆盖和最终编排，不直接堆放领域正文阶段 |
| 英文路由正文阶段 | `site_route_body.py` | 负责 `<main>` 内 D1 正文覆盖、Blog/产品/目录正文阶段；不负责 canonical、Schema、媒体或写文件 |
| 英文文档最终收口 | `site_route_finalize.py` | 负责 canonical、OG、Schema、媒体、hreflang 和写前最终变换；不加载 D1、不写文件 |
| 英文源增强规则顺序 | `site_route_enrichment.py` | 统一管理历史审核/修复规则的顺序；规则文件仍可单独审计，但路由主流程不直接依赖它们 |
| 稳定命令入口 | `build.py` | 只转发 `generate()`，不要再放业务逻辑 |
| 多语言快照/资源 | `scripts/locale_build_context.py`、`scripts/locale_release_pipeline.py` | 语种从 D1/config 读取，不写死数量；一次发布显式创建 `LocaleRenderContext` |
| 多语言翻译源收集 | `scripts/locale_translation_sources.py` | 只收集 D1 译文和已审核产品原生译文到内存；已有翻译优先，不写 D1/dist |
| 多语言单路由来源预处理 | `scripts/locale_route_source.py` | 只处理通用 D1 字段和列表来源；不能写 D1 或 dist |
| 多语言源数据迁移规则 | `scripts/locale_editorial_rules.py`、`scripts/repair_localized_source.py` | 只在发布前/部署后以精确旧值条件写入 D1；生产渲染不得再次执行，人工值不匹配时拒绝覆盖 |
| 多语言路由正文阶段 | `scripts/locale_route_body.py` | 只负责逐路由正文规则；不写 D1/dist，不负责最终 metadata |
| 多语言路由循环与写入 | `scripts/locale_route_renderer.py` | 只负责逐路由取源、调用正文/文档阶段和写入 |
| 多语言文档最终收口 | `scripts/locale_route_document.py` | 只负责 chrome、canonical/metadata、schema、SEO/media 收口和返回 HTML；不依赖隐式资源全局 |
| 定时发布表结构/策略 | `functions/_shared/publish-scheduler-schema.js`、`publish-scheduler-policy.js` | schema、时区、配额规则独立维护 |
| 定时任务领取 | `functions/_shared/publish-scheduler-tasks.js` | 任务 CRUD 和 due claim |
| Blog 定时发布 | `functions/_shared/publish-scheduler-blog.js` | 正文+所有 D1 publishReady 语种一致性门禁 |
| 旧定时入口 | `functions/_shared/publish-scheduler.js` | 只做导出兼容，不放 SQL 或业务实现 |
| Blog 批量发布 | `scripts/blog_batch_input.py`、`scripts/blog_batch_render.py`、`scripts/blog_batch_transport.py` | `scripts/publish_blog_batch.py` 只编排 validate → render → R2 → D1；任何失败不得提前写入 |
| 翻译队列与审批 | `functions/_shared/translation-schema.js`、`translation-settings.js`、`translation-jobs.js`、`translation-approval.js`、`translation-runner.js`、`translation-provider.js` | 每个模块只有一个职责；`translation.js` 仅兼容导出 |
| Blog D1 记录与校验 | `functions/_shared/blog-cms-records.js` | 表结构、规范化、读取和可编辑草稿；不读历史 JSON |
| Blog 正文与编辑证据 | `functions/_shared/blog-cms-editorial.js`、`blog-cms-render.js` | 只消费 D1 已保存字段，不能在渲染器补历史内容 |
| Blog 列表/页面收口 | `functions/_shared/blog-cms-index.js`、`blog-cms-page.js` | 列表按 D1 顺序；metadata/schema 与正文同一 D1 记录 |
| 后台页面首装兼容目录 | `functions/_shared/legacy-page-catalog.js` | 仅在 `site_pages` 尚无记录时提供旧页面默认项；已有 D1 页面记录优先，不能新增业务项 |

## 兼容门面

以下文件可以被旧脚本/测试导入，但正式代码禁止新增依赖：

- `site_renderer.py`
- `site_page_pipeline.py`
- `functions/_shared/legacy-catalog-compat.js`
- `functions/_shared/legacy-page-catalog.js`
- `scripts/reviewed_*.py`、`scripts/repair_*.py`、`scripts/apply_gpt_reviewed_shaker_hd.py`、`scripts/curated_buyer_seo_round2.py`、`scripts/reviewed_media_slot_guard.py`
- `scripts/source_catalog_capacity_oz.py`
- `sku_unique_openings.py`
- `sku_unique_openings_phase2.py`
- `sku_factual_sections.py`
- `functions/_shared/publish-scheduler.js`

新增功能必须导入上表中的 canonical owner。运行时代码和新的回归门禁也必须直接读取 canonical owner；兼容门面只服务旧调用，不能成为新断言的目标。`legacy-catalog-compat.js` 和 `legacy-page-catalog.js` 不是新增产品、路由或语言的正式入口；历史命名的 `reviewed_*`、`repair_*` 等文件只保留兼容导出，正式渲染必须使用 `enrichment_*` owner。迁移职责时必须在同一提交中同步更新实现、测试和文档。`python scripts/test_architecture_boundaries.py` 会阻止新的门面依赖和重新集中职责。

## 兼容层弃用台账

| 兼容入口 | 唯一正式 owner | 当前允许调用者 | 删除条件 |
| --- | --- | --- | --- |
| `site_renderer.py`、`site_page_pipeline.py` | `site_route_pipeline.py`、`site_build_pipeline.py` | 旧测试、旧脚本 | 全部旧测试迁移到 owner，且 CI 无兼容导入 |
| `functions/_shared/blog-cms.js` | `blog-cms-records.js`、`blog-cms-editorial.js`、`blog-cms-render.js`、`blog-cms-index.js`、`blog-cms-page.js` | 旧 Functions/旧测试 | 旧入口调用清零并通过 API 合同回归 |
| `functions/_shared/publish-scheduler.js`、`functions/_shared/translation.js` | 各自 schema/policy/tasks/domain/provider owner | 旧脚本、旧测试 | 旧入口调用清零并保留迁移日志 |
| `catalog_legacy_adapter.py`、`legacy-catalog-compat.js` | D1 catalog projection / `catalog_repository.py` | 显式迁移、离线审计 | D1/R2 依赖审计、回滚评估和历史路由验收完成 |
| `reviewed_*`、`repair_*`、`phase*`、`round2*` | D1 条件迁移或 `enrichment_*` owner | 一次性迁移、审计 | 无生产调用、归档证据完整、删除前可恢复 |

此表是弃用边界，不是删除授权。删除前必须满足对应条件、保留本地可恢复备份，并重新跑源码门禁、双构建和线上回读。

## 不能误判的剩余边界

- `scripts/locale_route_renderer.py` 已抽出 D1 字段预处理、正文和最终文档收口；后续新增规则应放入 `locale_route_source.py`、`locale_route_body.py` 或对应 stage，不能再向路由循环堆分支。
- `scripts/build_release.py` 必须消费鉴权 D1 snapshot；没有 snapshot 时 fail-closed。`build.py` 仅供无数据库单元测试，不是生产发布入口。
- `assets/admin-content.js` 保持一个浏览器入口，内部按后台内容控制器的单一加载/保存会话工作；不把它机械拆成多个网络入口，避免改变现有 admin HTML 的加载契约。接口合同由 Pages Function 测试和后台回归门禁保护。原先混合职责的 `blog-cms.js` 已拆成记录、编辑证据、正文渲染、列表和页面收口模块，旧文件现在只保留兼容导出。
- `phase*`、`baseline`、`reviewed` 只允许作为统一 bundle 的数据标识或归档审计标识；不能恢复成新的运行时 Python/JS 入口。
- “两次构建成功”只证明源码可重复，不等于已经部署；生产完成仍需 CI、Pages build-meta、publish revision、D1/R2 和线上 URL 回读。

## 新接手者最短流程

1. 读 `AGENTS.md`、`PROJECT_CHANGE_POLICY.md`、项目圣经和本地图。
2. 先确认字段所有者，再查 D1 snapshot/R2 引用；不要从 `dist/` 反推真源。
3. 只修改一个 canonical owner，并为后台编辑优先、重复执行和新增语种/产品加回归测试。
4. 依次运行源码门禁、一次构建、产物门禁、第二次构建；合成 E2E 不并发执行。
5. 获准发布时再执行 CI、Pages 部署和线上多语路由/媒体回读。


