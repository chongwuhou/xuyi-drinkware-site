# XUYI 线上基线记录

更新时间：2026-12-03（以本次只读线上回读为准）

这份文件只记录“线上实际版本”，不把本地构建或未部署提交写成线上状态。更新线上前，必须重新读取 `https://xuyibottles.com/build-meta.json`，并把新的证据写入本文件。

## 本次线上回读

| 项目 | 实际值 |
| --- | --- |
| Pages 项目 | `xuyi-drinkware-site` |
| `sourceRevision` | `5afe90c316cea2ec2ac7cce6d4f3c62429f83499` |
| `publishRevision` | `1063` |
| `generatedAt` | `2026-12-03T10:59:54.535129+00:00` |
| 发布语言 | `en, es, pt, ru, tr` |
| 产品页存储 | `static` |
| 线上静态产品页 | `254` |
| 线上产品内容来源 | `cloudflare-d1:xuyi_product_content+source-catalog` |

## 本地与远程基线

- 远程 `origin/main`：`2219e7deb8ad9b5e58486b6065face2b83631d3e`。
- 本地架构收口提交：`62f029c3dddc468fe62cb1bb55322c3bb66185f5`。
- 本次本地整合提交：`d174354a1e318a181d619812a855296e4a8fe4ab`，同时保留本地架构提交和远程 `main` 为两个父提交；本地 `main` 已指向该整合提交。
- 本次整合前两条历史分叉；整合使用了保留本地已验证源码树的 merge，禁止 force-push 和 `reset --hard`。
- 在 Pages 重新部署并且线上 `sourceRevision` 指向新的发布提交之前，本地门禁通过不等于线上完成。

## 验收规则

只有以下证据同时满足，才可把本文件改成“线上完成”：

1. GitHub `main` 指向已通过门禁的整合提交；
2. CI 的 `build-and-validate` 与 `deploy-and-verify` 均成功；
3. Pages `build-meta.json.sourceRevision` 指向该提交，且 `publishRevision` 不低于本次 D1 发布修订；
4. 线上代表性 Blog、产品、多语列表、sitemap、媒体和后台读回均通过；
5. D1 产品目录投影迁移未完成时，不得声称旧目录已经删除；迁移完成前仍必须保留显式兼容 fallback。

## 禁止的捷径

- 不直接改线上 HTML、静态产物、Cloudflare 缓存或本地旧 snapshot 来伪造线上结果。
- 不因分支分叉而覆盖远程历史；不使用 force-push。
- 没有 Cloudflare/GitHub 发布凭据时，只能完成本地收口和只读核验，必须把外部阻塞明确报告。
