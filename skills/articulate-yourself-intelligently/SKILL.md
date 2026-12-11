---
name: articulate-yourself-intelligently
brand: AI Skills 创作小店
description: 把"有思想"变成"说得清"的表达训练与成稿生产线 —— 先建 8~10 条反复打磨的核心观点库（内心金曲专辑），再按场景选微型故事 / 金字塔原理 / 跨域综合三个框架成稿，卡壳时用 8 块乐高积木扩展；配观点库与成稿两套机械校验器，拦截空话、跨域名词堆砌、结论后置、编造数据。Use when 用户说"帮我想清楚这个观点""写得有深度一点""帮我准备播客/演讲/发言""用金字塔原理写""写 newsletter/长文提纲""把这几条零散想法串成一篇""训练表达能力"等。Not for 无观点的资料汇编、纯营销标题党、需要事实核查的硬新闻通稿。
author: ERIC
author_email: gyc567@gmail.com
author_twitter: https://twitter.com/EricBlock2100
author_blog: https://topdigg.com

---

# Articulate Yourself Intelligently

好观点不是现场憋出来的，是提前养出来的。

这套流程脱胎于 DAN KOE 的 X 长文 [How to articulate yourself intelligently](https://x.com/thedankoe/status/2011827303962329458)（2026-01-15）。原文一句话说穿了病根：**你脑子里没有自己的"金曲专辑"，所以每次开口都想现场创作一首新歌。**

## Outcome Contract

- **Outcome**：一份 8~10 条的核心观点库 `inner-album.json` + 按选定框架成稿的文章/发言稿 + 两份校验报告。
- **Done when**：观点库过 `lint_album.py`；成稿过对应框架的 `lint_draft.py`（micro / pyramid / synthesis）。
- **Evidence**：成稿里的跨域概念有明确映射、数据与引语有来源、独特解法不是"多读书多练习"式空话。

## 铁律

1. **先攒观点，再练表达。** 没有观点库的"练习"只是在练把空话讲顺。
2. **重复不丢人。** 最重要的观点值得反复讲 —— 打磨十遍的同一个观点，胜过十个没打磨过的观点。
3. **结论先行。** 别把答案留到最后一段才揭晓。
4. **跨域不是掉书袋。** 引入别的学科概念，必须讲清楚它和你要说的事**怎么对应**。
5. **只写你认同的，不编造。** 数据要真、引语要有出处；没有就写亲身经历或具体例子。

## 四步流程

### Step 1 · 建/补「内心金曲专辑」

先挑你反复写过、说过、被数据或私信验证过的主题，每个主题下留 1~2 条最能打的观点，凑够 **8~10 条**。

```json
{
  "owner": "your-name",
  "ideas": [
    {
      "id": "I01",
      "claim": "一句话主张（不超过 40 字，能直接念出来）",
      "why": "为什么成立（2-4 句推理，不是感觉）",
      "proof": "已验证证据或亲身经历（数据要真）",
      "connects_to": ["领域A", "领域B"]
    }
  ]
}
```

校验：

```bash
python3 scripts/lint_album.py inner-album.json
```

检查条数 8~10、每条四要素齐全、`connects_to` ≥2 个领域、观点之间关键词不撞车。

### Step 2 · 按场景选框架

| 框架 | 适用 | 结构 |
|---|---|---|
| **Micro Story**（初级） | 短帖、短视频口播、一句话说清 | Problem → Amplify → Solution |
| **Pyramid**（中级） | 汇报、邮件、播客问答、长文中的某节 | 结论 → 3~5 个论点 → 证据 |
| **Synthesis**（高级） | Newsletter、长文、长视频/播客提纲 | 问题放大 → 跨域概念 → 独特解法 |

拿不准就按字数选：≤300 字用 micro，300~1200 字用 pyramid，>1200 字用 synthesis。

### Step 3 · 填内容（卡壳就用 8 块积木）

卡在某个小节写不下去，不要盯着空白页 —— 从下表抽一块填进去：

1. **Pain point** 痛点：他具体在烦什么？
2. **Example** 例子：一个具体的场景或数字。
3. **Personal story** 个人经历：哪一年、你在哪、发生了什么。
4. **Statistic** 真实数据：有来源才写。
5. **Metaphor** 比喻：讲给一个 12 岁小孩听。
6. **Quote** 引语：谁说过一句能撑住你这句话的话？
7. **Reframe** 重构：换个角度看，问题其实是另一个问题。
8. **What / How / Why**：对着刚写的那句问一句"是什么 / 怎么做 / 为什么"。

跨域类比怎么搭见 `references/legos.md`。

### Step 4 · 机械校验

成稿按框架写二级标题（`## Problem` / `## Amplify` / `## Solution` 等，见 `references/frameworks.md`），然后：

```bash
python3 scripts/lint_draft.py draft.md --framework micro
python3 scripts/lint_draft.py draft.md --framework pyramid
python3 scripts/lint_draft.py draft.md --framework synthesis
```

## 校验器

| 脚本 | 拦什么 |
|---|---|
| `lint_album.py` | 观点不足 8 条或超 10 条、缺推理/证据/可连接领域、观点之间换汤不换药 |
| `lint_draft.py` | 结构块缺失、结论后置、论点不足 3 个、跨域只扔名词没建立映射、解法全是空话、AI 味套话、未替换占位符 |

测试：`python3 -m unittest discover -s tests` —— 正例 PASS + 改坏的反例 FAIL。

## 反模式

| 别做 | 为什么 |
|---|---|
| 现场硬憋一个"新观点" | 没打磨过的观点一戳就破，回去用专辑里的 |
| 背金句但不解释为什么 | 听众记住一句话，忘了一个你 |
| 跨域段只写"就像热力学里的熵" | 名词堆砌，没建立映射 = 掉书袋 |
| 把答案藏到最后一段 | 短视频和汇报里，前三秒/前三行没给结论人就走了 |
| 编一个"研究表明" | 被查一次，账号信用清零 |

---

**ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
Telegram https://t.me/fatoshi_block · 频道 https://t.me/cryptochanneleric
加密情报群 https://t.me/btcgogopen · YouTube `@0XBitFinance` · 博客 `topdigg.com`

品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
