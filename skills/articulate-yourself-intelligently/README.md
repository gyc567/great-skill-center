# Articulate Yourself Intelligently

> 先攒观点库，再练表达 —— 8~10 条核心观点（内心金曲专辑）+ 三个表达框架 + 8 块乐高积木，附观点库与成稿两套机械校验器。

好观点不是现场憋出来的，是提前养出来的。

这套流程提炼自 DAN KOE 的 X 长文 [How to articulate yourself intelligently](https://x.com/thedankoe/status/2011827303962329458)（2026-01-15）。原文一句话说穿了病根：**你脑子里没有自己的"金曲专辑"，所以每次开口都想现场创作一首新歌。**

## 它解决什么

| 常见毛病 | 这个 Skill |
|---|---|
| 一开口就想现场憋个新观点 | 先建 8~10 条反复打磨的核心观点库 |
| 把答案留到最后一段才揭晓 | 金字塔原理：结论先行 → 3~5 论点 → 证据 |
| 跨域类比只扔个"熵"的名词 | 校验器强制检查**有没有建立映射** |
| 解法全是"多读书/坚持/相信自己" | 独特解法必须是 ≥3 步可执行动作 |
| 全篇一种句式，干巴巴 | 8 块乐高积木：痛点/例子/经历/数据/比喻/引语/重构/设问 |

## 快速开始

```bash
# 1. 校验观点库（8~10 条，每条四要素，拦截换汤不换药）
python3 scripts/lint_album.py inner-album.json

# 2. 按场景写成稿（二级标题标结构块），然后校验
python3 scripts/lint_draft.py draft.md --framework micro      # 短帖/口播：问题→代价→解法
python3 scripts/lint_draft.py draft.md --framework pyramid    # 汇报/问答：结论→3~5论点→证据
python3 scripts/lint_draft.py draft.md --framework synthesis  # 长文：问题→跨域映射→独特解法
```

## 三层结构

| 层 | 内容 | 参考文档 |
|---|---|---|
| 观点库 | 8~10 条核心观点，含推理、证据、可连接领域 | `references/inner-album.md` |
| 框架 | Micro Story / Pyramid / Synthesis | `references/frameworks.md` |
| 扩展 | 8 块乐高积木 + 跨域映射公式 | `references/legos.md` |

## 校验器

| 脚本 | 拦什么 |
|---|---|
| `lint_album.py` | 条数不足 8 或超 10、主张超 40 字、推理不足 30 字、证据是占位符、可连接领域不足 2 个、观点重复（2-gram Jaccard ≥45%） |
| `lint_draft.py` | 结构块缺失、结论后置、论点不足 3 个、跨域只扔名词没建立映射、解法步骤不足、全篇只有一种表达素材、AI 味套话、未替换占位符 |

测试：`python3 -m unittest discover -s tests` —— **26 个用例**，正例 PASS + 改坏的反例 FAIL。

## 目录

```
articulate-yourself-intelligently/
├── SKILL.md
├── references/
│   ├── inner-album.md           观点库怎么建、怎么挑、发言时怎么用
│   ├── frameworks.md            三个框架详解 + 模板 + 跨域映射公式
│   └── legos.md                 8 块乐高积木 + 串接示例
├── scripts/
│   ├── lint_album.py            观点库校验
│   └── lint_draft.py            成稿结构校验
└── tests/
    ├── test_lints.py            26 个用例
    └── fixtures/                正例（观点库 + 三框架成稿）
```

## 许可与出处

MIT —— 可商用、可修改、可分发。详见 [LICENSE](LICENSE)。

方法论灵感来源：[DAN KOE · How to articulate yourself intelligently](https://x.com/thedankoe/status/2011827303962329458)（2026-01-15）。本文为方法论提炼与工程化封装，未整篇转载原文。

---

**ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
Telegram https://t.me/fatoshi_block · 频道 https://t.me/cryptochanneleric
加密情报群 https://t.me/btcgogopen · YouTube `@0XBitFinance` · 博客 `topdigg.com`

品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
