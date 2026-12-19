# 公众号爆文专家（WeChat-Awesome Expert）

> 投喂素材，按 200+ 篇实战文章验证过的写作基因重组成公众号稿子。

作者 200 多篇实战文章背后的结构规律，提取成写作基因装进一个专家。你投喂素材，它帮你重组结构、出 3 个标题、出 MD 正文、生成封面图提示词、内置去 AI 味，12 项自查全绿才交稿。

## 一句话说清楚

**这不是"帮我写一篇爆文"的生成器。** 你不带素材来，它直接拒绝你，并告诉你素材从哪来。

你得自己找素材、自己定角度、自己补个人经历和语气词。专家只负责结构和规范：不编数字、不编经历、不硬塞口语。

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
  6. 你说「推草稿箱」：转微信 HTML，推进草稿箱，回读核对
```

## 目录

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 专家包说明与用法 |
| `references/expert-persona.md` | **专家人设正文（17 KB）** —— 创建专家时整段粘贴 |
| `references/genes.md` | 23 条写作基因全文 |
| `references/structures-and-titles.md` | 六段式 / 八区块骨架 + 标题公式 |
| `references/algorithm-and-rhythm.md` | 完读率档、信号权重、发布节奏 |
| `references/compliance.md` | 脱敏表 14 项、翻墙类零容忍、四类不碰话题 |
| `references/deai.md` | 去 AI 味三件套 |
| `references/self-check.md` | 12 项自查清单 |
| `references/cover-prompt.md` | 封面图提示词模板 |
| `references/wechat-format-and-api.md` | 微信排版与接口踩坑清单 |
| `references/other-platforms.md` | X / HN / Reddit 速查 |

## 配套技能（独立安装）

| 技能 | 作用 |
|---|---|
| `wechat-article` | 写稿核心：爆文结构、写作基因、12 项自查 |
| `wechat-draft-push` | 推草稿箱：Markdown → 微信 HTML → 官方接口 → 回读核对 |
| `wechat-topic-hunter` | 选题对标：免费热榜 + wxrank key 看阅读量、排内容清单 |
| `remote-dispatch` | 远程派活：命令块派给远程机网关跑，收回执 |

## 用法

1. 安装本包与配套的 `wechat-article`。
2. 把 `references/expert-persona.md` 整段粘进 Agent 平台的「创建专家」框。
3. 投喂素材开写。素材三条路：自己的经历和踩过的坑、这个品类的热门文章和行业数据、买过的课程笔记里挑一个知识点展开。**素材是别人的知识，文章是你的观点。**

## 安全须知

- 人设正文的 `::GENE` / `::STATE` 段是**协议语法，不是可执行代码**，Agent 按语义理解即可。
- 配套脚本涉及公众号官方 API，**凭据只走环境变量或用户本机配置文件，不进对话、不入仓**。
- `remote-dispatch` 的 `setup-gateway.sh` 会在**远程机**上执行 `rm -rf` 清理旧的同名 skill 目录 —— 只在你自己控制的远程机上跑。

## 许可与出处

MIT —— 可商用、可修改、可分发。详见 [LICENSE](LICENSE)。

方法论与专家人设来自 iLang Inc. 的公开 skill 包（`ilang.ai`），本仓库做品牌整理与结构化封装。

---

**ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
YouTube `@0XBitFinance` · 博客 `topdigg.com`

品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
