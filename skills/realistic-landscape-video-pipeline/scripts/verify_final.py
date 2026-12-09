#!/usr/bin/env python3
"""成片客观验收 —— 全靠 ffprobe/ffmpeg 量，不靠肉眼。

校验项：
    F01 恰好 1 条视频流 + 1 条音频流
    F02 分辨率 720×1280
    F03 帧率 30
    F04 时长 32.0s ±0.15
    F05 无字幕流（禁字幕是红线）
    F06 整体响度 I 在 -18±3 LUFS
    F07 真峰值 ≤ -2.0 dBTP（留余量，防 AAC 编码抬峰削波）
    F08 音频非静音（LUFS 不是 -inf）

用法：
    python3 verify_final.py final/output.mp4
"""

import argparse
import json
import re
import subprocess
import sys

import config


class Result:
    def __init__(self):
        self.rows = []
        self.failed = 0

    def check(self, code, name, ok, detail=""):
        self.rows.append((code, name, ok, "" if ok else detail))
        if not ok:
            self.failed += 1

    def render(self, title):
        print(f"{title}")
        print("=" * 68)
        for code, name, ok, detail in self.rows:
            mark = "✅" if ok else "❌"
            line = f"  {mark} {code} {name}"
            if detail:
                line += f" — {detail}"
            print(line)
        print("-" * 68)
        print("❌ %d 条未通过" % self.failed if self.failed else "✅ 全部通过")
        return 1 if self.failed else 0


def probe(path):
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-show_format",
           "-print_format", "json", path]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or "ffprobe 失败")
    return json.loads(out.stdout)


def loudness(path):
    """用 ebur128 滤镜量整体响度与真峰值。

    ⚠️ ebur128 会先打印一串**逐帧运行值**（开头几帧 I 还是 -70，因为还没积分够），
    最后才是 "Summary:" 块里的最终值。只取第一行匹配会读到运行值 ——
    那是零报错的静默错误，必须只解析 Summary 段。
    """
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path,
           "-af", "ebur128=peak=true", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True)
    txt = out.stderr
    tail = txt.split("Summary:")[-1] if "Summary:" in txt else txt
    i = re.search(r"I:\s*(-?[\d.]+|[-+]?inf)\s*LUFS", tail)
    p = re.search(r"Peak:\s*(-?[\d.]+|[-+]?inf)\s*dBFS", tail)
    def num(v):
        if v is None:
            return None
        if "inf" in v:
            return float("-inf") if v.startswith("-") else float("inf")
        return float(v)
    return num(i.group(1)) if i else None, num(p.group(1)) if p else None


def fps_of(stream):
    raw = stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "0/1"
    try:
        n, d = raw.split("/")
        return float(n) / float(d) if float(d) else 0.0
    except (ValueError, ZeroDivisionError):
        return 0.0


def _float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def verify(path, res=None):
    res = res or Result()
    try:
        info = probe(path)
    except RuntimeError as e:
        res.check("F00", "ffprobe 可读", False, str(e))
        return res

    streams = info.get("streams", [])
    vids = [s for s in streams if s.get("codec_type") == "video"]
    auds = [s for s in streams if s.get("codec_type") == "audio"]
    subs = [s for s in streams if s.get("codec_type") == "subtitle"]

    res.check("F01", f"恰好 1 视频流 + 1 音频流（实际 {len(vids)}/{len(auds)}）",
              len(vids) == 1 and len(auds) == 1,
              "多轨或缺轨 —— 多余的轨会被播放器随机选中")

    if vids:
        v = vids[0]
        w, h = v.get("width", 0), v.get("height", 0)
        res.check("F02", f"分辨率 {config.size_str(config.FRAME_SIZE)}（实际 {w}x{h}）",
                  (w, h) == config.FRAME_SIZE)
        f = fps_of(v)
        res.check("F03", f"帧率 {config.FPS}（实际 {f:.3f}）",
                  abs(f - config.FPS) < 0.01)
    else:
        res.check("F02", "存在视频流", False)
        res.check("F03", "存在视频流", False)

    dur = float(info.get("format", {}).get("duration", 0) or 0)
    lo, hi = config.TOTAL_DURATION - config.DURATION_TOLERANCE, \
        config.TOTAL_DURATION + config.DURATION_TOLERANCE
    res.check("F04", f"时长 {config.TOTAL_DURATION}s ±{config.DURATION_TOLERANCE}"
                     f"（实际 {dur:.2f}s）", lo <= dur <= hi,
              "音频比画面短就是 acrossfade 吃掉了几秒")

    res.check("F05", f"无字幕流（实际 {len(subs)} 条）", not subs,
              "本片只允许极简白字，且是烧进画面的，不是独立字幕轨")

    # F09：文件总时长会被视频流撑住，看不出"音频提前结束" —— 必须比流级时长。
    # 这是原帖 acrossfade 片段那个 bug 的唯一检出点：
    # 画面 32.0s / 音频 29.0s，文件仍是 32.0s，但结尾 3 秒是静音。
    if vids and auds:
        v_dur = _float(vids[0].get("duration"))
        a_dur = _float(auds[0].get("duration"))
        if v_dur and a_dur:
            diff = abs(v_dur - a_dur)
            res.check("F09", f"音频流时长 = 视频流时长（差 {diff:.2f}s）", diff <= 0.25,
                      "音频比画面短 → acrossfade 吃掉了总时长，结尾会静音")
        else:
            res.check("F09", "取到流级时长", False, "ffprobe 没给流 duration")



    if auds:
        i_lufs, peak = loudness(path)
        if i_lufs is None:
            res.check("F06", "量到整体响度", False, "ebur128 没输出")
            res.check("F07", "量到真峰值", False)
            res.check("F08", "音频非静音", False)
        else:
            t = config.LOUDNESS_TARGET
            tol = config.LOUDNESS_TOLERANCE
            res.check("F06", f"整体响度 {t}±{tol} LUFS（实际 {i_lufs:.1f}）",
                      abs(i_lufs - t) <= tol)
            if peak is not None:
                res.check("F07", f"真峰值 ≤{config.TRUE_PEAK_MAX} dBTP（实际 {peak:.1f}）",
                          peak <= config.TRUE_PEAK_MAX,
                          "AAC 编码会抬峰，留 2dB 余量")
            else:
                res.check("F07", "量到真峰值", False)
            res.check("F08", "音频非静音", i_lufs > -60, f"响度 {i_lufs}")
    else:
        res.check("F06", "存在音频流", False)
        res.check("F07", "存在音频流", False)
        res.check("F08", "存在音频流", False)

    return res


def main():
    ap = argparse.ArgumentParser(description="成片客观验收")
    ap.add_argument("path")
    args = ap.parse_args()
    try:
        res = verify(args.path)
    except FileNotFoundError:
        print(f"❌ 文件不存在：{args.path}", file=sys.stderr)
        return 2
    return res.render(f"成片验收 · {args.path}")


if __name__ == "__main__":
    sys.exit(main())
