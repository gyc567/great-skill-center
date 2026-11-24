# 社媒批量采集器（social-media-crawler）

> 品牌：AI Skills 创作小店 · ERIC AI技术专家

12 个平台（小红书 · 抖音 · TikTok · B站 · 快手 · 微博 · 闲鱼 · 淘宝 · 京东 · X · 12306 · 即梦）
共 **319 条已实现命令**，一个 CLI 统一调用，输出统一 JSON，导出 JSON / CSV / SQLite + 词云 + HTML 报告。

---

## 能力

| 能力 | 说明 |
|---|---|
| 关键词搜索 | `catbus xhs item search "关键词" --limit 50` |
| 作品详情 | 标题、正文、点赞、收藏、作者、发布时间 |
| 一级评论 + 二级回复 | 保留「谁回复了谁」的层级关系 |
| 博主主页 | `catbus xhs user items "MS4wLjAB..." --all` |
| 媒体下载 | 图片 / 视频 |
| 批量任务 | `catbus crawl`，**支持断点续爬**（已采过自动跳过） |
| 导出 | JSON / JSONL / CSV（Excel 直开）/ SQLite |
| 可视化 | `catbus wordcloud` 词云、`catbus ui` 本地网页界面 |

## 安装

```bash
bash scripts/install.sh
```

或手动：

```bash
npm i -g catbus-cli
catbus version && catbus doctor
```

**环境要求**：Node `^22.22.2 || ^24.15.0 || >=26.0.0`。纯 Node 实现 —— **不需要 Python，不需要开浏览器**。

## 登录

```bash
catbus xhs auth login     # 终端出二维码，扫码
catbus auth list           # 查看所有账号状态
catbus auth use --account my-xhs
```

> 建议用小号，不要用常用主号：写操作会触发风控，可能让登录态失效。

## 常用命令

```bash
# 内容搜索
catbus xhs item search "露营装备" --limit 50 --sort popular
catbus douyin item search "咖啡 探店" --time week --limit 30

# 评论（含二级回复）
catbus douyin comment list 7123456789012345678 --all

# 博主全部作品
catbus xhs user items "MS4wLjABAAAA..." --limit 100

# 电商选品
catbus xianyu item search "露营椅" --limit 50
catbus taobao item search "便携榨汁杯" --limit 30

# 批量任务 + 报告
catbus crawl run my-task
catbus wordcloud comments.json -o 云图.png
catbus ui
```

## 平台速查

| 平台 | id | `item` 是 | 登录 | 亮点 |
|---|---|---|---|---|
| 小红书 | `xhs` | 笔记 | 扫码（常被拦） | 搜索·评论·博主·下载 |
| 抖音 | `douyin` | 作品 | 扫码 | 搜索·评论·直播·私信 |
| TikTok | `tiktok` | 视频 | cookie | 搜索·评论·下载 |
| B 站 | `bilibili` | 稿件 | 扫码 | 搜索·评论·下载 |
| 快手 | `kuaishou` | 作品 | 扫码 | 搜索·评论·下载 |
| 微博 | `weibo` | 微博 | cookie | 搜索·详情·用户 |
| 闲鱼 | `xianyu` | 闲置商品 | 扫码 | **选品 · 价格带** |
| 淘宝 | `taobao` | 商品 | cookie | **选品 · 店铺** |
| 京东 | `jd` | 商品 SKU | 扫码 | **比价 · SKU** |
| X | `x` | 推文 | cookie | 搜索·详情·下载 |
| 12306 | `12306` | 车次 | **免登录** | 余票·票价·中转 |
| 即梦 | `jimeng` | 作品 | 浏览器授权 | AI 生图多账号 |

## 文档

| 文件 | 内容 |
|---|---|
| `references/commands.md` | 全部命令、选项、输出字段 |
| `references/platforms/<id>.md` | 单平台能力、参数、坑 |
| `references/workflows/collect.md` | 采集流程设计 |
| `references/workflows/errors.md` | 报错排查 |
| `references/workflows/write.md` | 发布 / 评论 / 点赞 |
| `references/workflows/live-msg.md` | 直播弹幕、私信 |

## 已知限制

- 平台之间能力差异大，**调用前先查**：`catbus platforms xhs`
- 写操作（发布/评论/点赞/私信）需设备风控头，实测常被拦（`RISK_CONTROL`）。遇错请停下来告知用户，不要在常用账号上反复尝试
- 小红书扫码登录常被拦，可用 app 端 cookie 或换时段
- 京东 / 即梦依赖 ONNX 模型文件（`npm run assets:jd` / `assets:ocr` 下载），未下载时相关功能不可用
- 平台接口随时可能变；失败时先读返回 JSON 里的 `error.hint`，不要盲目重试

## 合规

只采**公开可见**内容；遵守各平台服务条款与当地法律；控制频率（默认间隔 2 秒，不要调快）；只采需要的字段并妥善保管输出文件。本工具不提供账号，也不帮人机验证。

采集到的他人内容用于分析可以；二次分发、或拿去训练/转卖内容本身是另一回事。

## 出处与授权

CLI 来自 **[OpenMediaCrawl](https://github.com/Tommyapi/OpenMediaCrawl)**（MIT，© 2026 cv-cat / tommyapi），
底层 **[catbus](https://github.com/cv-cat/catbus)**（MIT，© 2026 cv-cat）。MIT 允许商用，条件是保留版权与许可声明 ——
已完整保留在 [LICENSE](LICENSE)。

`references/` 下的平台与工作流文档来自上游 `catbus` Skill 文档，遵循同一 MIT 许可。

> **与 MediaCrawler 的关系**：`NanmiCoder/MediaCrawler`（71k star）是同类项目，但采用
> **NON-COMMERCIAL LEARNING LICENSE 1.1**，明确禁止商业用途，且需要 Python + Playwright + Node
> 执行混淆 JS 签名。本 Skill **未复制其任何代码**，走 MIT 独立实现路线。

联系方式：gyc567@gmail.com · 微信 360369487 · Telegram @EricBlock2100 · https://topdigg.com
