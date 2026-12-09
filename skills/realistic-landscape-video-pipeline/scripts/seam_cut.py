#!/usr/bin/env python3
"""双联图切缝 —— 一张双联图切成两张严格 720×1280 首帧。

为什么要专门写这个：
    模型生成"左右并排两张"时，经常在中间留一条 2~8px 的白缝或黑边。
    直接从正中一刀切下去，两张首帧都会带着半条边框，后面视频模型会把这条边
    当成画面内容画出来（一条竖直亮线/暗线跟着镜头走）。
    所以：先探测中缝两侧有没有边框，有就切掉，再各自 cover-crop 成 720×1280。

用法：
    python3 seam_cut.py frames/dup_01.png frames/01.png frames/02.png
"""

import argparse
import os
import sys

import numpy as np
from PIL import Image

import config

BORDER_STD_MAX = 12.0      # 边框列的像素标准差上限（越低越像"一条线"）
BORDER_DELTA_MIN = 10.0    # 边框列与正常内容的平均亮度差下限


def column_profile(arr):
    """返回每列的 (均值, 标准差)。"""
    gray = arr[:, :, :3].mean(axis=2)
    return gray.mean(axis=0), gray.std(axis=0)


def looks_like_border(mean, std, ref_mean):
    return std < BORDER_STD_MAX and abs(mean - ref_mean) > BORDER_DELTA_MIN


def find_seam(arr, max_probe=12):
    """返回 (切左边界, 切右边界, 描述)。"""
    h, w = arr.shape[:2]
    mid = w // 2
    means, stds = column_profile(arr)

    # 参考亮度：取左右两半中央区域的平均（避开边界）
    left_ref = float(np.median(means[max(0, mid - 60):mid - 4])) if mid > 64 else float(np.median(means[:mid]))
    right_ref = float(np.median(means[mid + 4:min(w, mid + 60)])) if w - mid > 64 else float(np.median(means[mid:]))

    left = mid
    while left > mid - max_probe and looks_like_border(means[left - 1], stds[left - 1], left_ref):
        left -= 1

    right = mid
    while right < min(w, mid + max_probe) and looks_like_border(means[right], stds[right], right_ref):
        right += 1

    desc = []
    if mid - left:
        desc.append(f"左半侧有 {mid - left}px 边框")
    if right - mid:
        desc.append(f"右半侧有 {right - mid}px 边框")
    return left, right, ("、".join(desc) if desc else "中缝干净，无边框")


def cover_resize(img, target):
    """等比缩放铺满目标后中心裁切，保证严格等于 target。"""
    tw, th = target
    sw, sh = img.size
    scale = max(tw / sw, th / sh)
    nw, nh = max(tw, int(round(sw * scale))), max(th, int(round(sh * scale)))
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return img.crop((left, top, left + tw, top + th))


def cut(dup_path, out_left, out_right, seam_min=2, seam_max=4):
    img = Image.open(dup_path).convert("RGB")
    arr = np.asarray(img)
    h, w = arr.shape[:2]

    report = []
    report.append(f"输入 {os.path.basename(dup_path)}：{w}x{h}")

    if w < config.FRAME_SIZE[0] * 2:
        report.append(f"❌ 宽度 {w} 不足以容纳两张 {config.FRAME_SIZE[0]} 宽首帧")
        return 1, report

    left, right, desc = find_seam(arr)
    report.append(f"中缝探测（中心 x={w // 2}）：{desc}")

    # 中缝本身没被判定为边框时，按固定 2~4px 内缩兜底（去掉 1px 缝隙）
    if left == w // 2 and right == w // 2:
        left = max(0, w // 2 - seam_min)
        right = min(w, w // 2 + seam_max)
        report.append(f"按默认内缩 {seam_min}~{seam_max}px 切分")

    half_l = img.crop((0, 0, left, h))
    half_r = img.crop((right, 0, w, h))
    report.append(f"切出左半 {half_l.size[0]}x{half_l.size[1]} ｜ "
                  f"右半 {half_r.size[0]}x{half_r.size[1]}")

    for half, out in ((half_l, out_left), (half_r, out_right)):
        src_ar = half.size[0] / half.size[1]
        tgt_ar = config.FRAME_SIZE[0] / config.FRAME_SIZE[1]
        crop_pct = abs(1 - (src_ar / tgt_ar)) * 100
        out_img = cover_resize(half, config.FRAME_SIZE)
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        out_img.save(out)
        note = "" if crop_pct < 12 else f" ⚠️ 与 9:16 差 {crop_pct:.0f}%，裁切偏多"
        report.append(f"→ {out}  {config.size_str(config.FRAME_SIZE)}{note}")

    return 0, report


def main():
    ap = argparse.ArgumentParser(description="双联图切缝")
    ap.add_argument("dup", help="双联图路径")
    ap.add_argument("left", help="左半输出")
    ap.add_argument("right", help="右半输出")
    args = ap.parse_args()

    try:
        code, report = cut(args.dup, args.left, args.right)
    except FileNotFoundError:
        print(f"❌ 文件不存在：{args.dup}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"❌ 读不了图：{e}", file=sys.stderr)
        return 2

    print("双联切缝")
    print("=" * 68)
    for line in report:
        print(f"  {line}")
    print("-" * 68)
    print("✅ 切分完成" if code == 0 else "❌ 切分失败")
    return code


if __name__ == "__main__":
    sys.exit(main())
