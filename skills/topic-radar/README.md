# 爆款选题雷达（topic-radar）

> **AI Skills 创作小店** 出品 · 每天用“增速而不是总量”筛出真正起势的选题。

总量第一的常常是已经涨不动的官号通告，增速第一的才是正在起势的
具体卖点。这个 Skill 把选题做成一条可复现的流水线：

1. **T0 基线**：早上按 `topics.md` 扫 X / YouTube / TikTok / Reddit，
   只取 48 小时内内容，存快照。
2. **T1 复扫**：隔 1–2 小时对原名单再拉一次，
   `scripts/radar.py` 算每小时新增播放/点赞，输出增速榜 vs 总量榜。
3. **三道拦截**：超 48 小时、收藏率 <0.2% 的水帖、推广词，
   机械判定，不靠人眼。
4. **拆钩子 + 扒痛点**：0–15 秒字幕开头原文 + Reddit 高赞痛点原话。
5. **交 3 个选题**：每个附增速/总量排名、开头、痛点；
   最推荐的 1 个配 3 版 50 字内开头 + 3 分钟口播大纲。
6. **自净化**：每天复盘昨日预测命中率，雷达越跑越准。

## 快速开始

```bash
cp -r topic-radar ~/.agents/skills/
# 改 templates/topics.md 为你未来两周真要拍的 3–5 个方向
python3 scripts/radar.py rank snapshots/2026-01-01-T0.json snapshots/2026-01-01-T1.json
python3 scripts/radar.py check-report reports/2026-01-01.md
python3 -m unittest discover -s tests   # 正反例双向验证
```

## 目录

- `SKILL.md` — 主文件（方法论、每日流程、避坑、边界）
- `scripts/radar.py` — 增速计算 + 拦截 + 报告校验（零依赖，Python 3）
- `templates/` — `topics.md`、`radar-rules.md` 模板
- `examples/` — 快照格式示例
- `tests/` — 校验器测试（正例 + 反例）

## 方法论来源

servasyy_ai《0 元爆款选题雷达》https://x.com/servasyy_ai/status/2131223946481762569
本 Skill 为蒸馏与工程化版本，数据源不绑定任何一家，
凭据绝不进入 Skill 与报告。

## 许可

MIT（见 LICENSE）。方法论来源已在上文标注。

---

> **ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
> 邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
> YouTube `@0XBitFinance` · 博客 `topdigg.com`
>
> 品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
