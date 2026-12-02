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
3. 继续把 `render_locales.py` 的渲染、SEO、媒体和 sitemap 拆成显式阶段；快照和语言上下文已经移到 `scripts/locale_build_context.py`。
4. 隔离翻译供应商适配器、队列和 D1 写入。
5. 最后归档历史批次数据和重复文档。

## 当前完成边界（2026-12-02）

已完成并经过线上发布门禁：

- D1/CMS、R2、GitHub、Pages 的数据所有权和静态默认关系；
- `build.py` 显式导入、共享构建上下文、英文 sitemap 独立阶段；
- 页面翻译兼容路由与 Blog/产品翻译服务分域；
- 多语言快照/语言注册入口统一；
- 架构边界、构建隔离、多语种列表、图片、后台权限和二次构建测试。

仍未强行迁移的高风险边界：

- `scripts/render_locales.py` 的页面后处理阶段尚未全部拆成独立文件；
- `site_renderer.py` 仍包含产品目录和部分 Blog 兼容展示函数；
- Blog 的历史静态回退与 D1 动态模型尚未删除或强行合并；
- 发布工作流尚未拆成多个 Job；
- 历史 `phase/baseline/reviewed` 输入尚未整体归档。

这些项目不能仅凭文件名处理。必须先完成 D1/R2 线上回读、构建前后 URL/内容/媒体
一致性和可回滚迁移，再移动或删除；清单见 `docs/LEGACY_SOURCE_MAP.md`。
