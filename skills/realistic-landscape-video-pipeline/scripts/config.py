#!/usr/bin/env python3
"""唯一事实源 —— 时长、尺寸、阈值都从这里走。

plan.py（生成命令）和 verify_final.py（验收成片）读同一份，
改一处全线跟上，不会出现"命令剪 32 秒、验收却按 30 秒判"的分裂。
"""

# ---- 尺寸 ----
MASTER_SIZE = (1152, 2048)     # 母图
FRAME_SIZE = (720, 1280)       # 首帧 / 成片
ASPECT = "9:16"

# ---- 时长分配（唯一事实源）----
# 5.5 + 5.5 + 5.0 + 5.0 + 5.0 + 6.0 = 32.0
SHOT_DURATIONS = [5.5, 5.5, 5.0, 5.0, 5.0, 6.0]
TOTAL_DURATION = 32.0
FPS = 30

# ---- 剪辑参数 ----
AUDIO_CROSSFADE = 0.6   # 音频 J/L 淡化（秒）
SATURATION = 0.92       # 统一降饱和

# ---- 成片验收阈值 ----
DURATION_TOLERANCE = 0.15   # 秒
LOUDNESS_TARGET = -18.0     # LUFS
LOUDNESS_TOLERANCE = 3.0    # LUFS
TRUE_PEAK_MAX = -2.0        # dBTP

# ---- 提示词必备结构 ----
ANCHOR_PREFIX = "starting exactly from Reference Frame"
PHYSICS_LOCK = "CAMERA & PHYSICS LOCK"
AMBIENT_SOUND = "Pure authentic natural ambient sound only"
BLACKLIST = "No music, no voiceover, no captions, no on-screen text"

DUP_ANCHOR = "Strictly anchored to the reference master image"
DUP_PAIR = "exactly two separate vertical 9:16 frames side by side"
DUP_NOBORDER = "no borders, no gutter"
DUP_STANDALONE = "each half a complete standalone composition"

# 母图必备排除项（去 AI 味）
MASTER_EXCLUDES = [
    "HDR glow", "oversaturated", "cinematic", "CGI", "postcard",
]

# ---- 标准 6 镜骨架 ----
SHOT_SKELETON = [
    ("SHOT 1", "远景定场", "locked-off steady tripod shot"),
    ("SHOT 2", "步行 POV", "handheld smartphone first-person walking POV"),
    ("SHOT 3", "溪流特写", "locked-off close-up shot"),
    ("SHOT 4", "露珠微距", "close-up"),
    ("SHOT 5", "屋檐避雨", "locked-off steady medium shot"),
    ("SHOT 6", "雪峰收尾", "locked-off calm wide establishing shot"),
]


def total_duration():
    return round(sum(SHOT_DURATIONS), 3)


def size_str(size):
    return f"{size[0]}x{size[1]}"
