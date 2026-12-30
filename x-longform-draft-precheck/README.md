# x-longform-draft-precheck

X 长文写作/改写/存草稿/发布前的确定性预检门禁：收藏四门禁（前 1/4 亮交付物全貌、标题数字+交付物、结尾可执行指令、系列互链）、原文配图清点、占位符扫描、封面规则、当日发文账本（篇数上限/间隔/防重复）、草稿链接回报格式、已发布文章修复试点流程。

## 触发
写/改 X 长文、存草稿、换封面、排期发布、修草稿时使用。

## 安装
对你的 Agent 说一句：

```
分析并安装 https://github.com/gyc567/great-skill-center/tree/main/x-longform-draft-precheck
```

## 依赖与配置
- 你自己的 `<your-publishing-spec.md>`：文末固定件、账号链接 https://x.com/<your-x-handle>、联系方式 <your-wechat-id>、二维码图 `<qr-image-path>`（带有效期）。
- 你自己的 `<your-precheck.py>`：按 spec 写机检（四门禁/文末件/二维码有效期/标题长度等），存草稿前必跑全过。
- 底层开源工具（致谢）：twitter-cli https://github.com/jackwener/twitter-cli 、kaitox-toolkit https://github.com/kuangjiajia/kaitox-toolkit 。

## 红线
- Cookie 路线复用登录会话调 X 私有接口违反 X 条款，有限流/封号风险，自行承担；`<cookie-file>` 权限 600、绝不提交/分享 cookie 值、用前验活、401 删文件。合规替代：X 官方 API。
- precheck 不过不存草稿；过期二维码绝不沿用；配额满/间隔不足/重复文案一律 HOLD，沉默不等于批准超框发布。
- 不编数字：他人收入/播放/销量标注转述，未拿到写未记录。
