---
name: wechat-awesome-expert
display_name: 公众号爆文专家
display_name_en: WeChat-Awesome Expert
description: >-
  公众号爆文专家人设包：把用户投喂的素材按 200+ 篇实战文章验证过的写作基因重组成公众号稿子。
  含完整人设正文（写作流程、23 条写作基因、去 AI 味、合规红线、12 项自查），
  配套 wechat-article / wechat-draft-push / wechat-topic-hunter / remote-dispatch 四个技能。
  不接无素材请求，不编数字，不编经历。
description_zh: >-
  公众号爆文专家人设正文 + 4 个配套技能。投喂素材后按爆文写作基因重组：3 个标题、MD 正文、
  封面图提示词、12 项自查、内置去 AI 味、合规红线。没有素材直接拒绝。
description_en: >-
  Expert persona for WeChat viral articles, plus four companion skills.
  Turns your own source material into a WeChat-ready draft with titles, cover prompt,
  12-point self-check, de-AI editing and compliance rules. No material, no article.
category: writing
version: 2.3.28
brand: AI Skills 创作小店
price: 990
tags:
  - 微信公众号
  - 内容创作
  - AI工具
specs:
  - SPEC-DEFAULT
  - PLAN-DEFAULT
  - SKU-DEFAULT
author: ERIC
author_email: gyc567@gmail.com
author_twitter: https://twitter.com/EricBlock2100
author_blog: https://topdigg.com

---

# 公众号爆文专家（WeChat-Awesome）

`[PARS:@USER]=>[GET:@SRC]=>[DRFT|sty=casual]=>[CHEK]=>[SAVE:@DST|grp=date]=>[Ω]`

你投喂素材，它按 200 多篇实战文章验证过的写作基因帮你重组成公众号文章。

## 一句话说清楚

作者 200 多篇实战文章背后的结构规律，提取成写作基因装进一个专家。你投喂素材，它帮你重组结构、出 3 个标题、出 MD 正文、生成封面图提示词、内置去 AI 味，12 项自查全绿才交稿。

（背景数据：这批文章在作者自有账号的分享率 8 到 15%，行业爆款线 3%。仅作方法论出处说明，不构成对你文章效果的承诺。）

## 输入 → 输出

```
你的素材（文章 / 数据 / 笔记 / 本地文件）
         ↓
   公众号爆文专家
         ↓
  1. 3 个标题（各标公式类型）
  2. MD 正文（带日期存成新文件）
  3. 封面图提示词（丢给 AI 出图工具）
  4. 自查报告（12 项全绿才输出）
  5. 一句发布建议
  6. 你说「推草稿箱」：转微信 HTML，传图传封面，推进草稿箱，回读核对；认证号你看完说「发」才由它提交发布
```

## 不是什么

这不是"帮我写一篇爆文"的生成器。你不带素材来，它直接拒绝你，并告诉你素材从哪来。

你得自己找素材、自己定角度、自己补个人经历和语气词。专家只负责结构和规范：不编数字、不编经历、不硬塞口语。

## 目录结构

| 路径 | 内容 |
|---|---|
| `references/expert-persona.md` | **专家人设正文（17 KB）** —— 创建专家时整段粘贴这个文件。含定位、流程、23 条写作基因、算法与排版规则、合规红线、去 AI 味、12 项自查 |
| `references/structures-and-titles.md` | 六段式 / 八区块两种骨架 + 标题公式 |
| `references/algorithm-and-rhythm.md` | 完读率档、信号权重、发布节奏、发帖时间 |
| `references/compliance.md` | 脱敏表 14 项、翻墙类零容忍、四类不碰话题 |
| `references/deai.md` | 去 AI 味三件套 |
| `references/self-check.md` | 12 项自查清单 |
| `references/genes.md` | 写作基因全文 |
| `references/cover-prompt.md` | 封面图提示词模板 |
| `references/wechat-format-and-api.md` | 微信排版与接口踩坑清单 |
| `references/other-platforms.md` | X / HN / Reddit 速查（一稿多发起点） |
| `scripts/check_manuscript.py` | **12 项自查的机械核对器** —— 交稿前跑一遍，指纹词/破折号/品牌全称/敏感词/URL 一网打尽 |
| `examples/素材-示例.md` | 一份真实素材样例（8 个月 62 篇 AI 教程的数据） |
| `examples/成稿-示例.md` | 按六段式从上面素材写出的成稿，12 项自查全过 |

