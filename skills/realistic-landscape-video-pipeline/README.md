# Realistic Landscape Video Pipeline

> 竖屏 9:16 雨后治愈风景/白噪音短片 —— 母图定光线 → 3 组双联切 6 首帧 → 6 段 10s 物理+原生声 → 32.0s 剪辑出片。

雨后山谷，鸟叫，风穿过湿草，屋檐滴水。32 秒，一个字都没有。

这条流水线的难点不是生成，是**一致性**。六段视频分别生成，光位、雾的浓淡、色温一旦各拍各的，剪在一起就是六张不同的风景照在动。解法：把「光线合同」提前锁在一张母图上，后面全部锚它。

## 它解决什么

| 常见做法 | 这个 Skill |
|---|---|
| 一次让 AI 吐整条 32 秒 | 拆成 4 层：母图 → 双联首帧 → 分段视频 → 剪辑 |
| 母图随手出，不检查 | 母图是**人工关口 1**，不合格后面全废 |
| 双联图直接从中缝切 | `seam_cut.py` 先探测白缝/黑边再切，尺寸严格 720×1280 |
| 六段素材响度对不齐 | 管线末端 `loudnorm` 统一，验收器量 LUFS 和真峰值 |
| 成片靠肉眼看 | `verify_final.py` 量时长/分辨率/流级时长/响度/峰值/字幕轨 |

## ⚠️ 顺手修掉了原帖 ffmpeg 片段的一个真 bug

原帖把每段**音频**也裁到和画面一样的时长，再链 5 次 `acrossfade=d=0.6`。
`acrossfade` 每接一处就重叠吃掉 0.6s，5 处 = **3.0s**：

```
画面 5.5+5.5+5.0+5.0+5.0+6.0 = 32.0s
音频 32.0 - 5×0.6              = 29.0s   ← 结尾白掉 3 秒
```

而且每次淡化后音画关系逐段偏移 0.6s，到最后一段已经差 3 秒。
**更阴的是**：文件总时长仍被视频撑到 32.0s，看不出来。

本 Skill 用 J-cut（音频提前 0.6s 进场）修正，`plan.py` 直接生成正确命令。
验收器新增 `F09`（音视频**流级**时长对齐）专门抓这个 —— 测试里有一版"原帖 bug 命令"的对照用例，实测能抓住。

## 快速开始

```bash
# 1. 母图提示词校验（会检查占位符有没有替换、参数有没有真的写进去）
python3 scripts/lint_prompts.py master --file prompts/00_master.txt \
  --location "Lauterbrunnen, Switzerland" \
  --time "6:48 AM right after a light overnight rain" \
  --palette "湿绿,板岩灰,深褐老木,冷白晨雾" \
  --imperfections "muddy puddles,uneven fence posts,stray weeds,faint lens haze"

# 2. 双联提示词校验（3 组）
python3 scripts/lint_prompts.py dup --file prompts/dup.txt --expect 3

# 3. 双联图切缝（自动探测中缝白边）
python3 scripts/seam_cut.py frames/dup_01.png frames/01.png frames/02.png

# 4. 6 段视频提示词校验（每段必须齐四块结构）
python3 scripts/lint_prompts.py shots --file prompts/shots.txt --expect 6

# 5. 生成剪辑命令（时长分配的唯一事实源）
python3 scripts/plan.py --out final/ffmpeg.txt

# 6. 出片后客观验收
python3 scripts/verify_final.py final/output.mp4
```

## 四层结构

```
Step 1  母图 1152×2048              ← 定光线合同          【人工关口 1】
Step 2  3 组双联 → 6 首帧 720×1280   ← 构图               【人工关口 2】
Step 3  6 段 10s 视频 + 原生声        ← 物理与声场
Step 4  32.0s 剪辑 + 客观验收
```

## 校验器

| 脚本 | 拦什么 |
|---|---|
| `lint_prompts.py` | 母图/双联/视频提示词缺结构块、占位符没替换、输入参数没落地、少一层原生声、黑名单句缺失 |
| `plan.py` | 时长分配 ≠ 32.0s；生成正确 ffmpeg 命令（含 loudnorm 与 J-cut 修正） |
| `seam_cut.py` | 双联中缝有边框残留、切完不是 720×1280 |
| `verify_final.py` | 成片时长/分辨率/帧率/音轨数/字幕轨/响度/真峰值/**流级时长对齐** |

测试：`python3 -m unittest discover -s tests` —— **28 个用例**，含真跑 ffmpeg 的端到端验证。

## 目录

```
realistic-landscape-video-pipeline/
├── SKILL.md
├── references/
│   ├── prompts.md               母图模板 + 双联铁律句 + 6 镜完整提示词
│   └── locations.md             5 套地点预设 + 声音层替换表
├── scripts/
│   ├── config.py                唯一事实源（时长/尺寸/阈值）
│   ├── lint_prompts.py          三模式提示词校验
│   ├── plan.py                  剪辑计划 + ffmpeg 命令生成
│   ├── seam_cut.py              双联切缝
│   └── verify_final.py          成片客观验收
└── tests/
    ├── test_pipeline.py         28 个用例（正例 + 反例 + ffmpeg 端到端）
    └── fixtures/                正例提示词（母图/双联/6 镜）
```

## 许可

MIT —— 可商用、可修改、可分发。详见 [LICENSE](LICENSE)。

---

**ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
Telegram https://t.me/fatoshi_block · 频道 https://t.me/cryptochanneleric
加密情报群 https://t.me/btcgogopen · YouTube `@0XBitFinance` · 博客 `topdigg.com`

品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
