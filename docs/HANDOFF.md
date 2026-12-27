# XUYI 新工程师接手卡

目标：让不了解项目的人先能安全判断“该改哪里”，再开始改代码。

## 先记住四件事

1. D1/CMS 是业务内容真源。
2. R2 是媒体对象真源。
3. GitHub 是模板、构建、测试和工作流真源。
4. `dist/` 和线上页面只是构建结果，不能直接修。

## 常用命令

```text
python scripts/preflight.py
python scripts/test_repository_hygiene.py
python scripts/test_source_of_truth_policy.py
python scripts/test_architecture_boundaries.py
python scripts/build_release.py
python scripts/test_release.py
```

发布前还要按任务运行 Blog、多语言、产品、媒体和 Pages Function 门禁。

## 按问题找入口

| 现象 | 第一检查位置 | 不要先改 |
| --- | --- | --- |
| Blog 文章、排序、语言缺失 | D1 snapshot、`blog-cms`、列表契约 | `dist/blog/` |
| 产品 Title/Meta/H1 | D1 product SEO、产品渲染器 | 生成 HTML |
| 图片 404/变形 | R2 引用、媒体契约、共享图片渲染 | 浏览器缓存 |
| 后台保存无效 | 对应 `/api/admin/*`、条件写入结果 | 另造接口 |
| 构建后语言不一致 | `language_config`、locale renderer | 写死语言数组 |
| 线上和本地不同 | build revision、Pages 部署、线上回读 | 盲目重发 D1 |

## 产品目录全量 D1 化历史里程碑（非当前线上基线）

生产 D1 目录投影已完成并通过线上验收：xuyi_product_catalog 有 254 个已发布型号，xuyi_catalog_categories 有 7 个分类；其中 LO/G 的 16 个身份记录、图片引用、分类和产品字段已经在 D1。xuyi_product_content 继续承载 238 条可编辑产品正文，产品 SEO、四语页面和发布修订由 D1/CMS 提供。

历史里程碑 run `47574790489` 使用生产代码提交 `0a2d7967845e91e75e8bc398cf1db2a92c305e8b`，当时 build-and-validate（含主门禁和二次干净构建）与 deploy-and-verify 均成功；当时线上 build-meta.json 的 publishRevision 为 1074。该记录只证明 D1 目录迁移曾经通过，不代表当前线上版本；当前产品来源仍为 cloudflare-d1:xuyi_product_catalog+xuyi_product_content，产品编辑 bundle 已由 D1 `site_state.product_editorial_modules` 提供。当前线上 SHA、publishRevision 和 URL 回读只看 [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md)。

从现在起，生产构建只接受完整鉴权 D1 snapshot；snapshot 存在但目录投影不完整时直接失败，不再静默拼接旧 JSON/LO/G。旧目录适配器和历史输入仍保留给无 snapshot 的离线单元测试、迁移和审计，不是生产运行时入口。

后续新增产品、分类或身份字段必须先写入 D1 正式投影并重新取 snapshot，再走两次构建和线上回读。

任何人不得为了“看起来全 D1”手改 `_local_ops/build-snapshot.json`、`dist/` 或线上 HTML。

## 修改边界

- 只允许在一个正式领域入口写入数据。
- 新增字段先写字段所有者和回退规则，再写渲染代码。
- 兼容旧数据必须条件匹配，不能全量覆盖管理员修改。
- 任何新后处理器都必须先证明不能在源模板或数据层解决。
- 绿色 CI 不等于线上发布完成，必须完成线上路由和媒体回读。

## 当前整顿顺序

1. 修改前先读 `docs/MAINTAINER_MAP.md`，按字段所有者进入 canonical owner；
   `site_renderer.py`、日期批次文件和 `dist/` 都不是新功能入口。
2. Blog 和产品翻译继续分别由各自 service 写入 D1；路由器只认证、校验和转发。
3. 多语言路由继续按阶段拆分：`locale_route_source.py` 负责来源编排，
   `locale_route_blog_source.py` 负责 Blog 来源字段，`locale_route_body.py` 只调用
   `locale_route_product.py`、`locale_route_blog.py`、`locale_route_catalog.py`、
   `locale_route_home.py` 和 `locale_route_special.py`；`locale_route_document.py` 负责最终
   文档收口，`locale_route_renderer.py` 只做遍历、模板拆分、调用和写入。
