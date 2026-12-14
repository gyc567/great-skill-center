#!/usr/bin/env python3
"""filmcheck.py — 动漫短视频成片机械校验器。

检查：时长、分辨率、帧率、黑帧、冻结画面、字幕重叠、响度。
纯标准库 + 调用 ffprobe/ffmpeg。逐行输出 PASS/FAIL/WARN，
退出码 0 = 通过（允许 WARN），1 = 有 FAIL。

用法：
    python3 filmcheck.py final.mp4 --subtitles subtitles.srt
    python3 filmcheck.py final.mp4 --duration 65 --tolerance 0.5 --strict
"""

import argparse
import json
import re
import subprocess
import sys

# (status, check_name, detail)
results = []


def report(status, name, detail):
    results.append((status, name, detail))
    print(f"{status:<4}  {name:<8}  {detail}")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(video):
    """用 ffprobe 读时长/分辨率/帧率，失败返回 None。"""
    proc = run([
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,avg_frame_rate,r_frame_rate",
        "-show_entries", "format=duration",
        "-of", "json", video,
    ])
    if proc.returncode != 0:
        return None
    try:
        data = json.loads(proc.stdout)
        stream = data["streams"][0]
        duration = float(data["format"]["duration"])
        fps = parse_rate(stream.get("avg_frame_rate")) or parse_rate(
            stream.get("r_frame_rate"))
        return {
            "duration": duration,
            "width": int(stream["width"]),
            "height": int(stream["height"]),
            "fps": fps,
        }
    except (KeyError, IndexError, ValueError, TypeError):
        return None


def parse_rate(rate):
    if not rate:
        return None
    try:
        num, _, den = rate.partition("/")
        num, den = float(num), float(den or 1)
        return num / den if den else None
    except ValueError:
        return None


def check_basics(info, args):
    target_w, target_h = args.resolution
    d = info["duration"]
    if abs(d - args.duration) <= args.tolerance:
        report("PASS", "时长", f"{d:.3f}s（目标 {args.duration:g}±{args.tolerance:g}s）")
    else:
        report("FAIL", "时长", f"{d:.3f}s（目标 {args.duration:g}±{args.tolerance:g}s）")

    if (info["width"], info["height"]) == (target_w, target_h):
        report("PASS", "分辨率", f"{info['width']}x{info['height']}")
    else:
        report("FAIL", "分辨率",
               f"{info['width']}x{info['height']}（目标 {target_w}x{target_h}）")

    fps = info["fps"]
    if fps is not None and abs(fps - args.fps) <= 0.1:
        report("PASS", "帧率", f"{fps:.3f}fps")
    else:
        shown = f"{fps:.3f}fps" if fps is not None else "未知"
        report("FAIL", "帧率", f"{shown}（目标 {args.fps:g}fps）")


def check_black_and_freeze(video, args):
    """一次解码同时跑 blackdetect + freezedetect，解析 stderr。"""
    vf = (f"blackdetect=d={args.black_min_duration}:pix_th=0.10,"
          f"freezedetect=n=-60dB:d={args.freeze_min_duration}")
    proc = run(["ffmpeg", "-v", "info", "-i", video,
                "-vf", vf, "-an", "-f", "null", "-"])
    stderr = proc.stderr

    blacks = re.findall(
        r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)",
        stderr)
    if blacks:
        segs = "；".join(f"{float(s):.2f}–{float(e):.2f}s" for s, e, _ in blacks)
        report("FAIL", "黑帧", f"{len(blacks)} 段黑画面：{segs}")
    else:
        report("PASS", "黑帧", "无黑画面段")

    freezes = parse_freezes(stderr)
    if freezes:
        segs = "；".join(
            f"{s:.2f}–{e:.2f}s" if e is not None else f"{s:.2f}s 起至结尾"
            for s, e in freezes)
        status = "FAIL" if args.strict else "WARN"
        report(status, "冻结", f"{len(freezes)} 段冻结画面：{segs}"
               + ("" if args.strict else "（静帧推镜段属正常，逐条确认）"))
    else:
        report("PASS", "冻结", "无冻结画面段")


def parse_freezes(stderr):
    """freezedetect 输出 freeze_start / freeze_duration / freeze_end 事件。"""
    freezes = []
    current_start = None
    for kind, value in re.findall(
            r"lavfi\.freezedetect\.freeze_(start|end|duration):\s*([\d.]+)",
            stderr):
        value = float(value)
        if kind == "start":
            current_start = value
        elif kind == "end" and current_start is not None:
            freezes.append((current_start, value))
            current_start = None
    if current_start is not None:
        freezes.append((current_start, None))
    return freezes


def parse_srt(text):
    cues = []
    pattern = re.compile(
        r"(\d+):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*"
        r"(\d+):(\d{2}):(\d{2})[,.](\d{3})")
    for m in pattern.finditer(text):
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append((start, end, ""))
    return cues


def parse_ass(text):
    """ASS Dialogue 行；返回 (start, end, style)，按 style 分组查自重叠，
    双语双 style 同时间轴不算重叠。"""
    cues = []
    for line in text.splitlines():
        if not line.startswith("Dialogue:"):
            continue
        parts = line[len("Dialogue:"):].split(",", 9)
        if len(parts) < 4:
            continue
        start = parse_ass_time(parts[1].strip())
        end = parse_ass_time(parts[2].strip())
        style = parts[3].strip()
        if start is not None and end is not None:
            cues.append((start, end, style))
    return cues


