---
name: social-media-crawler
description: 批量采集小红书、抖音、TikTok、B站、快手、微博、闲鱼、淘宝、京东、X、12306、即梦 12 个平台的公开内容与评论（搜索、作品详情、博主主页、一级评论、二级评论、媒体下载），导出 JSON/CSV/SQLite，并生成词云和 HTML 报告。用于竞品调研、选品找货源、选题灵感、用户需求挖掘、舆情监测、爆款拆解。 Batch-collect posts, comments and media from 12 Chinese/global social platforms with one CLI and export JSON/CSV/SQLite plus a word cloud and HTML report — for competitor research, product sourcing, content ideation and sentiment monitoring.
---

# 社媒批量采集器 —— 12 平台一键抓

> 品牌：AI Skills 创作小店

## 一、是什么

一句话：**把某个平台上的内容和评论，按关键词或链接批量抓下来，变成能直接分析的表格。**

```text
关键词 / 链接
  └─ 平台搜索（小红书 / 抖音 / B站 / 微博 / 闲鱼 / 淘宝 …）
       └─ 作品详情（标题、正文、点赞、收藏、作者、发布时间）
            └─ 一级评论 + 二级回复（谁回复了谁）
                 └─ 媒体下载（图片 / 视频）
                      └─ 导出：JSON / JSONL / CSV / SQLite / 词云 / HTML 报告
```

**核心价值**：真实用户在真实场景下的表达，是一手需求数据。竞品评论区 = 别人已经验证过的卖点；差评区 = 别人踩过的坑；闲鱼/淘宝 = 现成的选品和价格带。

---

## 二、开始之前

### 1. 装 CLI（唯一必需步骤）

```bash
npm i -g catbus-cli
catbus version && catbus doctor
```

`doctor` 会逐项检查 Node 版本、配置目录、VM、HTTP 栈、画布。**全绿再往下走。**

> 需要 Node `^22.22.2 || ^24.15.0 || >=26.0.0`，纯 Node、无需 Python、无需开浏览器。

### 2. 登录

大多数采集动作需要登录态。**扫码登录，不要用用户的常用主号**（写操作会触发风控，可能让登录态失效）：

```bash
catbus xhs auth login        # 终端出二维码，扫码
catbus auth list              # 看所有平台、所有端的账号状态
catbus auth use --account my-xhs
```

---

## 三、四条最常用的命令

### 关键词搜索某平台的内容

```bash
catbus xhs item search "露营装备" --limit 50 --sort popular
catbus douyin item search "咖啡 探店" --time week --limit 30
```

### 抓某条内容的评论（含二级回复）

```bash
catbus douyin comment list 7123456789012345678 --all
catbus xhs comment list "https://www.xiaohongshu.com/explore/abc123" --all
```

### 抓某个博主的全部作品

```bash
catbus xhs user items "MS4wLjABAAAA..." --limit 100
catbus douyin user items "https://www.douyin.com/user/MS4wLjABAAAA..." --all
```

### 电商选品 / 找货源

```bash
catbus xianyu item search "露营椅" --limit 50
catbus taobao item search "便携榨汁杯" --limit 30
catbus jd item search "无线鼠标" --limit 30
```

---

## 四、批量采集任务（`crawl`）

要一次跑多个关键词 / 多个平台，用 `crawl` 批量命令，**支持断点续爬**（已采过的自动跳过）：

```bash
catbus crawl --help          # 先看参数
catbus crawl run <任务名>
catbus crawl list
```

词云与报告：

```bash
catbus wordcloud comments.json -o 云图.png
catbus ui                    # 本地网页界面，点点就能跑
```

---

## 五、平台速查（12 个平台 / 319 条命令）

