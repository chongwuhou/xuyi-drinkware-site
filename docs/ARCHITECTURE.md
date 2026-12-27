# XUYI 网站架构与职责边界

版本：2026-12-06

这份文档是代码层面的架构说明。日常操作顺序仍以
`docs/XUYI_OPERATIONAL_RUNBOOK_ZH.md` 为准，业务规则以 `项目圣经/` 和
`AGENTS.md` 为准。

## 1. 一句话模型

```text
D1/CMS（业务内容与状态） + R2（媒体对象）
        ↓ snapshot / 引用
GitHub 源码（模板、组件、构建器、测试、工作流）
        ↓ clean build
Cloudflare Pages dist（静态结果）
        ↓ optional fallback
Pages Functions（默认不接管 Blog，只在显式 dynamic 模式启用）
```

结果文件不是业务真源。任何内容、翻译、SEO、图片引用和发布状态的修复，
必须回到 D1/CMS、R2 或共享源模板。

## 2. 数据所有权

| 领域 | 唯一正式所有者 | 允许的构建职责 | 禁止的职责 |
| --- | --- | --- | --- |
| 产品业务字段 | D1 product content + D1 catalog projection | 读取、组合、校验 | 在 HTML 或旧 JSON 中覆盖后台值 |
| 产品 SEO | D1 product SEO | 读取、字段级回退、输出 meta/schema | 用历史批次全量覆盖人工值 |
| Blog 正文与状态 | D1 Blog | 读取 published snapshot、生成静态页 | 以旧 JSON 作为发布清单或回退 |
| 多语言正文 | D1 translation overrides | 按 D1 language_config 输出 | 在模板中硬编码语言数量或译文 |
| 图片对象 | R2 | 读取已审核路径并生成尺寸属性 | 线上 HTML 换图、用旧 SKU 图兜底 |
| 模板与渲染器 | GitHub | 统一生成页面 | 直接提交 `dist/` 作为修复 |
| 发布状态 | D1 publish revision + GitHub/Pages | 门禁与线上回读 | 只凭绿色构建宣称上线 |

## 3. 当前正式入口

### 3.1 构建入口

```text
scripts/build_release.py
  ├─ build.py                  稳定命令入口（只转发 generate）
  ├─ site_page_builders.py     英文页面组件和页面组合
  ├─ site_build_pipeline.py    英文构建顺序、robots、sitemap、manifest
  ├─ catalog_d1_projection.py  D1 完整目录与可编辑字段合并
  ├─ catalog_repository.py     产品目录唯一读取入口（D1 优先，迁移期隔离旧源）
  ├─ scripts/english_sitemap.py 英文发布清单与 sitemap
  ├─ scripts/locale_build_context.py 读取快照、语言注册和多语资源
  ├─ scripts/render_locales.py 快照入口；locale_release_pipeline.py 负责阶段编排
  ├─ scripts/locale_translation_sources.py D1 译文与审核产品译文收集
  ├─ scripts/locale_release_finalize.py hreflang、locale sitemap、manifest 收尾
  ├─ scripts/release_context.py  一次发布的项目身份与环境
  ├─ scripts/release_stages.py   构建、静态资源、redirect、headers 和文件预算阶段
  ├─ functions/_shared/blog-route-view.js 动态 Blog 请求视图（只读 D1）
  ├─ shared renderers          SEO / schema / media / sitemap
  └─ scripts/test_*.py         发布门禁
```

`build_context.py` 的 `BuildContext` 只负责在显式首次使用时加载并验证一次构建快照及其派生覆盖；
导入模块不会读取 snapshot；旧的 `BUILD_STATE` 等名称只是惰性兼容投影，不是新的数据源；
`site_context.py` 仅为旧测试和脚本保留兼容导出；
`scripts/release_context.py` 只负责一次发布的项目身份、输出目录和子进程环境。
它们都不渲染 HTML，也不写 `dist/`。页面渲染职责按边界分布在 `site_template_render.py`（模板原语）、
`site_shell_navigation.py`、`site_shell_contact.py`、`site_shell_document.py`（页面外壳）、`site_catalog_render.py`（产品目录）和
`site_blog_view.py`（Blog 列表）；英文页面组合在 `site_page_builders.py`，构建
编排在 `site_build_pipeline.py`。英文单路由的 `<main>` 正文阶段由
`site_route_body.py` 负责，`site_route_pipeline.py` 只保留路由、头部覆盖和阶段编排；
`site_renderer.py` 仅保留兼容导出，不再作为
新的通用功能堆放点。

