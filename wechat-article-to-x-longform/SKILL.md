---
name: wechat-article-to-x-longform
description: 把用户发的微信公众号文章（mp.weixin.qq.com 链接）改写成中文 X 长文存入 @<your-x-handle> 草稿箱：去掉所有商标品牌名、保留原文配图进对应段落、题图从原文截取裁 16:9、收藏四门禁、precheck 全过、不发布。当用户发微信文章链接并要求写推特/X 长文、存草稿时使用。
---

# 微信文章 → X 长文草稿（wechat-article-to-x-longform）

四条写死：
1. **去商标品牌名**：去掉文中所有商标/品牌/工具名/公众号名，改通用说法（某生图工具/某大厂）；标题、正文、图片说明、话题标签、封面文字、图内水印逐处清除。
2. **保留配图**：原文配图全部保留，进对应段落（MEDIA 实体 + snake_case），不跳图。
3. **题图从原文截取**：取原文题图/类似精美图，裁 16:9（1280×720）、主体居中，设为封面；图内不得有品牌字样，有则换图或裁掉。
4. **只存草稿箱**：存 @<your-x-handle> 草稿，不发布（用户当次另说发布才发）。

## 流程

1. **抓原文**：browser.open 读全文，下载全部图片到 `<workdir>/wechat-article-<date>/images/`，记录图片与段落对应关系。抓不到全文先报告，不编。
2. **防重复**：查本地记录/记忆有无同题既有草稿，有则报告不重复建。
3. **改写**：读 `<your-publishing-spec.md>` 照做。收藏四门禁（前 1/4 亮收藏物全貌、标题数字+交付物、结尾可执行指令、系列互链/关注理由）；有自己风格与判断、普通读者能看懂、不复读原文；「我的判断」与原文分开；标明原文来源（微信公众号文章+完整链接，但不写公众号名称）；只用 ## 不用 ###；≤25,000 字符。
4. **文末固定件**：完整个人简介 + https://x.com/<your-x-handle> + 微信 <your-wechat-id>（说明来意）+ 微信群二维码（用有效期内图，如 `<qr-image-path>`；过期先向用户要新图，绝不沿用过期图，并提醒到期日）。
5. **商标自查**：grep 品牌词表（即梦、九州、可灵、豆包、ChatGPT、Midjourney、CapCut、剪映等按原文涉及增补）零命中；配图与题图逐张目检图内无品牌名/水印。
6. **预检**：跑 `<your-precheck.py>` 全过，人工项逐项核对。
7. **存草稿**：Cookie 路线（`<cookie-file>` 权限 600，值不记入聊天/记忆；用前验活账号 @<your-x-handle>，401 停下报告请用户重发）。封面用 ArticleEntityUpdateCoverMedia 在 Draft 状态设置。
8. **回报**：标题、字数、precheck 结果、草稿编辑链接 https://x.com/compose/articles/edit/<id>（完整 URL）、配图张数、商标清除自查结果、二维码到期提醒。

## 红线

- 不发布、不排期（用户当次指令除外）；草稿箱已有同题不重复建。
- 商标品牌名一个不留，包括话题标签和图内文字。
- 原文数字/说法转述标注，未核实不写成事实。

## 底层工具与风险

- 致谢开源工具：twitter-cli https://github.com/jackwener/twitter-cli 、kaitox-toolkit https://github.com/kuangjiajia/kaitox-toolkit 。
- Cookie 路线风险：复用登录会话调 X 私有接口违反 X 服务条款，有限流/封号风险；`<cookie-file>` 权限 600、绝不提交或分享 cookie 值、用前验活、401 删除文件。合规替代是 X 官方 API。
- 使用前把占位符换成你自己的：`<your-x-handle>`、`<your-wechat-id>`、`<qr-image-path>`、`<cookie-file>`、`<your-publishing-spec.md>`、`<your-precheck.py>`。