| 平台 | id | `item` 是 | 登录 | 能做什么 |
|---|---|---|---|---|
| 小红书 | `xhs` | 笔记 | 扫码（常被拦） | 搜索·详情·评论·博主·下载 |
| 抖音 | `douyin` | 作品 | 扫码 | 搜索·详情·评论·直播·私信·下载 |
| TikTok | `tiktok` | 视频 | cookie | 搜索·详情·评论·下载 |
| B 站 | `bilibili` | 稿件 | 扫码 | 搜索·详情·评论·下载 |
| 快手 | `kuaishou` | 作品 | 扫码 | 搜索·详情·评论·下载 |
| 微博 | `weibo` | 微博 | cookie | 搜索·详情·用户 |
| 闲鱼 | `xianyu` | 闲置商品 | 扫码 | **搜索·详情·卖家** ← 选品神器 |
| 淘宝 | `taobao` | 商品 | cookie | **搜索·详情·店铺** ← 选品神器 |
| 京东 | `jd` | 商品 SKU | 扫码 | **搜索·详情·价格** ← 选品神器 |
| X | `x` | 推文 | cookie | 搜索·详情·用户·下载 |
| 12306 | `12306` | 车次 | **免登录** | 车站·余票·票价·中转 |
| 即梦 | `jimeng` | 作品 | 浏览器授权 | AI 生图多账号切换 |

> 完整命令、参数、字段见 `references/commands.md`；单个平台的坑和参数见 `references/platforms/<id>.md`；批量工作流见 `references/workflows/*.md`。

---

## 六、先查能力，再调用

平台之间差别很大，**调用前先查，不要猜**：

```bash
catbus platforms xhs          # 该平台每条命令的状态、是否要登录、坑
catbus <platform> <resource> --help
```

规范词统一：笔记/视频/推文/商品一律叫 `item`，搜索叫 `search`，收藏夹叫 `folder`，私信叫 `msg`。用原生叫法（`note`、`video`）会报 `UNSUPPORTED`。

---

## 七、常见问题

| 现象 | 原因与处理 |
|---|---|
| `AUTH_REQUIRED` | 没登录。`catbus <platform> auth login` 扫码 |
| `RISK_CONTROL` | 触发风控。**停下来**，换账号或降频，别在常用号上硬试 |
| `USAGE` | 参数名错。看 `--help`，`-` 开头的参数要放在 `--` 之后 |
| 扫码被拦（小红书常见） | 用 app 端 cookie 或换时段 |
| 写操作跑不通 | 发布/评论/点赞要设备风控头，实测常被拦。**先告诉用户，不要自动尝试** |

**兜底**：任何命令失败都会返回结构化 JSON（`ok` / `error.code` / `error.hint`），先读 `hint` 再决定下一步，不要盲目重试。

---

## 八、合规与边界

- 只采**公开可见**的内容，遵守各平台服务条款与当地法律（个保法、数据安全法等）
- 控制频率：默认间隔 2 秒，**不要调快**，调快必然触发风控
- 只采你需要的字段，输出文件妥善保管
- 本工具**不提供账号**，也**不帮人机验证**；验证码/风控要用户自己处理
- 采集到的是**对方的公开内容**，用于分析可以；二次分发他人内容、拿去训练/商用转卖内容本身是另一回事，别做

---

## 九、故障排查速查

| 症状 | 看这里 |
|---|---|
| 批量任务中断 | `references/workflows/errors.md` |
| 采集流程设计 | `references/workflows/collect.md` |
| 写操作/发布 | `references/workflows/write.md` |
| 直播弹幕、私信 | `references/workflows/live-msg.md` |

---

## 十、出处与授权

CLI 来自 **[OpenMediaCrawl](https://github.com/Tommyapi/OpenMediaCrawl)**（MIT，© 2026 cv-cat / tommyapi），其底层 **[catbus](https://github.com/cv-cat/catbus)**（MIT，© 2026 cv-cat）。

MIT 许可允许商用，条件是保留版权声明与许可声明 —— 已完整保留在 [LICENSE](LICENSE)。

> 另注：`NanmiCoder/MediaCrawler` 是同类项目（7 平台，71k star），但采用 **NON-COMMERCIAL LEARNING LICENSE 1.1**，明确禁止商业用途，且需要 Python + Playwright + Node 执行混淆 JS 签名。本 Skill 未复制其任何代码，走的是 MIT 的独立实现路线。

联系方式：邮箱 gyc567@gmail.com · 微信 360369487 · Telegram @EricBlock2100
