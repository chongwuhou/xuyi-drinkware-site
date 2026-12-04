# XUYI 线上基线记录

更新时间：2026-12-04（以本次只读线上回读为准）

这份文件只记录“线上实际版本”，不把本地构建或未部署提交写成线上状态。更新线上前，必须重新读取 `https://xuyibottles.com/build-meta.json`，并把新的证据写入本文件。

## 本次线上回读

| 项目 | 实际值 |
| --- | --- |
| Pages 项目 | `xuyi-drinkware-site` |
| `sourceRevision` | `def58a92844a6f1aad7c525bef0bea70a6c0ebeb` |
| `publishRevision` | `1064` |
| `generatedAt` | `2026-12-04T09:17:32.572463+08:00` |
| 发布语言 | `en, es, pt, ru, tr` |
| 产品页存储 | `static` |
| 线上静态产品页 | `254` |
| 线上产品目录与内容来源 | `cloudflare-d1:xuyi_product_catalog+xuyi_product_content` |
| 线上目录分类 | `7` |
| 静态文件数 | `2646` |
| 溢出产品页 | `0` |

## 本地与远程基线

- 本次 Pages 发布使用的 GitHub `main` 提交：`def58a92844a6f1aad7c525bef0bea70a6c0ebeb`；它与线上 `sourceRevision` 一致。
- GitHub Actions：构建与发布运行 [#1136](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/47241424821)，两个 Job 均成功；前置产品回归运行 [#418](https://github.com/chongwuhou/xuyi-drinkware-site/actions/runs/47236732955) 也成功。
- 上一版线上基线文档同步提交 `92b803f9` 已被本次生产提交包含；最终基线文档已由
  `9a56df783cf461035aa2660987bafe46dbce155e` 以 docs-only 提交同步，不改变 Pages 的生产 `sourceRevision`。
- 本次 D1 目录投影读回：`xuyi_product_catalog` 为 `254` 个 `published` 型号，`xuyi_catalog_categories` 为 `7` 个分类；D1 `publishRevision=1064`。
- 线上回读：`/blog/`、`/es/blog/`、`/pt/blog/`、`/ru/blog/`、`/tr/blog/` 均返回 `200`，各有 `136` 个文章卡片；英文与四个小语种列表首批顺序一致。产品详情、四语产品详情和双饮杯集合页均返回 `200`。
- 本地工作区仍保留既有生成文件改动，不能把它们当作生产基线。

## 验收规则

只有以下证据同时满足，才可把本文件改成“线上完成”：

1. GitHub `main` 指向已通过门禁的整合提交；
2. CI 的 `build-and-validate` 与 `deploy-and-verify` 均成功；
3. Pages `build-meta.json.sourceRevision` 指向该提交，且 `publishRevision` 不低于本次 D1 发布修订；
4. 线上代表性 Blog、产品、多语列表、sitemap、媒体和后台读回均通过；
5. D1 产品目录投影已完成并通过本次两次干净构建与线上回读；旧目录兼容层仍保留为显式迁移/离线审计边界，未经单独验证不得删除。

## 禁止的捷径

- 不直接改线上 HTML、静态产物、Cloudflare 缓存或本地旧 snapshot 来伪造线上结果。
- 不因分支分叉而覆盖远程历史；不使用 force-push。
- 没有 Cloudflare/GitHub 发布凭据时，只能完成本地收口和只读核验，必须把外部阻塞明确报告。

