# 提示词模板

四个文件对应四层结构。占位符 `{location}` `{time}` `{imperfections}` 必须在出图前替换完 ——
`lint_prompts.py` 会拦没替换的。

---

## 1. 母图提示词（Step 1）

**输入**：`{location}` `{time}` `{imperfections}`

```
A candid, unedited handheld morning photograph taken on a smartphone camera at {time} in a quiet {location}. The frame opens onto a narrow, damp crushed-gravel walking path curving gently forward from the bottom edge, bordered on the left by a weathered, uneven grey-brown wooden post-and-rail fence streaked with dark rainwater moisture and patches of pale lichen. Tall, slightly unkempt wet alpine grass and scattered tiny white wildflowers lean heavily along both edges of the trail, droplets clinging to the blades. Further down the valley floor, two dark aged timber Swiss chalets with damp slate roofs sit naturally amidst uneven green meadows, with narrow power lines and a small rustic wooden shed visible in the middle distance rather than an idealized postcard village. Rising steeply behind the meadows, sheer dark limestone cliff faces are partially veiled by low, tattered ribbons of cool white morning mist drifting horizontally across the rock, with a thin distant waterfall misting down the cliffside. The sky above is pale, overcast, and slightly overexposed near the upper clouds, casting soft, diffused, cool-toned morning daylight with very low contrast, muted natural greens, wet slate greys, and earthy browns. Camera sits at natural human eye level, vertical handheld framing with slightly imperfect horizon alignment, realistic 26mm smartphone wide-angle depth of field where foreground gravel stones, wet grass tips, and weathered wood grain remain crisp while the distant misty peaks soften naturally through genuine atmospheric haze. Keep natural real-world imperfections: {imperfections}. Exclude HDR glow, oversaturated emerald grass, cinematic teal-and-orange color grading, CGI smoothness, glossy fantasy lighting, dramatic fake sunbeams, or postcard polish. Final image in vertical 9:16 format, 1152x2048.
```

**这段提示词的三个关键句**（改动时要保留）：

| 句 | 作用 |
|---|---|
| `realistic 26mm smartphone wide-angle depth of field` | 手机广角的透视 —— 换成"专业相机"就变味了 |
| `slightly imperfect horizon alignment` | 水平线故意不完美 → 去掉就成了 AI 三脚架照 |
| `rather than an idealized postcard village` | 显式排除"明信片感"，这是去 AI 味最有效的一句 |

---

## 2. 双联图提示词（Step 2）

**铁律提示词，必须原样保留**（加在每个双联请求的开头）：

```
Strictly anchored to the reference master image (same time of day, weather, lighting, color palette, and raw smartphone texture). Generate exactly two separate vertical 9:16 frames side by side, no borders, no gutter, each half a complete standalone composition.
```

执行 3 次，每次出一组（镜 1+2 / 镜 3+4 / 镜 5+6）。**每次都绑定母图** —— 第 2、3 组不绑母图，光线就会漂。

---

## 3. 6 段视频提示词（Step 3）

每段必须齐四块：

1. **首帧硬锚定** `starting exactly from Reference Frame N`
2. **`CAMERA & PHYSICS LOCK`** 段
3. **纯原生声场**（三层）
4. **黑名单** `No music, no voiceover, no captions, no on-screen text`

### SHOT 1 · 远景定场

```
Vertical 9:16 raw candid smartphone video starting exactly from Reference Frame 1, locked-off steady tripod shot of the quiet rain-washed Alpine valley at early morning. CAMERA & PHYSICS LOCK: The camera remains completely still with zero zooming, zero panning, and zero warping of cliffs, fences, or chalets. Only subtle, realistic natural motion occurs: tattered ribbons of cool white morning mist drift very slowly across the sheer dark rock face, the distant thin waterfall shimmers faintly as it descends, and wet roadside grass tips sway gently in a light cool breeze. Natural diffused cool overcast daylight, muted true-to-life greens and wet greys, zero HDR glow. Pure authentic natural ambient sound only: gentle open-air mountain breeze, faint distant waterfall hush, and two distant morning songbirds. No music, no voiceover, no captions, no on-screen text.
```

### SHOT 2 · 步行 POV

```
Vertical 9:16 raw candid handheld smartphone first-person walking POV video starting exactly from Reference Frame 2, moving slowly forward along the damp crushed-gravel mountain path after rain. CAMERA & PHYSICS LOCK: Gentle, realistic human walking cadence with subtle organic handheld breathing sway—never gliding like a drone or gimbal. Rain-soaked gravel stones, shallow muddy puddles, uneven wet wooden fence posts, and damp wildflowers pass naturally along the lower frame edges while the misty Alpine valley and distant timber chalets remain solid and geometrically stable in the distance. Muted cool morning daylight, realistic damp air haze. Pure authentic natural ambient sound only: crisp rhythmic crunching footsteps on wet gravel, occasional soft rustle of damp grass, and cool mountain breeze. No music, no voiceover, no captions, no on-screen text.
```

### SHOT 3 · 溪流特写

```
Vertical 9:16 raw candid smartphone video starting exactly from Reference Frame 3, locked-off close-up shot looking down at a crystal-clear icy Alpine stream flowing naturally over dark wet river pebbles and small mossy rocks. CAMERA & PHYSICS LOCK: Camera stays completely steady with natural smartphone focus and zero warping of rocks or banks. Realistic liquid physics: clear cold water ripples, curls smoothly over submerged stones, forms tiny natural white surface bubbles, and reflects the pale overcast morning sky, while a single damp grass blade on the bank trembles slightly. Natural muted morning light, wet stone texture, zero artificial saturation. Pure authentic natural ambient sound only: crisp close-mic babbling stream water rushing softly over smooth pebbles, faint cold air moving through the valley, and a distant bird call beyond the trees. No music, no voiceover, no captions, no on-screen text.
```