### 3.2 后台写入入口

| 任务 | 正式入口 |
| --- | --- |
| Blog 单篇状态与正文 | `/api/admin/blog` |
| Blog 批量发布与完整多语 | `/api/admin/blog-batch` |
| 普通页面多语 | `/api/admin/page-translations` |
| 产品业务正文 | `/api/admin/product-content` |
| 产品 SEO | `/api/admin/product-seo` |
| 全量产品目录一次性迁移 | `/api/admin/catalog-migration`（幂等、只新增、冲突即停） |

`page-translations.js` 现在只是兼容路由器；Blog 与产品分支分别位于
`blog-translation-service.js` 和 `product-translation-service.js`。新代码不要再
把跨领域写入塞回路由器；迁移时必须保留现有后台能力，并用条件写入保护人工值。

`site_build_pipeline.py` 只编排页面和发布清单，不再内嵌英文 sitemap 的日期、图片
和 URL 逻辑；这些逻辑由 `scripts/english_sitemap.py` 统一负责。`build.py` 不再
承载业务实现。

产品目录的正式目标投影由 `catalog_d1_projection.py` 负责；当鉴权 snapshot 已包含
`catalogProducts` 和 `catalogCategories` 时，静态构建只读 D1。`catalog_repository.py`
是产品目录唯一读取入口，并通过 `CATALOG_SOURCE=d1|d1-migration-bridge|legacy-migration` 明确当前模式；
`catalog_legacy_adapter.py` 集中承接旧 JSON/LO/G 兼容输入，`catalog_view_model.py`
仅保留兼容导出。

当 `CATALOG_SOURCE=d1` 时，正式构建不会导入旧 JSON、LO 或 G Gallery 适配器；
产品详情、列表和多语目录都直接使用 D1 投影。旧适配器只在明确的迁移/离线模式
加载，不能作为生产渲染器的隐式补充来源。
`CAT`、`SERIES` 和 `NEW_PRODUCT_COUNT`，不得重新放回产品数据读取、媒体聚合或
D1 产品字段覆盖逻辑。

生产 D1 snapshot 已包含 LO/G 的完整身份投影；产品数量、分类、生产 SHA 和 Actions 证据只以 [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md) 的实时回读记录为准。生产构建只读完整 D1；snapshot 存在但投影不完整时由 catalog_repository.py 直接失败。旧的 catalog_legacy_adapter.py 及其 JSON/LO/G 输入只保留给迁移、离线审计和无 snapshot 单元测试，不能作为生产补充来源。

多语言主循环只负责从 D1 快照生成页面；语言/slug 专项规则由
`scripts/repair_localized_source.py` 通过条件 D1 迁移执行一次，`scripts/locale_route_source.py`
不得在每次构建时重新应用旧值替换。hreflang、英文-only 兜底、多语 sitemap 和
`locale-manifest.json` 由 `scripts/locale_release_finalize.py` 统一收尾。

后台页面首装默认值位于 `functions/_shared/legacy-page-catalog.js`，只为历史空库
提供兼容项。后台页面 API 通过 D1 `site_pages` 记录进行编辑和覆盖；不得把新增页面、
产品、语言或 SEO 字段追加到该兼容目录。

