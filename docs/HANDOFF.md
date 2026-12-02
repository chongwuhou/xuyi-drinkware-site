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

本轮工作区已完成的边界（尚未推送或部署；线上完成仍以 Pages build-meta 和探针为准）：

- `render_locales.py` 已按内容、元数据、媒体拆分；
- `site_renderer.py` 已按模板原语、站点 Shell、产品目录、Blog View 拆分；
- Blog 的 D1/静态兼容合并已集中到 `blog_view_model.py`，列表和英文静态渲染使用同一 View Model；
- 发布工作流已拆成 `build-and-validate` 与 `deploy-and-verify` 两个 Job，中间通过短期制品传递；
- 已登记的多语种 Blog 源修复由 `functions/_shared/blog-source-repairs.js` 扫描全部 Blog 详情翻译记录，按旧片段精确匹配后条件写回；首发新迁移入口时 phase2 仅可在显式 pending 标记下临时记录旧片段，部署后的二次构建必须严格清零；
- 当前工作区的本地 D1 snapshot 尚未执行这次远端迁移：bootstrap 门禁可验证其余结构，但严格 phase2 仍会明确拦截 8 个已登记的旧译文片段。没有迁移后的新 snapshot 和严格 phase2 通过，不得把本地构建称为线上收口；
- 构建门禁、两次构建和线上校验仍保持在发布边界内。

仍未强行迁移的高风险边界：

- `data/blog-guides.json` 及部分 Blog 证据/内链数据仍是兼容性和审核输入，不能冒充 D1 业务真源；
- `phase/baseline/reviewed` 产品基线仍被正式模块读取，尚未整体归档；
- 这些文件必须先完成 D1/R2 迁移和可回滚证明，才允许移动到 `archive/` 或删除。

这些项目不能仅凭文件名处理。必须先完成 D1/R2 线上回读、构建前后 URL/内容/媒体
一致性和可回滚迁移，再移动或删除；清单见 `docs/LEGACY_SOURCE_MAP.md`。