### SHOT 4 · 露珠微距

```
Vertical 9:16 raw candid smartphone close-up video starting exactly from Reference Frame 4, very subtle handheld micro-sway focusing closely on rain-soaked tall alpine grass and small white wildflowers glistening with heavy morning dew droplets in the foreground, with the misty valley meadow and dark timber chalets softly out of focus behind them. CAMERA & PHYSICS LOCK: Natural shallow optical depth of field, focus remains locked on the foreground dew-covered blossoms with zero focus hunting or morphing. A gentle cool morning breeze makes the wet grass stems and tiny blossoms sway softly and naturally, causing one heavy water droplet to tremble on a grass tip. Soft diffused cool overcast light, realistic damp morning air. Pure authentic natural ambient sound only: soft rustling breeze through damp grass and a very faint, distant metallic Alpine cowbell echoing softly across the valley. No music, no voiceover, no captions, no on-screen text.
```

### SHOT 5 · 屋檐避雨

```
Vertical 9:16 raw candid smartphone video starting exactly from Reference Frame 5, locked-off steady medium shot framed from beneath the dark weathered timber eaves of an old mountain chalet looking out into the cool misty Alpine valley. CAMERA & PHYSICS LOCK: The aged wooden roof beam and gutter edge in the upper foreground stay completely solid and unmoving. Realistic gravity physics: every one to two seconds, a single heavy leftover rainwater droplet detaches naturally from the wet dark wooden eave and falls cleanly straight downward out of frame against the soft misty meadow backdrop, while thin morning mist drifts slowly across the distant cliffs. Low-contrast diffused morning daylight, muted earthy wood tones and cool greys. Pure authentic natural ambient sound only: clear, peaceful individual water droplets plinking slowly onto stone below, quiet valley air, and faint distant birds. No music, no voiceover, no captions, no on-screen text.
```

### SHOT 6 · 雪峰收尾

```
Vertical 9:16 raw candid smartphone video starting exactly from Reference Frame 6, locked-off calm wide establishing shot looking across the expansive quiet Alpine valley just as pale soft morning sunlight gently breaks through the overcast clouds to touch only the highest snow-dusted mountain peak in the distance, while the lower meadows, wet path, and dark timber chalets remain in cool peaceful shade. CAMERA & PHYSICS LOCK: Camera is completely stationary with zero zoom and zero artificial timelapsing. Only slow, serene natural movement: thin ribbons of white valley mist drift softly past the cliff face, clouds shift almost imperceptibly overhead, and distant meadow grass stirs lightly in the breeze. Natural subtle light transition, authentic smartphone dynamic range, zero HDR oversaturation. Pure authentic natural ambient sound only: gentle open-air valley breeze, distant quiet birdsong, and peaceful early-morning stillness. No music, no voiceover, no captions, no on-screen text.
```

---

## 4. 剪辑（Step 4）

**时长分配**（唯一事实源在 `scripts/config.py`）：

```
5.5 + 5.5 + 5.0 + 5.0 + 5.0 + 6.0 = 32.0s
```

命令由 `python3 scripts/plan.py` 生成，别手抄。

### ⚠️ 原帖 ffmpeg 片段的一处真 bug

原帖把每段**音频**也裁到和画面一样的时长，再链 5 次 `acrossfade=d=0.6`。
`acrossfade` 每接一处就重叠吃掉 0.6s，5 处 = **3.0s**。

```
画面 5.5+5.5+5.0+5.0+5.0+6.0 = 32.0s
音频 32.0 - 5×0.6              = 29.0s   ← 结尾白掉 3 秒
```

而且每次淡化会让后面的音画关系逐段偏移 0.6s，到最后一段已经差 3 秒。

**修法（J-cut：音频提前 0.6s 进场）**：

```
a1 = d1
a2..a6 = d_i + 0.6
总源长 35.0s - 5×0.6 = 32.0s  ✓ 与画面等长
```

`plan.py` 已经这么生成，不用手改。

### 极简白字（可选，仅 0.5–3.0s）

```
ALPS · 06:48 AM
```

用 ffmpeg `drawtext` 叠加，**不要**让模型把字画进画面（扩散模型渲染文字必出乱码）。

### 输出三个版本

| 版本 | 做法 |
|---|---|
| 纯白噪音沉浸版（默认） | 原生环境声直接用 |
| 中文旅游博主版 | 环境声压低 12dB + 旁白轨 |
| 英文出海版 | 换英文字幕 + 英文旁白 |

---

## 5. 常见故障

| 现象 | 根因 | 解法 |
|---|---|---|
| 六段拼起来光位跳 | 有一组双联没绑母图 | 每组都绑，别省 |
| 首帧里有一条竖线跟着镜头走 | 双联中间留了白缝没切掉 | `seam_cut.py` 会探测并内缩 |
| 音频比画面短一截 | acrossfade 吃掉了总时长 | 用 `plan.py` 生成的命令 |
| 成片看着像 CG | 提示词里"大片感"类形容词太多 | 换成物理描述：湿度、光比、材质 |
| 镜头像滑轨 | 用了 gimbal/steadicam 类词 | 改 `handheld breathing sway` / `locked-off` |