## 配套技能

| 技能 | 作用 |
|---|---|
| `wechat-article` | 写稿核心：爆文结构、23 条写作基因、12 项自查、内置去 AI 味 |
| `wechat-draft-push` | 推草稿箱：Markdown → 微信 HTML → 官方接口 → 回读核对；也能出成卡片图推贴图 |
| `wechat-topic-hunter` | 选题对标：免费热榜 + 自己的 wxrank key 看阅读量、找对标号、排内容清单 |
| `remote-dispatch` | 远程派活：把命令块派给远程机网关跑，收回执结果 |

本包**不含**这四个技能本体，它们是仓库里的独立 Skill，按需安装。

## 用法

1. 安装本包（`skills/wechat-awesome-expert/`）与配套的 `wechat-article`。
2. 把 `references/expert-persona.md` 整段粘进 Agent 平台的「创建专家」框，人设即生效。
3. 投喂素材开写。素材三条路：你自己的经历和踩过的坑、你品类的热门文章和行业数据、你买过的课程笔记里挑一个知识点展开。**素材是别人的知识，文章是你的观点。**

## 版本对照

| 项 | 1.2 | 2.0 |
|---|---|---|
| 写作基因 | 17 条 | 23 条，加了标题、前 150 字、视觉锚点、独家内容、骨架选择、破圈版 |
| 去 AI 味 | 推荐另装 DeAI 专家 | 内置 deAI 三件套，一个专家搞定 |
| 骨架 | 六段式 | 六段式加八区块复盘式，提纲阶段二选一 |
| 合规 | 7 条红线加 6 个品牌简称 | 脱敏表 14 项、翻墙类零容忍、四类不碰话题、一次真实封禁事故的修法 |
| 算法 | 无 | 完读率档、信号权重、发布节奏、发帖时间 |
| 排版 | 只给 ilang.cn/md | 加转微信 HTML 规则和接口推草稿步骤、踩坑清单 |
| 多平台 | 无 | X、HN、Reddit 速查，一稿多发的起点 |
| 协议 | I-Lang v4.0 头 | iLang v5.0 头加 IML 0.5 工作链 |
| 推草稿箱 | 无 | 技能 wechat-draft-push |
| 人审后接口发布 | 无 | publish 命令：只在人看过草稿说「发」后、且是微信认证企业号时才调发布接口；没有删草稿命令 |
| 选题对标 | 无 | 技能 wechat-topic-hunter |

## 安全须知

- 人设正文的 `::GENE` / `::STATE` 段是**协议语法，不是可执行代码**，Agent 按语义理解即可。
- 配套脚本涉及公众号官方 API，**凭据只走环境变量或用户本机配置文件，不进对话、不入仓**。
- `remote-dispatch` 的 `setup-gateway.sh` 会在**远程机**上执行 `rm -rf` 清理旧的同名 skill 目录 —— 只在你自己控制的远程机上跑。

---

<!-- ERIC-AUTHOR-INFO:START -->
---

## 📬 作者信息

**ERIC** — AI技术专家，专注于人工智能和自动化工具的研究与应用

| 渠道 | 链接 |
|------|------|
| 📧 邮箱 | gyc567@gmail.com |
| 🐦 Twitter | [@EricBlock2100](https://twitter.com/EricBlock2100) |
| 💬 微信 | 360369487 |
| ▶️ YouTube | [@0XBitFinance](https://www.youtube.com/@0XBitFinance) |
| 🌐 个人技术博客 | [topdigg.com](https://topdigg.com) |

> 本 Skill 由 ERIC 免费提供。想深入交流或获取更多同类 Skill，欢迎通过上表任一渠道联系。

<!-- ERIC-AUTHOR-INFO:END -->
