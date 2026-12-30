# wechat-article-to-x-longform

把微信公众号文章（mp.weixin.qq.com 链接）改写成中文 X 长文并存入草稿箱：去掉所有商标品牌名、原文配图全部保留进对应段落、题图从原文截取裁 16:9、收藏四门禁、precheck 全过、只存草稿不发布。

## 触发
发来微信文章链接并要求写推特/X 长文、存草稿时使用。

## 安装
对你的 Agent 说一句：

```
分析并安装 https://github.com/gyc567/great-skill-center/tree/main/wechat-article-to-x-longform
```

## 依赖与配置
- 占位符先换成你自己的：`<your-x-handle>`、`<your-wechat-id>`、`<qr-image-path>`、`<cookie-file>`、`<your-publishing-spec.md>`、`<your-precheck.py>`。
- 底层开源工具（致谢）：twitter-cli https://github.com/jackwener/twitter-cli 、kaitox-toolkit https://github.com/kuangjiajia/kaitox-toolkit 。

## 红线
- 只存草稿箱，不发布、不排期（当次明确指令除外）；同题已有草稿不重复建。
- 商标品牌名一个不留，包括标题、话题标签、图片说明和图内水印。
- Cookie 路线复用登录会话调 X 私有接口违反 X 条款，有限流/封号风险，自行承担；cookie 值绝不提交/分享。合规替代：X 官方 API。
- 原文数字转述标注，未核实不写成事实；抓不到原文全文先报告不编。
