#!/usr/bin/env python3
"""filmcheck.py 正反例测试。无第三方依赖：python3 tests/test_filmcheck.py

用 ffmpeg lavfi 合成素材：
- 正常视频（动态画面）应 PASS
- 纯黑视频应 FAIL（黑帧）
- 静态冻结视频应 WARN（--strict 下 FAIL）
- 重叠字幕应 FAIL，正常字幕应 PASS
- ASS 双语双 style 同时间轴不应误报重叠
"""

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILMCHECK = ROOT / "scripts" / "filmcheck.py"
DURATION = 5  # 合成素材时长（秒）


def make_video(path, source):
    """source 为 lavfi 视频源；统一配 1kHz 正弦音轨（-12dB）。"""
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "lavfi", "-i", source,
        "-f", "lavfi", "-i", "sine=frequency=1000:sample_rate=48000",
        "-t", str(DURATION),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-af", "volume=-12dB", "-ac", "2", "-c:a", "aac",
        str(path),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def run_filmcheck(video, *extra):
    proc = subprocess.run(
        [sys.executable, str(FILMCHECK), str(video),
         "--duration", str(DURATION), *extra],
        capture_output=True, text=True)
    return proc.returncode, proc.stdout


def test_normal_video_passes(tmp):
    video = tmp / "normal.mp4"
    make_video(video, f"testsrc2=size=1080x1920:rate=30:duration={DURATION}")
    code, out = run_filmcheck(video)
    print(out)
    assert code == 0, "正常视频应退出码 0"
    assert not any(line.startswith("FAIL") for line in out.splitlines()), "正常视频不应有 FAIL"


def test_black_video_fails(tmp):
    video = tmp / "black.mp4"
    make_video(video, f"color=black:size=1080x1920:rate=30:duration={DURATION}")
    code, out = run_filmcheck(video)
    print(out)
    assert code == 1, "纯黑视频应退出码 1"
    assert "FAIL" in out and "黑帧" in out, "纯黑视频应报黑帧 FAIL"


def test_frozen_video_warns_and_strict_fails(tmp):
    video = tmp / "frozen.mp4"
    make_video(video, f"color=red:size=1080x1920:rate=30:duration={DURATION}")
    code, out = run_filmcheck(video)
    print(out)
    assert code == 0, "冻结视频默认只 WARN，退出码应为 0"
    assert "WARN" in out and "冻结" in out, "冻结视频应报冻结 WARN"

    code, out = run_filmcheck(video, "--strict")
    print(out)
    assert code == 1, "冻结视频 --strict 应退出码 1"
    assert "FAIL" in out and "冻结" in out, "冻结视频 --strict 应报冻结 FAIL"


def test_overlapping_subtitles_fail(tmp):
    video = tmp / "normal.mp4"
    if not video.exists():
        make_video(video, f"testsrc2=size=1080x1920:rate=30:duration={DURATION}")
    srt = tmp / "overlap.srt"
    srt.write_text(
        "1\n00:00:00,000 --> 00:00:02,000\n第一句\n\n"
        "2\n00:00:01,000 --> 00:00:03,000\n与上一句重叠 1 秒\n",
        encoding="utf-8")
    code, out = run_filmcheck(video, "--subtitles", str(srt))
    print(out)
    assert code == 1, "重叠字幕应退出码 1"
    assert "FAIL" in out and "字幕" in out, "重叠字幕应报字幕 FAIL"


def test_normal_subtitles_pass(tmp):
    video = tmp / "normal.mp4"
    if not video.exists():
        make_video(video, f"testsrc2=size=1080x1920:rate=30:duration={DURATION}")
    srt = tmp / "normal.srt"
    srt.write_text(
        "1\n00:00:00,000 --> 00:00:02,000\n第一句\n\n"
        "2\n00:00:02,100 --> 00:00:04,000\n第二句\n",
        encoding="utf-8")
    code, out = run_filmcheck(video, "--subtitles", str(srt))
    print(out)
    assert code == 0, "正常字幕应退出码 0"
    assert not any(line.startswith("FAIL") for line in out.splitlines()), "正常字幕不应有 FAIL"


