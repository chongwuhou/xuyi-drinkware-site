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

## 修改边界

- 只允许在一个正式领域入口写入数据。
- 新增字段先写字段所有者和回退规则，再写渲染代码。
- 兼容旧数据必须条件匹配，不能全量覆盖管理员修改。
- 任何新后处理器都必须先证明不能在源模板或数据层解决。
- 绿色 CI 不等于线上发布完成，必须完成线上路由和媒体回读。

## 继续整顿时的顺序

1. 收敛 Blog 数据模型和渲染模型；动态兼容路由的装饰与列表视图已集中到
   `functions/_shared/blog-route-view.js`，后续只在该模块增加展示兼容规则。
2. 收敛后台写入权，继续禁止路由器直接写别的聚合；Blog/产品翻译服务已分域。
3. `render_locales.py` 的内容、SEO/元数据和媒体阶段已拆到
   `scripts/locale_content_stages.py`、`scripts/locale_metadata_stages.py`、
   `scripts/locale_media_stages.py`；主文件只保留快照编排和写出流程。
4. 隔离翻译供应商适配器、队列和 D1 写入。
5. 最后归档历史批次数据和重复文档；归档前必须完成 D1/R2 回读和可回滚迁移。

## 当前完成边界（2026-12-02）

已完成并经过线上发布门禁：

- D1/CMS、R2、GitHub、Pages 的数据所有权和静态默认关系；
- `build.py` 显式导入、共享构建上下文、英文 sitemap 独立阶段；
- 页面翻译兼容路由与 Blog/产品翻译服务分域；
- 多语言快照/语言注册入口统一；
- 架构边界、构建隔离、多语种列表、图片、后台权限和二次构建测试。

本轮线上收口已推送并部署。此前线上 `build-meta.json` 已回读对应 source revision，主发布工作流的构建验证、部署验证、二次构建、D1 迁移与线上探针均通过；本次代码重构继续以新的 CI 运行和线上回读为完成条件：

- `render_locales.py` 是快照入口，页面阶段由 `locale_release_pipeline.py` 和三个 stage 模块负责；
- `site_renderer.py` 是稳定公共门面，实际页面流水线位于 `site_route_pipeline.py`；
  `site_page_pipeline.py` 仅保留兼容导出和测试写入钩子；
- Blog 静态 View Model、英文静态渲染、动态 CMS 都以 D1 published 数据为唯一运行时输入；历史 Blog JSON 仅保留在一次性迁移/审计入口；
- 发布工作流已拆成 `build-and-validate` 与 `deploy-and-verify` 两个 Job，中间通过短期制品传递；
- 已登记的多语种 Blog 源修复由 `functions/_shared/blog-source-repairs.js` 扫描全部 Blog 详情翻译记录，按旧片段精确匹配后条件写回；首发新迁移入口时 phase2 仅可在显式 pending 标记下临时记录旧片段，部署后的二次构建必须严格清零；
- 本地 `_local_ops/build-snapshot.json` 仍可能是迁移前快照，不能用它反推线上 D1；本次线上运行已从 D1 读取最新数据并通过严格 phase2。后续本地复现必须重新获取 D1 snapshot，再判断门禁结果；
- 构建门禁、两次构建和线上校验仍保持在发布边界内。

已完成的重构边界：

- 产品 `phase/baseline/reviewed` 输入已合并为 `data/product-editorial-modules.json`，原始文件已移动到
  `data/archive/product-editorial-20261202/`，正式模块不再读取归档文件；
- Blog 历史源已移动到 `data/archive/blog-migration-20261202/`，仅供迁移和离线审计；
- `locale_route_renderer.py` 与 `site_route_pipeline.py` 已分别承接多语路由和英文路由职责，
  两个兼容门面不再承载完整渲染逻辑。

归档输入不得重新成为正式构建入口；任何新增产品编辑规则只能写入统一 bundle 或 D1/CMS
正式字段，并通过两次干净构建和线上 URL/内容/媒体回读。清单见 `docs/LEGACY_SOURCE_MAP.md`。
