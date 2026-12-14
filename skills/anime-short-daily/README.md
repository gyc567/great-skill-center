# anime-short-daily — 动漫短视频日更流水线

> 每天一条 55–70 秒竖屏动漫对话短视频：配音先行、人物锁定、链式生成、逐段质检。不需要 GPU，普通电脑可跑。

作者：ERIC

## 这是什么

一套把「选题 → 剧本 → 配音 → 分镜 → 生成 → 质检 → 拼片 → 字幕 → 体检 → 封面 → 发布」串成日更节奏的流水线 skill，给 AI Agent 用。它来自真实的日更生产：双人卡通对话、英文配音 + 中英双语大字字幕、65 秒竖屏，每天一集。

核心思想：**先锁声音，再做画面；先锁人物，再生镜头。**

## 安装

把下面这句话复制给你的 Agent（豆包工作 / WorkBuddy / Codex / Muse 等）：

```
分析并安装 https://github.com/gyc567/great-skill-center/tree/main/skills/anime-short-daily
```

## 流水线概览

1. **选题与事实核实** — 一个问题、一个真实数字、一个三幕小故事；数字先查源再写稿
2. **剧本** — 0–3 秒钩子、承诺、故事、机制、payoff、评论引导；65 秒英文约 248 词
3. **配音先行** — 逐句 TTS、语音识别双模型验音、拼时间线，确认配音后才做画面
4. **人物卡锁定** — 脸、发型、服装、配饰、禁止项写死，提示词逐字复用
5. **分镜** — 逐句绑配音时间线；真视频片段花在开场、转场、payoff
6. **链式生成** — 静帧 → 片段 → 数据卡，一段一段生，双参考防换脸
7. **逐段质检** — 每段抽首中尾帧比对，漂移就拒，偏差记秒数
8. **拼片与字幕** — ffmpeg 拼接，大字双语字幕，响度约 -15 LUFS
9. **成片体检** — `scripts/filmcheck.py` 机械校验时长/黑帧/冻结/字幕重叠/响度
10. **封面与发布包** — 按平台分别写文案
11. **发布路由** — 一项目一平台、确认表单核对、发布后核实上线、绝不重复发

三个确认点：剧本 → 配音 → 成片。不自动制作、不自动发布。

## 前置依赖

- ffmpeg / ffprobe
- Python 3.10+（体检脚本纯标准库）
- 任意 TTS + faster-whisper（或同类语音识别）
- 生图 / 生视频模型（任意一家）
- 不需要 GPU

## 文件清单

| 文件 | 说明 |
|---|---|
| `SKILL.md` | 流水线全文：铁律、11 步流程、确认点、发布路由 |
| `templates/character-card.md` | 人物卡模板 |
| `templates/script.md` | 剧本模板（含事实来源区） |
| `templates/storyboard.md` | 分镜表模板（绑配音时间线） |
| `templates/publish-package.md` | 多平台发布包模板 |
| `templates/production-record.md` | 制作记录模板（含偏差表） |
| `scripts/filmcheck.py` | 成片机械校验器 |
| `tests/test_filmcheck.py` | 校验器正反例测试 |
| `examples/episode-record-example.md` | 一集脱敏制作记录样例 |

## 快速验证

```bash
python3 tests/test_filmcheck.py
python3 scripts/filmcheck.py your-final.mp4 --subtitles your-subtitles.srt
```

## 来源与致谢

格式与风格骨架受开源项目 [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts)（MIT）启发；本 skill 为无 GPU 适配蒸馏（静帧推镜 + 真视频片段 + ffmpeg），正文原创，未复制原项目文本。

## License

MIT（见 [LICENSE](LICENSE)）。

---

> **ERIC** · AI技术专家，专注于人工智能与自动化工具的研究与应用
> 邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
> YouTube `@0XBitFinance` · 博客 `topdigg.com`
>
> 品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