`render_locales.py` 只负责快照入口；`locale_release_pipeline.py` 负责 D1
翻译记录收集与发布收尾，`locale_route_source.py` 负责来源编排，`locale_route_blog_source.py` 负责 Blog 来源字段，
`locale_route_body.py` 只负责调用领域 stage；产品、Blog、目录、首页和普通页面分别由
`locale_route_product.py`、`locale_route_blog.py`、`locale_route_catalog.py`、
`locale_route_home.py`、`locale_route_special.py` 承担，
`locale_route_renderer.py` 只负责遍历、模板拆分和写入；`locale_route_document.py`
负责逐页最终文档收口（chrome、canonical/metadata、schema、SEO/media 和写前
返回值）。内容、元数据和媒体的可复用阶段分别由
`scripts/locale_content_stages.py`、`scripts/locale_metadata_stages.py`、
`scripts/locale_media_stages.py` 负责。新规则先判断属于 source、body stage
还是 document boundary，禁止重新塞回总循环。

产品容量/来源事实、SEO 和正文增强分别由 `scripts/catalog_capacity.py`、
`scripts/catalog_source_facts.py`、`scripts/catalog_seo.py`、
`scripts/catalog_enrichment.py` 负责；`scripts/source_catalog_capacity_oz.py`
只保留兼容导出。产品编辑引导和事实模块分别由
`product_editorial_openings.py`、`product_factual_sections.py` 聚合统一 bundle，
旧 `sku_*` 文件只保留兼容导出。

定时发布的 schema/语言队列位于 `functions/_shared/publish-scheduler-schema.js`，
时区与配额策略位于 `publish-scheduler-policy.js`，任务领取位于
`publish-scheduler-tasks.js`，Blog 发布位于 `publish-scheduler-blog.js`；旧
`publish-scheduler.js` 只做导出兼容。

历史 `phase/baseline/reviewed` 输入已合并并通过一次性条件迁移写入 D1
`site_state.product_editorial_modules`；`data/product-editorial-modules.json` 仅是 bootstrap
payload。认证 snapshot 存在时，正式构建缺少 `productEditorial` 必须失败。原始文件已移动到
`data/archive/product-editorial-20261202/`，只用于回滚审计；正式构建不再读取归档文件。正式
构建读取关系见 [`LEGACY_SOURCE_MAP.md`](LEGACY_SOURCE_MAP.md)。

## 4. Blog 的静态与动态关系

- 默认公开结果是 Pages 静态 HTML。
- Blog 动态 Function 只有 `XUYI_BLOG_RUNTIME_MODE=dynamic` 才接管。
- 静态和动态必须使用相同的 D1 published 顺序、语言配置和字段优先级。
- 动态 Blog 路由只负责请求、D1 读取和模板组合；标题、描述、封面、证据、
  相关阅读和搜索意图全部来自 D1。`functions/_shared/blog-route-view.js` 只保留
  无状态的视图门面，不再从仓库 JSON 做展示层覆盖。
- 新文章必须进入 D1 后再由下一次构建进入所有已发布语言列表。
- 不能通过静态页面补丁、旧批次 slug 或固定总数修复列表。
- Blog 列表与英文静态详情统一使用 `blog_view_model.py`，只读取 D1 snapshot 的
  `blogPosts`；历史 `data/archive/blog-migration-20261202/` 文件仅由迁移/审计入口读取，
  不能独立增加公开路由。

## 5. 修改前的最短路径

1. 读取 `AGENTS.md`、`PROJECT_CHANGE_POLICY.md`、项目圣经和操作手册。
2. 确认字段所有者和当前 D1 snapshot。
3. 只改一个领域的正式入口；构建配置和快照通过 `BuildContext`/`ReleaseContext` 传递，
   不在业务模块中重新读取环境变量。
4. 运行源码门禁和两次干净构建。
5. 验证 D1 配置语言、canonical/hreflang、sitemap、列表、详情、媒体和后台值。

## 6. 兼容层规则

历史 `fix_*`、`repair_*`、`reviewed_*`、`curated_*`、`phase*` 文件不是新的
业务入口。继续保留时必须注明：来源、适用范围、优先级、迁移目标和删除条件。
任何兼容逻辑都不能覆盖 D1/CMS 已有人工值。





