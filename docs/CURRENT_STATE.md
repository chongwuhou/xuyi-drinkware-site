# XUYI 当前接手状态

版本：2026-12-06（本次最终验收回读；当前值以线上 build-meta 实时读取）

这是一页式“现在是什么状态”说明。目标架构、历史复盘和一次性迁移记录分别放在
`docs/ARCHITECTURE.md`、`docs/HANDOFF.md` 和 `docs/LEGACY_SOURCE_MAP.md`，不能互相替代。
验收顺序固定见 [`TEST_SUITES.md`](TEST_SUITES.md)；不要从聊天记录或某次旧构建日志推断当前状态。
线上提交、Pages 构建修订和本地源码的三方证据另见 [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md)。

## 唯一发布基线

当前三方基线（必须分别理解，不能只看一个 commit）：

| 项目 | 当前值 | 证据 |
| --- | --- | --- |
| GitHub `main` | 当前分支 tip | GitHub main；以分支实时回读为准，文档不固定自引用 SHA |
| Pages `sourceRevision` | 见唯一线上基线 | [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md) / `https://xuyibottles.com/build-meta.json` |
| Pages `publishRevision` | 见唯一线上基线 | [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md) / `https://xuyibottles.com/build-meta.json` |
| 最后验证时间 | 见唯一线上基线 | [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md) |
| 发布状态 | 见唯一线上基线 | [`ONLINE_BASELINE.md`](ONLINE_BASELINE.md) |

- 生产发布只能来自干净的 GitHub `main` 工作流，并以 Pages `build-meta.json`、D1
  `publish_revision`、R2 引用和线上 URL 回读共同确认。
- 本地维护分支、`dist/`、`_local_ops/build-snapshot.json` 和旧审计目录都不是生产基线。
- 本地分支若与 `origin/main` 分叉，必须先完成受审合并并通过两次干净构建；禁止直接
  force-push、手改 Pages 成品或从分叉工作区宣称线上完成。
- 当前线上仍以 Pages `build-meta.json` 实时回读为准；本页的 sourceRevision 只是本次验收记录，主线后续文档提交不能被误写成新的 Pages 代码版本。

## 正式数据 owner

| 领域 | 唯一正式来源 | 代码入口 |
| --- | --- | --- |
| 产品目录身份、分类、变体、已审图片 | D1 `xuyi_product_catalog` / `xuyi_catalog_categories` | `catalog_repository.py` → `catalog_d1_projection.py` |
| 产品可编辑正文和 SEO | D1 `xuyi_product_content` / `xuyi_product_seo` | `product_content.py`、`product_seo_d1_source.py` |
| 产品审核编辑模块 | D1 `site_state.product_editorial_modules` | `product_editorial_source.py`；`/api/admin/product-editorial-source` 仅用于一次性条件迁移 |
| Blog、排序和发布状态 | D1 Blog 表 | `blog_view_model.py`、`functions/_shared/blog-cms-records.js` |
| 多语言正文和列表卡片 | D1 translation overrides | `scripts/locale_translation_sources.py`、`functions/_shared/blog-cms-index.js` |
| 图片对象 | R2 | `blog-media-contract.js`、共享媒体渲染器 |
| 静态结果 | Pages 构建产物 | `site_build_pipeline.py`、`scripts/build_release.py` |

## 后台 API 领域边界

| 领域 | 正式写入入口 | 说明 |
| --- | --- | --- |
| Blog 记录、正文、发布 | `/api/admin/blog`、`/api/admin/blog-batch` | 批量入口必须显式传入审核 payload；不读取日期批次文件 |
| Blog 图片 | `/api/admin/blog-media`、`/api/admin/blog-media-batch` | 先写 R2，再由 D1 保存路径、ALT 和引用 |
| 产品正文 | `/api/admin/product-content` | D1 可编辑覆盖；不改目录身份 |
| 产品 SEO | `/api/admin/product-seo` | 每个型号 × 语言独立字段，人工值优先 |
| 普通页面 | `/api/admin/page-content`、`/api/admin/pages` | 页面正文、页面元数据分开；翻译不在这里重复实现 |
| 多语言 | `/api/admin/page-translations` | 兼容路由，只认证和分发到 Blog/产品翻译 service |
| 发布状态 | `/api/admin/publish`、统一 GitHub 工作流 | D1 revision 变化后才允许重新构建 |

旧接口可以继续作为兼容别名，但新业务逻辑只能进入表中列出的领域 owner；不能在
`page-translations.js`、`pages.js` 或 `site-settings.js` 之间重复实现同一字段。

## 兼容与迁移边界

- `catalog_view_model.py`、`site_context.py`、`site_renderer.py`、`site_page_pipeline.py`
  只保留旧调用兼容导出；新代码不得导入它们作为业务 owner。
- `catalog_repository.py` 的正式模式由 `CATALOG_SOURCE` 标识；生产必须为 `d1`。
  旧 JSON/LO/G fallback 已集中到 `catalog_legacy_adapter.py`，只在产品目录 D1 迁移门槛完成前存在。
  迁移完成必须重新取鉴权 snapshot、连续两次构建、线上回读后才可删除旧源。
- `data/archive/`、`phase*`、`reviewed*`、`repair*`、`round2*` 只用于迁移或审计，不能成为
  新的运行时入口。`data/product-editorial-modules.json` 也只允许作为一次性 D1 bootstrap
  payload；认证 snapshot 存在时，正式构建缺少 `productEditorial` 必须失败。
- Blog 批量发布不再依赖仓库内日期批次 JSON；只能通过显式传入的审核 payload 调用通用
  D1/R2 入口。

当前页面外壳正式入口为 `site_shell_navigation.py`、`site_shell_contact.py` 和
`site_shell_document.py`；当前产品与文档编辑规则正式入口分别为
`product_editorial_registry.py` 和 `document_rule_registry.py`。兼容门面只服务旧调用方，
不再作为新业务或新测试的 owner。

## 接手顺序

1. 读取本文件、`AGENTS.md`、`PROJECT_CHANGE_POLICY.md` 和项目圣经。
2. 确认当前 Git commit、D1 revision、Pages build-meta 和 R2 引用一致。
3. 只进入上表的 owner 文件；先跑架构、真源、发布契约门禁，再改业务内容。
4. 任何 D1/R2 缺失、分支分叉、快照过期或线上回读不一致都停止，不用静态补丁绕过。





