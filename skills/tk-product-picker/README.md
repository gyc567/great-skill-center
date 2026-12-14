# TK 跨境选品雷达（tk-product-picker）

> 每天用 0 元数据源自动交一份能投的爆款清单。只认增速不认总量，三道准入闸门，附机械校验器。

## 这是什么

一套把「扫榜 → 算增速 → 过闸门 → 出清单」串成日更节奏的选品流水线 skill，给 AI Agent 用。

核心思想：**只认增速不认总量，三道闸门拦住不能投的。**

## 安装

把下面这句话复制给你的 Agent（豆包工作 / WorkBuddy / Codex / Muse 等）：

```
分析并安装 https://github.com/gyc567/great-skill-center/tree/main/skills/tk-product-picker
```

手动安装：

```bash
cp -r tk-product-picker ~/.agents/skills/
python3 tests/test_picker.py                                        # 正反例双向验证
python3 scripts/picker.py check-list examples/daily-list.example.md
```

## 流水线概览

1. **T0 扫描** — 每个品类扫 0 元源（Creative Center / TikTok Shop 榜单 / Google Trends / 标签页 / Reddit / 电商榜单），存基线快照
2. **T1 复扫** — 隔 1–2 小时再拉一次，算 Δviews/h，增速榜 vs 总量榜
3. **毛利闸门** — （售价 ×（1−平台费率）− 采购 − 物流）÷ 售价，低于 35% 不投
4. **需求真实性** — 同款 ≥2 个独立带货账号，单账号喊爆不算品类
5. **合规双闸门** — 受限品类无资质硬拦；标题带品牌词硬拦
6. **饱和预警** — 竞争视频数 ÷ 出爆款账号数 > 30 判红海，要换角度
7. **出清单** — 五段式：今日爆款清单 / 利润测算 / 合规结论 / 今天别做 / 数据缺口

## 0 元数据源

| 源 | 拿什么 |
|---|---|
| TikTok Creative Center | 热视频、热门商品、爆款标签 |
| TikTok Shop 前台榜单 | 在售销量、客单价 |
| Google Trends | 搜索量与搜索增速 |
| 平台标签页 | 同款视频数（竞争视频数） |
| Reddit | 真实痛点、差评 |
| 亚马逊 / Walmart 榜单 | 类目大盘、价格带 |

选品验证的钱应该花在样品和物流上，不是花在数据订阅上。

## 文件清单

| 文件 | 说明 |
|---|---|
| `SKILL.md` | 流水线全文：核心思想、0 元源、每日流程、闸门、避坑、边界 |
| `scripts/picker.py` | 机械校验器（`rank` / `check-product` / `check-list`，零依赖） |
| `templates/pick-rules.md` | 选品 6 条规则 + 阈值表 |
| `templates/niches.md` | 盯哪些品类、市场、源、禁区 |
| `templates/daily-list.md` | 每日清单模板（五段） |
| `examples/snapshot.example.json` | 快照格式示例 |
| `examples/daily-list.example.md` | 填好的日报示例 |
| `tests/test_picker.py` | 校验器测试（23 个正反例） |

## 快速验证

```bash
python3 tests/test_picker.py
python3 scripts/picker.py rank T0.json T1.json
python3 scripts/picker.py check-product product.json
python3 scripts/picker.py check-list reports/2026-01-01.md
```

## 边界

只做选品调研与推荐，不自动上架、不自动下单、不买付费工具。
不抓取需要绕过登录/付费墙的内容。凭据只放本地安全存储。
毛利测算基于用户填的价格与成本，不构成采购或投资建议。

## License

MIT（见 [LICENSE](LICENSE)）。

---

> **ERIC** · AI技术专家，专注于人工智能与自动化工具的研究与应用
> 邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
> YouTube `@0XBitFinance` · 博客 `topdigg.com`
>
> 品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
