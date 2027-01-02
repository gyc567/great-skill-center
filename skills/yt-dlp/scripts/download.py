#!/usr/bin/env python3
"""yt-dlp 视频下载脚本

用法示例：
    python3 download.py --url "https://www.youtube.com/watch?v=y1-9yeYLJUo" --best
    python3 download.py --url "https://www.youtube.com/watch?v=y1-9yeYLJUo" --audio-only --audio-format mp3
    python3 download.py --url "https://www.youtube.com/playlist?list=PLxxx" --playlist-items 1-5
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any


YT_DLP = "/Users/jie/.hermes/hermes-agent/venv/bin/yt-dlp"
DEFAULT_OUT = Path.home() / "Downloads" / "yt-dlp"


def build_cmd(args: argparse.Namespace) -> List[str]:
    cmd = [YT_DLP]

    # 输出目录
    out_dir = Path(args.output).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd += ["-P", str(out_dir)]

    # 输出文件名模板
    if args.filename:
        cmd += ["-o", args.filename]
    else:
        cmd += ["-o", "%(title)s [%(id)s].%(ext)s"]

    # 格式选择
    if args.best:
        cmd += ["-f", "bv*+ba/best"]
    elif args.format:
        cmd += ["-f", args.format]

    # 仅音频
    if args.audio_only:
        cmd += ["-x"]
        if args.audio_format:
            cmd += ["--audio-format", args.audio_format]
        if args.audio_quality:
            cmd += ["--audio-quality", args.audio_format]

    # 字幕
    if args.write_subs:
        cmd += ["--write-subs"]
        if args.sub_langs:
            cmd += ["--sub-langs", args.sub_langs]
        if args.sub_format:
            cmd += ["--sub-format", args.sub_format]
        if args.embed_subs:
            cmd += ["--embed-subs"]

    # 缩略图
    if args.write_thumbnail:
        cmd += ["--write-thumbnail"]
    if args.embed_thumbnail:
        cmd += ["--embed-thumbnail"]

    # 元数据
    if args.embed_metadata:
        cmd += ["--embed-metadata"]

    # SponsorBlock
    if args.sponsorblock_remove:
        cmd += ["--sponsorblock-remove", args.sponsorblock_remove]

    # 播放列表
    if args.playlist_items:
        cmd += ["--playlist-items", args.playlist_items]
    if args.playlist_start:
        cmd += ["--playlist-start", str(args.playlist_start)]
    if args.playlist_end:
        cmd += ["--playlist-end", str(args.playlist_end)]

    # 直播
    if args.live_from_start:
        cmd += ["--live-from-start"]
    if args.wait_for_video:
        cmd += ["--wait-for-video", str(args.wait_for_video)]

    # 下载器
    if args.downloader:
        cmd += ["--downloader", args.downloader]
    if args.concurrent_fragments:
        cmd += ["--concurrent-fragments", str(args.concurrent_fragments)]

    # 速率限制
    if args.rate_limit:
        cmd += ["--limit-rate", args.rate_limit]

    # 代理
    if args.proxy:
        cmd += ["--proxy", args.proxy]

    # Cookies
    if args.cookies:
        cmd += ["--cookies", args.cookies]
    if args.cookies_from_browser:
        cmd += ["--cookies-from-browser", args.cookies_from_browser]

    # 其他
    if args.no_check_certificate:
        cmd += ["--no-check-certificate"]
    if args.ignore_errors:
        cmd += ["--ignore-errors"]
    if args.no_overwrites:
        cmd += ["--no-overwrites"]
    if args.continue_dl:
        cmd += ["--continue"]
    if args.quiet:
        cmd += ["-q"]
    if args.verbose:
        cmd += ["-v"]

    # URL（最后加）
    cmd.append(args.url)

    return cmd


def download_video(
    url: str,
    output_dir: str = "~/Downloads/yt-dlp",
    format: str = "bv*+ba/best",
    audio_only: bool = False,
    audio_format: str = "mp3",
    write_subs: bool = False,
    sub_langs: List[str] = None,
    embed_thumbnail: bool = False,
    sponsorblock_remove: List[str] = None,
    **kwargs
) -> Dict[str, Any]:
    """Python 接口：下载视频"""
    args_list = [
        YT_DLP,
        "-P", os.path.expanduser(output_dir),
        "-f", format,
    ]

    if audio_only:
        args_list += ["-x", "--audio-format", audio_format]

    if write_subs:
        args_list += ["--write-subs"]
        if sub_langs:
            args_list += ["--sub-langs", ",".join(sub_langs)]
        args_list += ["--embed-subs"]

    if embed_thumbnail:
        args_list += ["--write-thumbnail", "--embed-thumbnail"]

    if sponsorblock_remove:
        args_list += ["--sponsorblock-remove", ",".join(sponsorblock_remove)]

    args_list.append(url)

    try:
        result = subprocess.run(args_list, capture_output=True, text=True, timeout=3600)
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "下载超时"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="yt-dlp 视频下载器")
    parser.add_argument("--url", required=True, help="视频/播放列表/频道 URL")
    parser.add_argument("--output", "-o", default=str(DEFAULT_OUT), help="输出目录")
    parser.add_argument("--filename", help="输出文件名模板")
    parser.add_argument("--best", action="store_true", help="最佳画质（自动合并音视频）")
    parser.add_argument("--format", "-f", help="格式选择器，如 'bv*[height<=1080]+ba'")
    parser.add_argument("--audio-only", "-x", action="store_true", help="仅下载音频")
    parser.add_argument("--audio-format", default="mp3", help="音频格式")
    parser.add_argument("--audio-quality", default="0", help="音频质量")
    parser.add_argument("--write-subs", action="store_true", help="写入字幕")
    parser.add_argument("--sub-langs", help="字幕语言，逗号分隔，如 zh,en")
    parser.add_argument("--sub-format", help="字幕格式")
    parser.add_argument("--embed-subs", action="store_true", help="嵌入字幕到视频")
    parser.add_argument("--write-thumbnail", action="store_true", help="下载缩略图")
    parser.add_argument("--embed-thumbnail", action="store_true", help="嵌入缩略图到视频")
    parser.add_argument("--embed-metadata", action="store_true", help="嵌入元数据")
    parser.add_argument("--sponsorblock-remove", help="SponsorBlock 移除类型，逗号分隔")
    parser.add_argument("--playlist-items", help="播放列表项目范围，如 1-5")
    parser.add_argument("--playlist-start", type=int, help="播放列表起始项")
    parser.add_argument("--playlist-end", type=int, help="播放列表结束项")
    parser.add_argument("--live-from-start", action="store_true", help="直播从头录制")
    parser.add_argument("--wait-for-video", type=int, help="等待直播开始的秒数")
    parser.add_argument("--downloader", help="外部下载器，如 aria2c")
    parser.add_argument("--concurrent-fragments", type=int, default=4, help="片段并发数")
    parser.add_argument("--rate-limit", help="限速，如 1M")
    parser.add_argument("--proxy", help="代理 URL")
    parser.add_argument("--cookies", help="Cookies 文件")
    parser.add_argument("--cookies-from-browser", help="从浏览器获取 cookies")
    parser.add_argument("--no-check-certificate", action="store_true", help="不验证 SSL 证书")
    parser.add_argument("--ignore-errors", action="store_true", help="忽略错误继续")
    parser.add_argument("--no-overwrites", action="store_true", help="不覆盖已存在文件")
    parser.add_argument("--continue", "-c", dest="continue_dl", action="store_true", help="续传")
    parser.add_argument("--quiet", "-q", action="store_true", help="静默模式")
    parser.add_argument("--verbose", "-v", action="store_true", help="详细输出")
    parser.add_argument("--json", action="store_true", help="JSON 输出结果")

    args = parser.parse_args()

    cmd = build_cmd(args)

    if args.json:
        # JSON 模式：捕获输出
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=7200)
            output = {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
            print(json.dumps(output, ensure_ascii=False))
        except subprocess.TimeoutExpired:
            print(json.dumps({"success": False, "error": "下载超时"}, ensure_ascii=False))
        except Exception as e:
            print(json.dumps({"success": False, "error": str(e)}, ensure_ascii=False))
    else:
        # 直接执行，输出到终端
        try:
            subprocess.run(cmd, timeout=7200)
        except subprocess.TimeoutExpired:
            print("下载超时", file=sys.stderr)
            sys.exit(1)
        except KeyboardInterrupt:
            print("\n已取消", file=sys.stderr)
            sys.exit(130)


if __name__ == "__main__":
    main()