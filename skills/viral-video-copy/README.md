# 一键复制爆款视频（viral-video-copy）

> **AI Skills 创作小店** 出品 · 链接进去，拆钩子、换皮、出新片。

给一条爆款视频链接（可选附你的产品/人物），这个 Skill 把它拆成可复制的公式，
再换上你的主体，产出新脚本、分镜、每镜生成提示词和拍摄清单：

1. **抓取原片**：本地文件或链接，拿不到本体就如实标注有限拆解，不编逐秒细节。
2. **逐镜头拆解**：前 3 秒钩子、结构骨架、停留点、字幕、音效卡点、画面来源。
3. **提炼公式**：钩子填空模板 + 结构秒数占比 + 停留点清单，脱离原片仍成立。
4. **换皮生成**：换主体、换场景、换台词，输出脚本/分镜/提示词/拍摄清单。
5. **可选出片**：Agent 有生成工具时逐镜生成、链式保一致、逐镜质检。
6. **红线检查**：不搬运、不侵权、无功效承诺、AIGC 标注，机械校验不过不交付。

## 快速开始

把下面这句发给你的 Agent（豆包工作、WorkBuddy、Codex、Muse 等均可）：

> 分析并安装 https://github.com/gyc567/great-skill-center/tree/main/skills/viral-video-copy

手动安装：

```bash
cp -r viral-video-copy ~/.agents/skills/
python3 scripts/copycheck.py check-card examples/copy-card.example.md
python3 -m unittest discover -s tests   # 正反例双向验证
```

## 目录

- `SKILL.md` — 主文件（六步流水线、复刻卡五段、避坑、红线）
- `scripts/copycheck.py` — 复刻卡校验器（零依赖 Python 3）：五段齐全 / 钩子 ≤3 秒 / 时长偏差 ≤30% / 三类红线词
- `templates/copy-card.md` — 复刻卡模板
- `examples/` — 填好的复刻卡示例（虚构示意）
- `tests/` — 校验器测试（14 个用例，正例 + 反例双向验证）

## 方法论来源

逐镜头逆向拆解思路参考本仓库 `hyperframes/reverse-any-video`（逐帧逆向还原参考视频）；
爆款文案结构参考本仓库 `anbeime/viral-video-copywriting`。本 Skill 为原创流水线，
未复制上游代码，凭据绝不进入 Skill 与报告。

## 许可

MIT（见 LICENSE）。

---

> **ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
> 邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
> YouTube `@0XBitFinance` · 博客 `topdigg.com`
>
> 品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
