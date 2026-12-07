# XUYI 测试分层与固定验收顺序

这份文档只保留当前可执行的验收规则。它解决两个常见误判：把某个单测通过当成发布完成，或者把合成测试留下的旧快照失败当成业务数据损坏。

## 1. 源码与契约门禁

这些检查不写 D1、R2 或 `dist/`，可以在任何工作区先运行：

```text
python scripts/preflight.py
python scripts/test_repository_hygiene.py
python scripts/test_architecture_boundaries.py
python scripts/test_runtime_source_of_truth.py
python scripts/test_publish_contract.py
python scripts/test_pages_functions_syntax.py
python scripts/test_release_workflow_split.py
python scripts/test_source_of_truth_policy.py
python scripts/test_d1_blog_field_authority.py
python scripts/test_blog_d1_route_boundary.py
python scripts/test_dynamic_language_and_publish_guards.py
```

它们检查唯一 owner、D1/CMS 优先、兼容层隔离、工作流输入、Pages Function 语法和动态路由边界。失败时先修源码或契约，不能改静态 HTML、放宽门禁或把失败改名为“仅供参考”。

## 2. 干净静态构建

生产构建必须有当前鉴权 D1 snapshot：

```text
python scripts/fetch_build_snapshot.py
python scripts/build_release.py
python scripts/build_release.py
```

连续两次都成功，才说明本次源码在同一份输入上可重复。`build.py` 仅用于无数据库的离线单元测试，不能代替 release build。没有鉴权 snapshot 时，`build_release.py` 必须 fail-closed。

响应式媒体默认只处理仓库中已审本地资产，因此日常构建不依赖公网原图。只有明确需要从公开 R2 原图预生成新变体时，才在受控 CI 步骤设置 `XUYI_RESPONSIVE_REMOTE=1`；网络失败不能覆盖 D1/R2 原引用，也不能成为发布数据写入。

## 3. 产物检查

第二次构建后按顺序执行，不要并发：

```text
python scripts/test_release.py
python scripts/test_shared_templates.py
python scripts/test_responsive_images.py
python scripts/test_localized_release.py
```

这些检查的是 `dist/` 的链接、模板、图片尺寸和多语种结果。它们通过只表示产物完整，不表示已经部署。

## 4. 合成审计与旧快照

会临时替换 `_local_ops/build-snapshot.json` 或清理 `dist/` 的 E2E/审计测试必须单独运行。完成后必须确认快照恢复，再重新执行一次 release build。

`test_current_blog_seo.py` 是当前发布门禁，按 D1 snapshot 和后台配置语种检查 SEO、FAQ、Breadcrumb、图片和已登记的坏译文片段。`test_phase2_blog_seo.py` 仅是历史批次审计，不得作为正常发布门禁。若当前门禁在本地因缺少鉴权 D1 snapshot 无法运行，应在 CI 取得正式 snapshot 后验收；不能修改静态产物、删除测试或放宽 SEO 门禁。

Blog 动态备用的 `scripts/test_blog_hreflang_runtime.mjs` 与新增语种框架的
`scripts/test_future_locale_framework.py` 也属于正式 `primary/rebuild` 门禁：前者验证
动态分支的 `noindex`、canonical、hreflang、D1 图片 ALT、署名和未翻译文章不伪造语种；
后者在隔离临时目录验证新增后台语种的资源前置条件、URL/JSON-LD/sitemap、缺失首页时
fail-closed，以及未发布语种不生成页面。它们不打开生产动态开关，也不写 D1/R2。

## 5. 线上验收边界

只有 CI 的 `build-and-validate`、`deploy-and-verify` 都成功，并且同时核对 Pages `build-meta.json`、D1 `publish_revision`、R2 对象引用、英文和全部配置语种的列表/详情/媒体 URL，才能称为线上发布完成。源码重构完成、本地双构建通过、CI 通过和线上回读通过必须分开报告。