4. `assets/admin-content.js` 保持单一后台浏览器入口，不能机械拆成多个网络入口；Blog CMS
   已拆为 D1 records、editorial、render、index 和 page 阶段，`functions/_shared/blog-cms-records.js`、`blog-cms-render.js`、`blog-cms-index.js`、`blog-cms-page.js`
   是正式 owner，`functions/_shared/blog-cms.js` 只保留兼容导出。任何新增逻辑进入对应 owner，并继续通过 API 合同和后台回归。
5. 任何剩余历史输入只能在满足 `docs/LEGACY_SOURCE_MAP.md` 的条件后归档；
   统一 bundle、D1 和 R2 回读通过后才允许删除重复入口。

## 当前完成边界（2026-12-06）

接手前先阅读 [`CURRENT_STATE.md`](CURRENT_STATE.md)。它规定唯一发布基线和字段 owner；本文件
记录的迁移过程不能被理解为另一套运行时入口。

代码边界已完成本地门禁；线上完成必须以当前 CI、Pages build-meta、D1 publish revision、R2
引用和线上回读为准，不能把本地构建或旧日志称作线上完成：

当前线上 sourceRevision、publishRevision、生成时间和 Actions 证据只记录在唯一线上基线
[`ONLINE_BASELINE.md`](ONLINE_BASELINE.md)；当前线上始终以实时 `build-meta.json` 回读为准。GitHub `main` 当前分支 tip 以实时回读为准，本地工作区仍不作为生产基线。

后续仍必须以 GitHub/Pages CI、线上 `build-meta`
和 URL 回读作为发布证据，不能只凭本地构建日志宣称完成。

- D1/CMS、R2、GitHub、Pages 的数据所有权和静态默认关系；
- `build.py` 显式导入、共享构建上下文、英文 sitemap 独立阶段；
- 页面翻译兼容路由与 Blog/产品翻译服务分域；
- 多语言快照/语言注册入口统一；
- 架构边界、构建隔离、多语种列表、图片、后台权限和二次构建测试。

本轮代码整顿的源码门禁已通过；本地 release 双构建和生产发布仍以新的鉴权 snapshot、CI
运行、Pages 部署和线上回读为最终条件：

- `build_context.py` 的 `BuildContext` 与 `scripts/release_context.py` 的 `ReleaseContext`
  统一构建输入和项目身份校验，避免“先设环境变量再导入模块”的隐式顺序；
- `scripts/release_stages.py` 承接清理/构建、静态资源、redirect、headers 和文件预算副作用，
  `scripts/build_release.py` 只做发布校验、阶段编排和 build-meta 收口；

- `render_locales.py` 是快照入口，页面阶段由 `locale_release_pipeline.py` 编排，单路由由
  `locale_route_body.py` 与 `locale_route_document.py` 分工，renderer 不再承载正文规则；
- `site_renderer.py` 是稳定公共门面，路由入口位于 `site_route_pipeline.py`，正文阶段位于
  `site_route_body.py`；`site_page_pipeline.py` 仅保留兼容导出和测试写入钩子；英文页面组件和构建编排
  已分别移到 `site_page_builders.py` 与 `site_build_pipeline.py`，`build.py` 只保留稳定入口；
- 产品容量/来源事实、SEO、正文增强已分别归位到 `scripts/catalog_capacity.py`、
  `scripts/catalog_source_facts.py`、`scripts/catalog_seo.py`、`scripts/catalog_enrichment.py`；
  原 `source_catalog_capacity_oz.py` 仅兼容转发；产品编辑引导和事实模块分别由
  `product_editorial_openings.py`、`product_factual_sections.py` 统一聚合；
- 定时发布已拆为 schema/policy、tasks、Blog 四个 owner 模块，旧
  `publish-scheduler.js` 仅保留导出兼容；多语言路由已抽出 `locale_route_source.py` 及其
  Blog、产品、目录、首页 stage；