def parse_ass_time(value):
    m = re.fullmatch(r"(\d+):(\d{2}):(\d{2})\.(\d{2})", value)
    if not m:
        return None
    h, mi, s, cs = (int(x) for x in m.groups())
    return h * 3600 + mi * 60 + s + cs / 100


def check_subtitles(path, video_duration=None):
    try:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
    except OSError as e:
        report("FAIL", "字幕", f"无法读取字幕文件：{e}")
        return
    cues = parse_ass(text) if path.lower().endswith((".ass", ".ssa")) \
        else parse_srt(text)
    if not cues:
        report("FAIL", "字幕", "未解析到任何字幕条")
        return

    # 非法时间轴：零长（start == end）或倒挂（end < start）
    invalid = [(s, e) for s, e, _ in cues if e <= s]
    if invalid:
        segs = "；".join(f"{s:.2f}–{e:.2f}s" for s, e in invalid[:5])
        report("FAIL", "字幕", f"{len(invalid)} 条时间轴非法（零长或倒挂）：{segs}")
    else:
        report("PASS", "字幕", f"{len(cues)} 条，时间轴合法")

    # 超出片长：字幕晚于视频结束，永远播不到
    if video_duration:
        beyond = [(s, e) for s, e, _ in cues if s >= video_duration - 0.05]
        if beyond:
            segs = "；".join(f"{s:.2f}–{e:.2f}s" for s, e in beyond[:5])
            report("FAIL", "字幕",
                   f"{len(beyond)} 条超出片长 {video_duration:.2f}s（永不显示）：{segs}")
        else:
            report("PASS", "字幕", f"无字幕超出片长 {video_duration:.2f}s")

    overlaps = []
    by_style = {}
    for start, end, style in cues:
        by_style.setdefault(style, []).append((start, end))
    for style, group in by_style.items():
        group.sort()
        for (ps, pe), (ns, ne) in zip(group, group[1:]):
            if ns < pe - 0.05:
                overlaps.append((ps, pe, ns, ne, style))
    if overlaps:
        segs = "；".join(
            f"{ps:.2f}–{pe:.2f}s 与 {ns:.2f}–{ne:.2f}s"
            + (f"（{style}）" if style else "")
            for ps, pe, ns, ne, style in overlaps[:5])
        report("FAIL", "字幕", f"{len(overlaps)} 处重叠 >0.05s：{segs}")
    else:
        report("PASS", "字幕", f"{len(cues)} 条，无重叠")


def check_loudness(video, args):
    proc = run(["ffmpeg", "-v", "info", "-i", video, "-vn",
                "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r'"input_i"\s*:\s*"(-?[\d.]+|-inf)"', proc.stderr)
    if not m:
        report("WARN", "响度", "无法测量（可能无音轨）")
        return
    if m.group(1) == "-inf":
        report("WARN", "响度", "音轨静音（-inf LUFS）")
        return
    lufs = float(m.group(1))
    if abs(lufs - args.loudness) <= args.loudness_tolerance:
        report("PASS", "响度",
               f"{lufs:.2f} LUFS（目标 {args.loudness:g}±{args.loudness_tolerance:g}）")
    else:
        report("WARN", "响度",
               f"{lufs:.2f} LUFS（目标 {args.loudness:g}±{args.loudness_tolerance:g}）")


def parse_resolution(value):
    m = re.fullmatch(r"(\d+)x(\d+)", value)
    if not m:
        raise argparse.ArgumentTypeError(f"分辨率格式应为 宽x高，如 1080x1920：{value}")
    return int(m.group(1)), int(m.group(2))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="动漫短视频成片机械校验：时长/分辨率/帧率/黑帧/冻结/字幕重叠/响度")
    parser.add_argument("video", help="成片视频文件")
    parser.add_argument("--subtitles", help="字幕文件（.srt 或 .ass），可选")
    parser.add_argument("--duration", type=float, default=65,
                        help="目标时长秒（默认 65）")
    parser.add_argument("--tolerance", type=float, default=0.5,
                        help="时长容差秒（默认 0.5）")
    parser.add_argument("--resolution", type=parse_resolution,
                        default=(1080, 1920), metavar="宽x高",
                        help="目标分辨率（默认 1080x1920）")
    parser.add_argument("--fps", type=float, default=30,
                        help="目标帧率（默认 30）")
    parser.add_argument("--strict", action="store_true",
                        help="冻结画面按 FAIL 处理（默认 WARN）")
    parser.add_argument("--loudness", type=float, default=-15,
                        help="目标响度 LUFS（默认 -15）")
    parser.add_argument("--loudness-tolerance", type=float, default=2,
                        help="响度容差 LU（默认 2，超范围 WARN）")
    parser.add_argument("--black-min-duration", type=float, default=0.1,
                        help="黑画面最短判定秒数（默认 0.1）")
    parser.add_argument("--freeze-min-duration", type=float, default=2.0,
                        help="冻结画面最短判定秒数（默认 2.0）")
    args = parser.parse_args(argv)

    print(f"体检：{args.video}")
    info = probe(args.video)
    if info is None:
        report("FAIL", "探测", "ffprobe 无法读取该文件（不存在或不是视频）")
        return finish()

    check_basics(info, args)
    check_black_and_freeze(args.video, args)
    if args.subtitles:
        check_subtitles(args.subtitles, video_duration=info["duration"])
    check_loudness(args.video, args)
    return finish()


def finish():
    fails = sum(1 for s, _, _ in results if s == "FAIL")
    warns = sum(1 for s, _, _ in results if s == "WARN")
    verdict = "FAIL" if fails else "PASS"
    print(f"结果：{verdict}（{fails} FAIL, {warns} WARN）")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