def test_ass_bilingual_same_timing_passes(tmp):
    video = tmp / "normal.mp4"
    if not video.exists():
        make_video(video, f"testsrc2=size=1080x1920:rate=30:duration={DURATION}")
    ass = tmp / "bilingual.ass"
    ass.write_text(
        "[Script Info]\nTitle: test\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize\n"
        "Style: EN,Arial,54\n"
        "Style: CN,Arial,44\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
        "Dialogue: 0,0:00:00.00,0:00:02.00,EN,,0,0,0,,Hello, world\n"
        "Dialogue: 0,0:00:00.00,0:00:02.00,CN,,0,0,0,,你好，世界\n"
        "Dialogue: 0,0:00:02.10,0:00:04.00,EN,,0,0,0,,Second line\n"
        "Dialogue: 0,0:00:02.10,0:00:04.00,CN,,0,0,0,,第二句\n",
        encoding="utf-8")
    code, out = run_filmcheck(video, "--subtitles", str(ass))
    print(out)
    assert code == 0, "ASS 双语同时间轴不应误报，退出码应为 0"
    assert not any(line.startswith("FAIL") for line in out.splitlines()), "ASS 双语同时间轴不应有 FAIL"


def test_zero_length_subtitle_fails(tmp):
    """零长字幕（start == end）不显示任何东西，属非法时间轴。"""
    video = tmp / "normal.mp4"
    if not video.exists():
        make_video(video, f"testsrc2=size=1080x1920:rate=30:duration={DURATION}")
    srt = tmp / "zero.srt"
    srt.write_text(
        "1\n00:00:00,000 --> 00:00:00,000\n零长字幕\n\n"
        "2\n00:00:01,000 --> 00:00:03,000\n正常字幕\n",
        encoding="utf-8")
    code, out = run_filmcheck(video, "--subtitles", str(srt))
    print(out)
    assert code == 1, "零长字幕应退出码 1"
    assert "FAIL" in out and "时间轴非法" in out, "零长字幕应报时间轴非法 FAIL"


def test_reversed_subtitle_fails(tmp):
    """倒挂字幕（结束早于开始）属非法时间轴。"""
    video = tmp / "normal.mp4"
    if not video.exists():
        make_video(video, f"testsrc2=size=1080x1920:rate=30:duration={DURATION}")
    srt = tmp / "reversed.srt"
    srt.write_text(
        "1\n00:00:03,000 --> 00:00:01,000\n倒挂字幕\n",
        encoding="utf-8")
    code, out = run_filmcheck(video, "--subtitles", str(srt))
    print(out)
    assert code == 1, "倒挂字幕应退出码 1"
    assert "FAIL" in out and "时间轴非法" in out, "倒挂字幕应报时间轴非法 FAIL"


def test_subtitle_beyond_video_length_fails(tmp):
    """字幕晚于片长，永远播不到，必须拦。"""
    video = tmp / "normal.mp4"
    if not video.exists():
        make_video(video, f"testsrc2=size=1080x1920:rate=30:duration={DURATION}")
    srt = tmp / "beyond.srt"
    srt.write_text(
        f"1\n00:00:00,000 --> 00:00:02,000\n正常字幕\n\n"
        f"2\n00:00:30,000 --> 00:00:40,000\n超出片长的字幕\n",
        encoding="utf-8")
    code, out = run_filmcheck(video, "--subtitles", str(srt))
    print(out)
    assert code == 1, "字幕超出片长应退出码 1"
    assert "FAIL" in out and "超出片长" in out, "字幕超出片长应报 FAIL"


TESTS = [
    test_normal_video_passes,
    test_black_video_fails,
    test_frozen_video_warns_and_strict_fails,
    test_overlapping_subtitles_fail,
    test_normal_subtitles_pass,
    test_ass_bilingual_same_timing_passes,
    test_zero_length_subtitle_fails,
    test_reversed_subtitle_fails,
    test_subtitle_beyond_video_length_fails,
]


def main():
    passed, failed = 0, []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for test in TESTS:
            print(f"=== {test.__name__} ===")
            try:
                test(tmp)
                passed += 1
                print(f"--- {test.__name__}: PASS ---\n")
            except AssertionError as e:
                failed.append(test.__name__)
                print(f"--- {test.__name__}: FAIL ({e}) ---\n")
    print(f"测试结果：{passed}/{len(TESTS)} 通过")
    if failed:
        print("失败：" + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
