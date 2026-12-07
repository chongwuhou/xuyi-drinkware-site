# XUYI 线上基线记录

更新时间：2026-12-07（本次验收记录；当前值始终以线上 `build-meta.json` 实时回读为准）

这份文件只记录线上实际版本。任何本地构建、旧 snapshot 或未部署提交都不能替代这里的线上证据。

## 本次线上回读

| 项目 | 实际值 |
| --- | --- |
| Pages 项目 | xuyi-drinkware-site |
| sourceRevision | `b7720d4e45d672970378c4b4d095caf1fd71a52a`（本次线上回读；文档后续提交不会改变该 Pages 代码产物） |
| publishRevision | 1081 |
| generatedAt | 2026-12-07T13:58:06.887892+08:00（北京时间 2026-12-07 13:58:06） |
| 发布语言 | en, es, pt, ru, tr |
| 产品页存储 | static |
| 线上静态产品页 | 254 |
| build-meta 产品文件数 | 255 |
| build-meta Blog 文件数 | 149 |
| 产品内容记录 | 238 |
| 线上产品目录与内容来源 | cloudflare-d1:xuyi_product_catalog+xuyi_product_content |
| 线上目录分类 | 7 |

## 发布与回读证据

- GitHub Actions run `47759796870`（run #1257）的 `build-and-validate` 与 `deploy-and-verify` 均成功；源码门禁、产物校验、第二次干净构建、Pages 部署和线上版本校验均通过。动态 Blog hreflang/robots/D1-only 契约、新语种 fail-closed 框架、真实页面 POST 契约和三类条件迁移均通过；未写入文章、产品或媒体业务数据。最终线上回读 sourceRevision 为 `b7720d4e45d672970378c4b4d095caf1fd71a52a`，publishRevision 为 `1081`。
- 主门禁、二次干净构建、Pages 部署和线上验证均通过；生产发布没有绕过门禁。
- 生产 D1 目录投影已包含 254 个已发布型号、7 个分类以及 16 个 LO/G 身份记录。
- `/`、`/products/`、`/products/2095/`、`/es/blog/` 和 `/sitemap.xml` 均返回 HTTP 200；本次回读未发现服务器错误页。
- 生产静态模型数量仍为 254，发布语言仍为 `en, es, pt, ru, tr`，产品页存储模式仍为 `static`。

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