- Blog 静态 View Model、英文静态渲染、动态 CMS 都以 D1 published 数据为唯一运行时输入；历史 Blog JSON 仅保留在一次性迁移/审计入口；
- 页面外壳正式 owner 是 `site_shell_navigation.py`、`site_shell_contact.py`、`site_shell_document.py`；`site_page_shell.py` 只做兼容转发。产品编辑规则统一由 `product_editorial_registry.py` 管理，文档和多语言规则统一由 `document_rule_registry.py` 管理。
- 后台产品/页面身份读取已集中到 `catalog-registry.js`；旧路由清单已隔离为
  `legacy-catalog-compat.js`，页面首装默认项已隔离为 `legacy-page-catalog.js`，两者都不是新增业务数据入口；
- 发布工作流已拆成 `build-and-validate` 与 `deploy-and-verify` 两个 Job，中间通过短期制品传递；
- 已登记的多语种 Blog 源修复由 `functions/_shared/blog-source-repairs.js` 扫描全部 Blog 详情和 `page:/blog/` 列表翻译记录，按旧片段精确匹配后条件写回；首发新迁移入口时 phase2 仅可在显式 pending 标记下临时记录旧片段，部署后的二次构建必须严格清零；
- 本地 `_local_ops/build-snapshot.json` 仍可能是旧快照，不能用它反推线上 D1；后续本地复现必须重新获取 D1 snapshot，再判断门禁结果；
- 构建门禁、两次构建和线上校验仍保持在发布边界内。
- 当前本地 `_local_ops/build-snapshot.json` 可能含已登记的旧多语翻译片段，因此本地
  `test_current_blog_seo.py` 是当前正式 Blog SEO 门禁；`test_phase2_blog_seo.py` 只用于历史批次审计。若本地缺少正式 D1 snapshot 导致当前门禁无法执行，应在 CI 重新取得 snapshot，而不是修改静态产物或放宽门禁。
  必须在具备正式 D1/CMS 鉴权的 CI/Runner 中运行 `scripts/repair_blog_source.py`，
  再重新获取快照并构建。没有 `CLOUDFLARE_API_TOKEN` 时只能报告阻塞，不能伪造通过。
- `scripts/build_release.py` 已 fail-closed：没有经过鉴权的 D1 snapshot 时不会切换到本地
  JSON/源码回退；离线单元测试可直接运行 `build.py`，但任何生产 release 必须先运行
  `scripts/fetch_build_snapshot.py`。

已完成的重构边界：

- 产品 `phase/baseline/reviewed` 输入已合并并迁移到 D1 `site_state.product_editorial_modules`；仓库
  `data/product-editorial-modules.json` 仅是一次性 bootstrap payload，原始文件已移动到
  `data/archive/product-editorial-20261202/`，认证 snapshot 下正式模块只读取 D1 `productEditorial`；
- Blog 历史源已移动到 `data/archive/blog-migration-20261202/`，仅供迁移和离线审计；
- `locale_route_renderer.py` 与 `site_route_pipeline.py` 已分别承接多语路由和英文路由职责；
  多语言最终文档收口已移到 `scripts/locale_route_document.py`，两个兼容门面不再承载
  完整渲染逻辑。

仍明确保留的边界：

- `locale_route_renderer.py` 仍是多语言单路由来源/正文总编排器，产品、Blog 和普通页面
  的 source/body stage 仍按现有共享规则组合；最终 SEO/媒体文档边界已经独立，后续不再
  把文档收口逻辑堆回 renderer；
- `assets/admin-content.js` 是有意保留的单一浏览器内容控制器入口，保护现有 admin HTML
  加载契约；Blog CMS 的混合职责已经拆开，旧入口只做兼容导出。

归档输入不得重新成为正式构建入口；任何新增产品编辑规则只能写入统一 bundle 或 D1/CMS
正式字段，并通过两次干净构建和线上 URL/内容/媒体回读。清单见 `docs/LEGACY_SOURCE_MAP.md`。







