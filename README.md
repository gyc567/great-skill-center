# AI Skills 创作小店

> **161 个可直接投产的 AI Agent Skills** —— 营销增长、视频电影、内容创作、开发工程、个人 IP、电商出海六大领域，全部免费使用。

[![Skills](https://img.shields.io/badge/Skills-161-blue)](skills/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Author](https://img.shields.io/badge/author-ERIC-orange)](https://topdigg.com)

---

## 这是什么

一个**精选、验证过、可直接使用**的 AI Agent Skills 仓库。

每个 Skill 都是一个独立目录，包含 `SKILL.md` 主文件加上配套的 `references/`、`templates/`、`scripts/`、`assets/`，可以单独取用、单独安装、单独卖。

- **不是**一堆提示词合集 —— 每个 Skill 都有可执行脚本、有质检工具、有失败边界
- **不是**简单的目录堆砌 —— 全部统一了品牌、作者信息、规格标识
- **不是**只给别人看的 —— 装上就能跑，不依赖本仓库其它 Skill

---

## 快速开始

### 方式一：直接复制（推荐）

```bash
git clone https://github.com/gyc567/great-skill-center.git
cp -r great-skill-center/skills/你的目标skill ~/.agents/skills/
```

### 方式二：整个装上

```bash
git clone https://github.com/gyc567/great-skill-center.git
cp -r great-skill-center/skills/* ~/.agents/skills/
```

### 方式三：单个下载

```bash
npx degit gyc567/great-skill-center/skills/geo-audit ~/.agents/skills/geo-audit
```

> 所有 Skill 的 `SKILL.md` 位于各自目录根部，可直接被 Claude Code / Cursor / Codex / Hermes Agent / OpenHands 等支持 agentskills.io 规范的工具加载。

---

## 六大分类

### 🎬 视频与电影（44）

电影级视觉语言、AI 视频提示词、成片合成、动效引擎。

| Skill | 说明 | 定价 |
|-------|------|------|
| `viral-video-copy` | 一键复制爆款视频 — 链接进去逐镜头拆钩子/结构/停留点，提炼公式换皮出新脚本+分镜+提示词，附复刻卡机械校验器 | ¥29.9 |
| `anime-short-daily` | 动漫短视频日更流水线 — 配音先行 + 人物卡锁定 + 链式生成逐段质检，每天一条 55–70 秒竖屏动漫对话短片，附成片机械校验器 | ¥29.9 |
| `realistic-landscape-video-pipeline` | 写实风景短片生产线 — 母图定光线 → 双联切 6 首帧 → 6 段原生声 → 32.0s 剪辑，附 4 个机械校验器 | ¥29.9 |
| `ai-short-drama-sales-generator` | AI 短剧带货一键生成器 — 前 30 秒高能短剧 + 后 10 秒反转带货，先声后画 + 5 个机械校验器 | ¥39.9 |
| `alien-commerce` | 外星人科普剧情带货 — 原创外星人 IP + 地球人搭档，冲突开场 → 缩小进微观世界揭露旧工具痛点 → 商品中段登场 → 实拍演示 → 多场景收尾，49 秒短版 / 约 2 分钟长版双骨架，附角色三视图与分段提示词 + 合规节奏校验器 | ¥29.9 |
| `charles-video-maker` | Charles 视频制作大师 — 代码逐帧渲染 + 配音流水线 + 事实核查 + 抖音复刻 | ¥39.9 |
| `cinematic-director-language` | 电影导演视觉语言大师 — 20 方法论模块 + 12 位导演镜头语法 | ¥39.9 |
| `cinematic-ad-film-master` | 电影广告大片大师 — 把普通产品拍成奢侈品级大片 | ¥29.9 |
| `ai-shortfilm-prompt` | AI 短片提示词大师 — 25 个中英双语场景模板 | ¥19.9 |
| `product-short-video-master` | 产品短视频自动化大师 — 从一张图到成片全流程 | ¥19.9 |
| `pinned-video-master` | 个人 IP 置顶视频生成大师 — 30 秒「我是谁」视频 | ¥39.9 |
| `framefields` / `framefields-compose` / `framefields-effects` / `framefields-render` | WebGPU 代码视频 — 渲染 / 动画 / VFX / 导出四件套 | ¥9.9~19.9 |
| `video-shot-craft` | 电影级产品视频 — Remotion + 2.5D 运镜 | ¥19.9 |
| `ffmpeg` / `gsap-plugins` / `beautiful-mermaid` / `d3-viz` | 视频处理 / GSAP 特效 / 图表渲染 / 交互可视化 | ¥9.9~19.9 |
| `action-scene-director` / `cinematic-asset-designer` / `travel-film-director` | 动作打戏 / 概念美术 / 文旅宣传片 | ¥14.9 |
| `miora-video-studio-cn` / `short-video-scripter` / `douyin-video-publish-sop` | 视频工作台 / 短视频脚本 / 抖音发布 SOP | — |
| `agentcut-video-studio` | AI 视频剪辑工作室 — 60+ 动效组件 + 8 套风格 + Remotion 渲染 | ¥39.9 |
| `code-film-studio` | 代码电影工作室 — Node 驱动的电影级视觉引擎 | ¥39.9 |
| `remotion-video-master` | Remotion 视频编程大师 — 代码化视频 + 教程场景驱动 | ¥29.9 |
| `animation-vocabulary` / `find-animation-opportunities` / `improve-animations` / `review-animations` | 动效词汇表 / 动效机会挖掘 / 动效改进 / 动效评审 | ¥9.9 |
| `awesome-seedance` | Seedance 视频提示词库 | — |
| `hyperframes` | HTML 写视频 — 9 个子 Skill 的浏览器渲染视频框架（Apache-2.0） | ¥39.9 |
| `animated-explainer-skills` | Kurzgesagt 风格动画讲解 — 4 个子 Skill，单文件 HTML 产出 | ¥39.9 |
| `explainer-video-skills` | 讲解视频合集 — 脚本/分镜/渲染 + 图表·白板·等距动画 | ¥29.9 |
| `manim-skill` | Manim 数学动画 — CE 与 GL 双版本最佳实践 + 可运行示例 | ¥29.9 |
| `higgsfield-skills` | Higgsfield AI 合集 — 9 个子 Skill，图像/视频/3D/音频生成 | ¥39.9 |
| `vox-explainer` | Vox 风格解说视频 — 一个提示词到成片（脚本→关键帧→配音→成片） | ¥29.9 |
| `knowledge-explainer-skill` | 文档转讲解动画 — Remotion 渲染，纯本地不依赖云 API | ¥19.9 |
| `science-content-ppt` | 科普内容转 PPT 风格动画网页 — 双模式（仿 PPT 轮播 / 流程图） | ¥19.9 |
| `visual-explainer-skill` | 视觉讲解图 — 白板/信息图/幻灯/思维导图/线框稿 | ¥29.9 |
| `whiteboard-explainer` | 白板手绘风讲解视频 — HyperFrames 架构，逐元素隔离作画 | ¥19.9 |

### 📈 营销与增长（38）

GEO（生成式引擎优化）全链路、竞品情报、关键词研究、爆款公式。

| Skill | 说明 | 定价 |
|-------|------|------|
| `geo-audit` | AI 全站 GEO 审计大师 — 让 ChatGPT / Perplexity 引用你 | ¥39.9 |
| `geo-proposal` / `geo-report` / `geo-report-pdf` | 客户方案书 / 交付报告 / PDF 导出 | ¥29.9 / 19.9 / 14.9 |
| `geo-citability` / `geo-content` / `geo-schema` / `geo-technical` | 可引用性 / 内容质量 / 结构化数据 / 技术审计 | ¥19.9 |
| `geo-brand-mentions` / `geo-prospect` / `geo-platform-optimizer` | 品牌扫描 / 线索挖掘 / 平台优化 | ¥19.9 |
| `geo-compare` / `geo-crawlers` / `geo-llmstxt` | 竞品对比 / 爬虫分析 / llms.txt 生成 | ¥9.9 |
| `audit` / `competitors` / `keywords` / `strategy` | 社媒搜索审计 / 竞品情报 / 关键词研究 / 增长策略 | ¥9.9 |
| `xhs-title-formula` / `viral-headlines` / `hook-writer-pro` / `x-emotion-hook` | 小红书标题公式 / 爆款标题 / 钩子写作 | — |
| `wechat-article` / `wechat-draft-push` / `wechat-topic-hunter` | 公众号爆文 / 草稿推送 / 选题猎手 | ¥9.9 |
| `wechat-awesome-expert` | 公众号爆文专家人设包 — 23 条写作基因 + 去 AI 味 + 合规红线 + 12 项自查，配 4 个配套技能 | ¥39.9 |
| `douyin-script-master` / `douyin-search-word-ending` | 抖音脚本 / 结尾热搜词截图法 | — |
| `launch-skill` | 产品上线全流程启动 | ¥39.9 |
| `link-ops-master` | 短链与归因运营大师 — 命名规范 / UTM / A-B / 转化回传 | ¥29.9 |
| `x-account-analyzer` / `x-algorithm-expert` / `x-research-master` / `tweet-composer` | X 账号诊断 / 算法机制 / 深度研究 / 推文创作 | ¥9.9 |
| `timezone-information-arbitrage` | 时区信息套利 — 跨时区信息差机会挖掘 | — |
| `fabe-sales-script` | FABE 销售法则 — 特点→优势→利益→证据，带机械校验器 | ¥19.9 |
| `douyin-comment-crawler` | 抖音评论抓取 — 一级评论 + 二级回复，纯 Python 签名，导出 CSV/JSON | ¥29.9 |
| `social-media-crawler` | 社媒批量采集 — 12 平台（小红书/抖音/B站/闲鱼/淘宝…）319 条命令，评论+词云+HTML报告，MIT 可商用 | ¥39.9 |
| `cutaway` | 3D 拆解动画大师 — 一张图生成会自己拆开的 3D 场景，单文件 HTML + 60fps 影片 + 同步配乐（MIT） | ¥39.9 |
| `tk-product-picker` | TK 跨境选品雷达 — 0 元数据源每天自动交爆款清单，只认增速不认总量，毛利/需求真实性/合规三道闸门 + 饱和预警 | ¥29.9 |
| `tk-ugc-slideshow` | TK 图文轮播闭环 — 竞品调研 → 真实案例选题 → 钩子 A/B → 逐页文案四门禁 → AI 配图 → 本机渲染叠字 + 机械校验器 → 发布包 → 数据回流诊断矩阵 | ¥29.9 |

### ✍️ 内容创作（19）

去 AI 味、选题、跨平台改写、信息图、复盘。

| Skill | 说明 | 定价 |
|-------|------|------|
| `articulate-yourself-intelligently` | 清晰表达生产线 — 8~10 条核心观点库 + 微型故事/金字塔/跨域综合三框架，附观点库与成稿校验器 | ¥29.9 |
| `topic-radar` | 爆款选题雷达 — 只认增速不认总量，T0 基线 + T1 复扫算 Δviews/h，三道拦截（过期/水帖/推广）+ 痛点钩子，每天交 3 个能拍的选题，附机械校验器 | ¥29.9 |
| `writing-dna-skill` | 写作蒸馏器 — 6 层写作 DNA 蒸馏 + 8 条去 AI 味实测规则 | ¥29.9 |
| `ai-humanizer` | AI 痕迹去除师 — 识别并清除 74 种 AI 写作特征 | — |
| `content-topic-generator` / `content-writing-style` / `content-publish-precheck` | 选题 / 风格底盘 / 发布前检查 | — |
| `infographic-master` / `social-review-master` / `social-monthly` | 信息图设计 / 社媒复盘 | ¥9.9 |
| `article-replatformer` / `argument-structure-master` / `x-original-content-creator` | 跨平台改写 / 论证结构 / 原创内容 | — |
| `youtube-monthly` / `post-writer-pro` / `thread-writer-pro` | 月度总结 / 长文 / 长帖写作 | — |
| `content-strategy-pro` | 内容策略大师 — 选题到分发的完整策略 | ¥9.9 |
| `meeting-secretary` | 会议纪要大师 — 录音转结构化纪要 + 待办 | ¥9.9 |
| `story-studio` | 故事工坊 — 选题→文案→配音→配图→剪映草稿一条龙（CC BY-NC-SA 4.0） | 非商用 |

### 🛠️ 开发与工程（17）

代码审查、证明式校验、前端月报、PPT、技术文档。

| Skill | 说明 | 定价 |
|-------|------|------|
| `ai-proofreading-pro` / `litprog-skill` | 证明式校验 / Literate Programming | — / ¥9.9 |
| `frontend-monthly` / `frontend-slides` / `guizang-ppt-skill` / `slides-master` | 前端月报 / 幻灯片 | — |
| `prototype` / `reading-comprehension-master` / `distribb-skill` | 原型 / 阅读理解 / 分发 | — |
| `github-skill-audit-install` / `security-audit-master` | Skill 审计安装 / 安全审计 | — |
| `vocabulary-tiering-master` | 词汇分层大师 — 分级词表构建与记忆优化 | ¥9.9 |
| `claude-gateway-integration` | Claude Gateway 接入指南 — Anthropic 兼容网关实测分析 + 端点探测脚本 | ¥19.9 |

### 🎨 设计与可视化（13）
| `ub-quality-gates` | 极致代码质量门大师 — Uncle Bob 纪律 + CRAP/重复/变异测试三道自动门禁 | ¥29.9 |
| `ub-mode` | Uncle Bob 编程纪律原版 — 先能跑、再正确、后守纪律 | ¥9.9 |
| `free-model-router` | 免费模型路由大师 — OpenRouter 免费模型发现 + fail-closed 防扣费 + Pi 集成 | ¥19.9 |

等距插图、SVG、图表、UI 选型、幻灯片。

| Skill | 说明 | 定价 |
|-------|------|------|
| `anatomy` | 等距机器插图 — 用一台会动的真机器讲清概念（MIT，279 测试全通过） | ¥19.9 |
| `anatomy-business-charts` | 等距技术插图 — 商业场景图表 | — |
| `gzh-design` / `slides-master` / `guizang-ppt-skill` | 公众号排版 / 幻灯片 | ¥9.9 / — |
| `apple-design` / `emil-design-eng` / `pick-ui-library` | 苹果风格设计 / 设计工程 / UI 库选型 | — |
| `tailwind-design-system` / `midjourney-quick-ref` | Tailwind 设计系统 / MJ 速查 | ¥14.9 / — |
| `elevenlabs` | ElevenLabs 语音合成指南 | — |
| `flux-best-practices` | FLUX 图像生成最佳实践 | — |
| `answer-me-with-html` | 一页 HTML 讲解图 — Markdown 草稿自动渲染成自包含页面 | ¥29.9 |

### 💼 个人 IP 与商业（17）

| Skill | 说明 | 定价 |
|-------|------|------|
| `asset-trace` | 执行财产速查 — 律师向财产线索检索，34 线渠道矩阵 + 查全度核对表 + 调查令清单 | ¥29.9 |
| `industry-profit-pool-research` | 行业利润池研究 — 定位收入/利润集中点 + 外部进入权 7 维过滤 | ¥29.9 |
| `company-value-chain-review` | 企业价值链复盘 — 这家靠什么活 + 价值如何变成现金 | ¥19.9 |
| `personal-ip-master` | AI 个人 IP 打造大师 — 人设 / 内容 / 变现全链路（CC BY-NC 4.0） | 非商用 |
| `interview-100` | 面试题库 | — |
| `weekly-report-template` | 周报模板 | — |
| `sales-brain` / `sales-ops` / `remote-dispatch` | 销售脑 / 销售运营 / 远程任务调度 | ¥9.9 |

| `service-ops-master` | 极致服务运营大师 — 服务信条 / 26 项权益 / 裂变 SOP / 完整话术库 | ¥39.9 |
| `company-valuation-master` | 企业估值大师 — 投融资估值建模 | ¥29.9 |
| `earnings-preview-master` | 财报预期大师 — 业绩前瞻与预期差分析 | ¥19.9 |
| `life-decision-master` | 人生决策大师 — 结构化决策框架 | ¥9.9 |
| `options-payoff-visualizer` | 期权收益可视化 — 盈亏结构直观呈现 | — |
| `stock-monthly` / `stock-correlation-analyst` / `stock-strategy-collection` | 月度复盘 / 相关性分析 / 策略合集 | ¥9.9 |

### 🧰 集合包（9 个目录）
| `cinecode` | 代码电影引擎 — Quick/Film 双模式，60 套视觉风格，输出 -14 LUFS MP4 | ¥39.9 |
| `awesome-seedance` | Seedance 视频提示词库 | — |
| `koubo-video-pipeline` | 口播短视频全流程流水线 | ¥29.9 |
| `fabe-sales-script` | FABE 销售法则 — 产品特点→销售话术，内置校验器 | ¥19.9 |
| `estack-lead-mining` | 抖音评论线索挖掘 | — |
| `answer-me-with-html` | 一页 HTML 讲清复杂问题 — 14 种组件，零依赖 CLI | ¥29.9 |
| `writing-dna-skill` | 写作蒸馏器 — 6 层写作 DNA + 去 AI 味规则集 | ¥29.9 |
| `claude-gateway-integration` | Claude Gateway 接入指南 — Anthropic 兼容网关实测分析 | ¥19.9 |
| `skill-repo-maintenance` | Skill 仓库维护闸门 — 多端同步 + 一致性检查 + 凭据扫描 | ¥19.9 |
| `anbeime` / `best` / `garden` / `ecommerce` / `youtube-skills` / `chinese-social-pack` / `productivity-pack` | 多 Skill 集合包 — 分别收录 66 / 16 / 5 / 39 / 12 / 4 / 4 个子 Skill | — |
| `meeting-secretary` | 会议纪要与行动项 | — |
| `resume-report-maker` | 简历与报告生成 | — |
| `stock-correlation-analyst` | 股票相关性分析 | — |
| `stock-monthly` | 股票月度策略 | — |
| `stock-strategy-collection` | 股票策略合集 | — |

按场景打包的组合目录，内含多个完整 Skill：

`anbeime/`（61 个 · 视频与电商全家桶）· `best/`（15 个 · 办公文档全套）· `ecommerce/`（38 个 · 跨境电商）· `youtube-skills/`（12 个 · YouTube 全流程）· `chinese-social-pack/`（4 个）· `garden/`（5 个 · 设计与内容）· `productivity-pack/`（4 个）· `resume-report-maker/` · `great/`

---

## 目录结构

```
great-skill-center/
├── skills/
│   ├── geo-audit/
│   │   ├── SKILL.md          # 主文件（agentskills.io 规范）
│   │   ├── references/       # 深度参考文档
│   │   ├── templates/        # 可直接填写的模板
│   │   ├── scripts/          # 可执行脚本
│   │   └── assets/           # 静态资源
│   ├── cinematic-director-language/
│   └── ...
├── scripts/
│   └── brand-inject.py       # 批量注入作者信息（幂等）
├── docs/
├── SKILLS.md                 # 技能总览
├── SKILLS_INDEX.md           # 索引
├── AUDIT_REPORT.md           # 质量审计报告
└── README.md
```

---

## 设计原则

| 原则 | 说明 |
|------|------|
| **自包含** | 每个 Skill 独立可用，不强依赖其它 Skill |
| **可验证** | 脚本能跑出真实结果，不返回伪造输出 |
| **有边界** | 明确写出能力边界与红线，不越界承诺 |
| **统一规格** | `SPEC-DEFAULT` / `PLAN-DEFAULT` / `SKU-DEFAULT` |
| **带质检** | 关键 Skill 内置体检工具，生成前先自检 |
| **中英双语** | 面向出海场景的 Skill 提供双语版本 |

---

## 贡献

发现问题和改进建议，欢迎直接联系 ERIC（见下方联系方式），或提 Issue / Pull Request。

新增 Skill 请遵循 `skills/` 下现有规范：`SKILL.md` 置于目录根部、frontmatter 完整、附 `references/` 或 `templates/`。

---

## ⚠️ 许可说明：哪些 Skill 不能卖

本仓库收录的 Skill 分两类：

- **可商用** —— 采用 MIT / Apache-2.0 等宽松许可，可打包在 SkillPay 上架售卖。
- **仅非商用** —— 采用 CC BY-NC-SA 4.0 等限制性许可，**只供学习研究与个人非商业创作**，
  严禁商业转售、付费二次打包、商业课程分发或作为商业付费工具提供服务。

当前**仅非商用**收录的 Skill：

| Skill | 许可 | 作者 |
|---|---|---|
| `story-studio` | CC BY-NC-SA 4.0 | konlu |
| `personal-ip-master` | CC BY-NC 4.0 | 耳总（gyc567） |
| `yt-dlp` | yt-dlp 视频下载器：YouTube/B站/Twitter/TikTok/抖音等 1000+ 站点，画质字幕封面全选，SponsorBlock 去广告 | 免费 |


这类 Skill 的定价列标记为「非商用」，**不会在 SkillPay 上架**。若需商业使用，
必须事先取得原作者书面授权。

---

## 📬 联系作者

### ERIC

**AI技术专家，专注于人工智能和自动化工具的研究与应用**

### 联系方式与平台

| 渠道 | 链接 |
|------|------|
| 📧 邮箱 | [gyc567@gmail.com](mailto:gyc567@gmail.com) |
| 🐦 Twitter | [@EricBlock2100](https://twitter.com/EricBlock2100) ↗ |
| 💬 微信 | `360369487` |
| ▶️ YouTube 频道 | [@0XBitFinance](https://www.youtube.com/@0XBitFinance) ↗ |
| 🌐 个人技术博客 | [topdigg.com](https://topdigg.com) ↗ |

---

### 💼 定制化开发

**如果你需要把某个 Skill 改造成适合自己业务的样子，或者需要一套全新的定制 Skill —— 直接联系我。**

常见的定制方向：

- 把现有 Skill 适配到你自己的业务流程、数据源与输出格式
- 围绕你的行业场景封装垂直 Skill（例如你所在行业的 GEO 审计、选品分析、内容生产）
- 把多个 Skill 串成一条端到端流水线（建档 → 生产 → 分发 → 复盘）
- 私有化部署：把依赖的第三方 API 换成你自己的模型与接口
- 团队内部版本：统一规范、批量安装、内部培训材料

> **所有 Skill 均免费使用。** 定制化开发、付费咨询与商业授权，请通过上表任一渠道直接联系 ERIC，收到消息会尽快回复。

---

## 📄 许可

本仓库 Skills 遵循 MIT 许可发布（个别 Skill 保留原作者版权声明，见各 Skill 的 `LICENSE` 或 `metadata` 字段）。

**作者：ERIC — AI Skills 创作小店**
