#!/usr/bin/env python3
"""剪辑计划 —— 时长分配的唯一事实源，生成可直接粘贴的 ffmpeg 命令。

⚠️ 修正了原帖 ffmpeg 片段的一处真 bug：
    原帖把每段音频裁到和画面一样的时长，再链 5 次 acrossfade=d=0.6。
    acrossfade 每接一处就重叠掉 0.6s —— 5 处 = 3.0s。
    结果：画面 32.0s，**音频只有 29.0s**，结尾整整 3 秒是静音。
    本脚本用 J-cut（音频提前 0.6s 进场）修正：
        a1 = d1，a2..a6 = d_i + 0.6  → 交叉淡化后正好 32.0s，与画面等长。

用法：
    python3 plan.py                      # 打印时长表 + 命令
    python3 plan.py --out final/ffmpeg.txt
    python3 plan.py --clips-dir clips --no-scale
"""

import argparse
import os
import sys

import config


def build_filter(ffmpeg="ffmpeg", clips_dir="clips", scale=True, suffix=""):
    d = config.SHOT_DURATIONS
    n = len(d)
    cf = config.AUDIO_CROSSFADE

    # 视频：逐段裁到目标时长；音频：首段不补，后面每段多留 0.6s 供交叉淡化吃掉
    vparts, aparts = [], []
    for i, dur in enumerate(d, 1):
        pre = ""
        if scale:
            # 源片尺寸/帧率可能不一致，先归一化再 concat，否则滤镜链会报错
            pre = (f"scale={config.FRAME_SIZE[0]}:{config.FRAME_SIZE[1]},"
                   f"fps={config.FPS},setsar=1,format=yuv420p,")
        vparts.append(f"[{i-1}:v]{pre}trim=0:{dur},setpts=PTS-STARTPTS[v{i}]")
        a_len = dur if i == 1 else round(dur + cf, 3)
        aparts.append(f"[{i-1}:a]atrim=0:{a_len},asetpts=PTS-STARTPTS[a{i}]")

    # 音频交叉淡化链（a1 已由 aparts 定义，这里只做淡化与收口）
    chain = []
    labels = ["a1"]
    for i in range(2, n + 1):
        cur = f"a{i-1}{i}" if i > 2 else "a12"
        chain.append(f"[{labels[-1]}][a{i}]acrossfade=d={cf}[{cur}]")
        labels.append(cur)
    audio_out = labels[-1]

    # 收口：交叉淡化算出来正好 32.0s，这里再 atrim 一次做兜底（源片超长时不会拖尾），
    # 然后 loudnorm 把六段素材的响度拉齐 —— 「音量统一」是红线，必须由管线自己保证，
    # 不能指望六段生成素材碰巧一样响。
    chain.append(f"[{audio_out}]atrim=0:{config.TOTAL_DURATION},"
                 f"loudnorm=I={config.LOUDNESS_TARGET}:TP={config.TRUE_PEAK_MAX}:LRA=11,"
                 f"asetpts=PTS-STARTPTS[afinal]")

    vjoin = "".join(f"[v{i}]" for i in range(1, n + 1))
    fc = ";".join(vparts + aparts + chain +
                  [f"{vjoin}concat=n={n}:v=1:a=0[video]"])

    inputs = " ".join(f"-i {os.path.join(clips_dir, f'{i:02d}.mp4')}"
                      for i in range(1, n + 1))
    outdir = os.path.dirname(f"{suffix}final/output.mp4") or "."
    # 输出目录不存在时 ffmpeg 会直接报错 —— 顺手建掉，别让用户踩
    out = (f"mkdir -p {outdir} && {ffmpeg} -y {inputs} "
           f"-filter_complex \"{fc}\" "
           f"-map \"[video]\" -map \"[afinal]\" "
           f"-c:v libx264 -crf 18 -pix_fmt yuv420p -r {config.FPS} "
           f"-c:a aac -b:a 192k {suffix}final/output.mp4")
    return out, fc


def main():
    ap = argparse.ArgumentParser(description="生成 32.0s 剪辑计划与 ffmpeg 命令")
    ap.add_argument("--out", default=None, help="把命令写进文件")
    ap.add_argument("--clips-dir", default="clips")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--no-scale", action="store_true", help="不归一化尺寸/帧率")
    ap.add_argument("--suffix", default="", help="输出路径前缀，默认 final/")
    args = ap.parse_args()

    d = config.SHOT_DURATIONS
    total = config.total_duration()
    if abs(total - config.TOTAL_DURATION) > 1e-6:
        print(f"❌ 时长分配求和 {total} ≠ 目标 {config.TOTAL_DURATION}", file=sys.stderr)
        return 1

    print("剪辑计划")
    print("=" * 68)
    for i, dur in enumerate(d, 1):
        name = config.SHOT_SKELETON[i - 1][1] if i <= len(config.SHOT_SKELETON) else ""
        audio_len = dur if i == 1 else round(dur + config.AUDIO_CROSSFADE, 3)
        note = "（音频不补，段首）" if i == 1 else f"（音频 +{config.AUDIO_CROSSFADE}s 供淡化吃掉）"
        print(f"  镜{i}  {name:<10} 画面 {dur:>4.1f}s   音频源 {audio_len:>4.1f}s  {note}")
    print("-" * 68)
    print(f"  画面合计 {total:.1f}s ｜ 音频源合计 "
          f"{sum([d[0]] + [x + config.AUDIO_CROSSFADE for x in d[1:]]):.1f}s"
          f" ｜ {n_fades()} 次交叉淡化吃掉 {n_fades() * config.AUDIO_CROSSFADE:.1f}s"
          f" → 音频 {total:.1f}s ✓ 与画面等长")

    cmd, fc = build_filter(args.ffmpeg, args.clips_dir, not args.no_scale, args.suffix)
    print()
    print("ffmpeg 命令（直接粘贴执行）")
    print("=" * 68)
    print(cmd)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(cmd + "\n")
        print(f"\n已写入 {args.out}")
    return 0


def n_fades():
    return len(config.SHOT_DURATIONS) - 1


if __name__ == "__main__":
    sys.exit(main())
