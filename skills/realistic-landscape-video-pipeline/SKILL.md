---
name: realistic-landscape-video-pipeline
brand: AI Skills 创作小店
description: 竖屏 9:16 雨后治愈风景/白噪音短片生产线 —— 母图定光线 → 3 组双联切 6 首帧 → 6 段 10s 物理+原生声视频 → 32.0s 剪辑出片，全流程带机械校验器（提示词结构 / 时长分配 / 双联切缝 / 成片客观验收）。不生成 BGM、不加旁白、不叠字幕（除指定极简白字），声音只有三层原生环境声。Use when 用户说"做条风景短片""治愈系白噪音视频""雨后山谷""阿尔卑斯/雪乡氛围片""竖屏氛围视频""原生环境声不要音乐"等。Not for 带剧情带货的短剧（那是 ai-short-drama-sales-generator）、无人声口播文案、需要实时特效或动态图形包装的剪辑。
author: ERIC
author_email: gyc567@gmail.com
author_twitter: https://twitter.com/EricBlock2100
author_blog: https://topdigg.com

---

# Realistic Landscape Video Pipeline

雨后山谷，鸟叫，风穿过湿草，屋檐滴水。32 秒，没有一个字。

这条流水线的全部难度不在生成，在**一致性**。六段视频分别生成，如果光位、雾的浓淡、色温各拍各的，剪在一起就是六张不同的风景照在动。解法是把"光线合同"提前锁死在一张母图上，后面所有东西都锚它。

**核心原则：不要让 AI 一次吐出整条视频。** 一次吐 32 秒，你会拿到 32 秒的平庸 —— 每镜都还行，连起来没有空间感。

## 人工关口只有 2 处

| 关口 | 在哪 | 看什么 |
|---|---|---|
| 关口 1 | 母图出图后 | 光线方向、色盘、质感 —— 不合格**重出**，后面全部重来 |
| 关口 2 | 6 张首帧切好后 | 主体有没有被中缝切掉、构图对不对 |

其余全自动。两个关口之外不打断人 —— 但**关口 1 绝对不能跳过**，母图错了，后面 6 段全废。

## 四层结构

```
Step 1  母图 1152×2048          ← 定光线合同          【人工关口 1】
Step 2  3 组双联 → 6 首帧 720×1280  ← 构图               【人工关口 2】
Step 3  6 段 10s 视频 + 原生声   ← 物理与声场
Step 4  32.0s 剪辑 + J/L 淡化     ← 出片 + 客观验收
```

## Rules（红线）

1. 竖屏 9:16；**母图 1152×2048**，首帧与成片 **720×1280**
2. **母图先行**，后面所有图和视频严格锚定母图（同一时刻、天气、光线、色盘、原始手机质感）
3. 双联图必须**无边框、无缝**、左右各一张完整构图
4. **禁止 BGM、人声旁白、字幕**（除指定极简白字）
5. 声音必须**纯原生环境声**（三层结构：底噪 + 环境运动 + 事件声）
6. 成片必须校验：**32.0s / 720×1280 / 音量统一**

## 输入参数

| 参数 | 必填 | 示例 |
|---|---|---|
| `location` | ✅ | Lauterbrunnen, Switzerland / China Snow Town, Heilongjiang |
| `time` | ✅ | 6:48 AM right after a light overnight rain / 16:48 blue-hour twilight |
| `color_palette` | ✅ | 湿绿、板岩灰、深褐老木、冷白晨雾 |
| `imperfections` | ✅ | muddy puddles, uneven fence posts, stray weeds, faint lens haze |
| `shot_skeleton` | ❌ | 6 镜骨架，默认用标准骨架 |

预设见 `references/locations.md`（阿尔卑斯晨雾 / 雪乡 / 蓝调时刻 / 森林溪谷 / 海岸）。

## 执行

### Step 1 · 母图

用 `references/prompts.md` 的母图模板，替换 `{location}` `{time}` `{imperfections}`。

```bash
python3 scripts/lint_prompts.py master --file prompts/00_master.txt
```

校验通过后出图 → **人工关口 1** → 存 `frames/00_master.png`。

### Step 2 · 3 组双联 → 6 首帧

绑定母图，生成 3 组双联图（镜1+2 / 镜3+4 / 镜5+6）。铁律提示词必须原样保留：

> Strictly anchored to the reference master image (same time of day, weather, lighting, color palette, and raw smartphone texture). Generate exactly two separate vertical 9:16 frames side by side, no borders, no gutter, each half a complete standalone composition.

切缝（自动）：

```bash
python3 scripts/seam_cut.py frames/dup_01.png frames/01.png frames/02.png
```

`seam_cut.py` 做三件事：中缝左右各内缩 2–4px → 切开 → 各自裁成严格 720×1280，并**检测中缝是否有边框残留**（有就报警，说明生成时留了边）。

**人工关口 2** → 拼网格人工看主体有没有被切。

### Step 3 · 6 段 10s 视频

每段提示词必须齐四块（`references/prompts.md` 里有完整 6 镜骨架）：

1. 首帧硬锚定 `starting exactly from Reference Frame N`
2. `CAMERA & PHYSICS LOCK` 段
3. 纯原生声场（三层）
4. 黑名单 `No music, no voiceover, no captions, no on-screen text`

```bash
python3 scripts/lint_prompts.py shots --file prompts/shots.txt --expect 6
```

### Step 4 · 32.0s 剪辑

时长分配是唯一事实源：

```bash
python3 scripts/plan.py --out final/ffmpeg.txt
```

生成完整 ffmpeg 命令（5.5+5.5+5.0+5.0+5.0+6.0 = 32.0s，含 eq 降饱和 + 0.6s 音频交叉淡化）。直接粘贴执行。

出片后客观验收：

```bash
python3 scripts/verify_final.py final/output.mp4
```

校验：时长 32.0s±0.15 / 720×1280 / 单视频单音频轨 / 无字幕轨 / 整体响度与峰值。

## 校验器

| 脚本 | 拦什么 |
|---|---|
| `lint_prompts.py` | 母图/视频提示词缺结构块、占位符没替换、漏黑名单句、漏锚定句 |
| `plan.py` | 时长分配不等于 32.0s、ffmpeg 命令生成 |
| `seam_cut.py` | 双联图尺寸不对、中缝有边框残留、切完不是 720×1280 |
| `verify_final.py` | 成片时长/分辨率/音轨/字幕/响度任一不合规 |

`plan.py` 的时长表和 `verify_final.py` 的判定阈值共用 `scripts/config.py`，改一处全线跟上。

测试：`python3 -m unittest discover -s tests` —— 正例 PASS + 改坏的反例 FAIL。

---

**ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
Telegram https://t.me/fatoshi_block · 频道 https://t.me/cryptochanneleric
加密情报群 https://t.me/btcgogopen · YouTube `@0XBitFinance` · 博客 `topdigg.com`

品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
