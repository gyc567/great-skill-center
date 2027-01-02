#!/usr/bin/env python3
"""yt-dlp 视频信息提取脚本

用法示例：
    python3 info.py --url "https://www.youtube.com/watch?v=y1-9yeYLJUo" --json
    python3 info.py --url "https://www.youtube.com/playlist?list=PLxxx" --flat
"""

import argparse
import json
import subprocess
import sys
from typing import Dict, Any, List


YT_DLP = "/Users/jie/.hermes/hermes-agent/venv/bin/yt-dlp"


def extract_info(
    url: str,
    flat: bool = False,
    json_output: bool = True,
    fields: List[str] = None
) -> Dict[str, Any]:
    """提取视频/播放列表信息

    Args:
        url: 视频/播放列表/频道 URL
        flat: 是否仅提取列表条目（不下载、不解析每个视频详情）
        json_output: 是否返回 JSON
        fields: 仅返回指定字段

    Returns:
        视频/列表信息字典
    """
    cmd = [
        "/Users/jie/.hermes/hermes-agent/venv/bin/yt-dlp",
        "--dump-json",
        "--no-download",
        "--no-warnings",
    ]

    if flat:
        cmd.append("--flat-playlist")

    cmd.append(url)

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            return {"success": False, "error": result.stderr, "returncode": result.returncode}

        if flat:
            # 播放列表：每行一个 JSON
            lines = result.stdout.strip().split('\n')
            entries = []
            for line in lines:
                if line.strip():
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
            data = {"entries": entries}
        else:
            data = json.loads(result.stdout)

        if fields:
            if isinstance(data, list):
                data = [{k: v for k, v in item.items() if k in fields} for item in data]
            elif isinstance(data, dict):
                data = {k: v for k, v in data.items() if k in fields}

        return {"success": True, "data": data}

    except subprocess.TimeoutExpired:
        return {"success": False, "error": "提取超时"}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"JSON 解析失败: {e}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="yt-dlp 视频信息提取")
    parser.add_argument("--url", required=True, help="视频/播放列表/频道 URL")
    parser.add_argument("--flat", action="store_true", help="仅提取列表条目（不解析每个视频）")
    parser.add_argument("--json", action="store_true", help="JSON 输出")
    parser.add_argument("--fields", help="仅返回指定字段，逗号分隔，如 title,duration,formats")
    parser.add_argument("--quiet", "-q", action="store_true", help="静默模式")

    args = parser.parse_args()

    fields = args.fields.split(",") if args.fields else None

    result = extract_info(args.url, flat=args.flat, json_output=args.json, fields=fields)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if result["success"]:
            data = result["data"]
            if isinstance(data, list):
                for item in data:
                    print(f"{item.get('id', '')}  {item.get('title', '')}  {item.get('duration', '')}s")
            else:
                print(f"标题: {data.get('title', '')}")
                print(f"时长: {data.get('duration', '')}秒")
                print(f"上传者: {data.get('uploader', '')}")
                print(f"观看数: {data.get('view_count', '')}")
                print(f"上传日期: {data.get('upload_date', '')}")
                formats = data.get('formats', [])
                if formats:
                    print(f"\n可用画质 ({len(formats)} 种):")
                    for f in formats[:10]:
                        vcodec = f.get('vcodec', 'none')
                        acodec = f.get('acodec', 'none')
                        res = f.get('resolution', 'audio only')
                        ext = f.get('ext', '')
                        print(f"  {f.get('format_id', ''):10}  {res:12}  {vcodec:10}  {acodec:10}  {ext}")
        else:
            print(f"错误: {result.get('error', '未知错误')}")
            sys.exit(1)


if __name__ == "__main__":
    main()