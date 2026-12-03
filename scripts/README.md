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
- `../site_page_builders.py`：英文页面组合；`../site_build_pipeline.py`：英文构建顺序、robots、sitemap 与 manifest；根目录 `build.py` 只是稳定命令入口。
- `fetch_build_snapshot.py`：读取已鉴权的 XUYI D1/CMS 快照，不向其他项目写入。
- `render_locales.py`：按 D1/config 已配置语种生成经过审核的本地化页面。
- `locale_route_source.py`：多语言单路由的 D1 字段预处理；`locale_route_renderer.py` 只做来源/正文编排，`locale_route_document.py` 负责最终文档收口，内容/metadata/media 规则分别在对应 stage 模块。
- `catalog_capacity.py`、`catalog_source_facts.py`、`catalog_seo.py`、`catalog_enrichment.py`：产品容量/来源事实、SEO 和正文增强的 canonical owners。`source_catalog_capacity_oz.py` 仅为旧脚本兼容门面。
- `test_*.py`、`test_*.mjs`：回归、隔离和审计门禁，不得把测试 fixture 写入生产。
- `publish_daily_product_reviews.py` 与 `run_publish_scheduler.py`：当前调度/评价链路的专用入口，只有对应 workflow 和授权条件满足时才运行。
- Blog 批量发布、翻译修复、图片批次和 SEO 批次统一使用当前通用 D1/CMS API；按日期拆分的一次性入口已经移除，禁止重新创建。
- 任何脚本不得直接修改 `dist/`、线上 HTML 或 R2 缓存来替代源模板、D1/CMS 或 R2 正式修改。
- `test_architecture_boundaries.py` 保护构建上下文、显式导入、项目身份和 Blog 默认静态入口，防止后续整顿又退回隐式耦合。
- 产品编辑引导和事实模块的 canonical owners 是根目录 `product_editorial_openings.py`、`product_factual_sections.py`；旧 `sku_*` 文件不允许新增生产依赖。

`test_repository_hygiene.py` 会阻止已清理的一次性发布入口和日期批次脚本重新进入仓库。若确实需要新能力，先扩展通用入口、字段所有权、幂等条件、回滚方式和回归测试，再接入 workflow。

## 测试顺序与隔离

- 不得把所有 `test_*.py` 并发执行，或按文件名无条件串行执行。部分 E2E 测试会临时替换 `_local_ops/build-snapshot.json` 并重建 `dist/`；多个测试同时运行会互相覆盖快照，产生大量假失败。
- 先运行源代码门禁，再运行一次 `build_release.py`，然后运行 `test_release.py` 及依赖 `dist/` 的回归。会修改快照或产物的合成 E2E 测试必须单独运行，结束后确认快照恢复并重新构建。
- 看到大量“缺少 dist 文件”时，先检查前一个测试是否清理了产物；不能把级联缺失当成全站数据丢失，也不能用修改 D1/静态页面的方式绕过测试。

