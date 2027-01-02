---
name: yt-dlp
display_name: yt-dlp 视频下载器
display_name_en: yt-dlp Video Downloader
description: >-
  基于 yt-dlp 的视频下载技能。支持 YouTube、Bilibili、Twitter/X、TikTok、抖音等 1000+ 站点。
  支持选择画质、格式、字幕、封面、元数据写入。可单文件下载、列表/频道批量、切片下载。
  集成 aria2c 多线程加速、SponsorBlock 广告段剔除、VP9/AV1 转码、缩略图嵌入。
description_zh: >-
  视频下载全能技能：单链接/列表/频道批量、画质格式自选、字幕封面嵌入、SponsorBlock 去广告、
  aria2c 多线程加速、FFmpeg 后处理转码、元数据写入。适配 YouTube/Bilibili/Twitter/TikTok/抖音等主流站点。
description_en: >-
  Universal video downloader skill powered by yt-dlp. Supports 1000+ sites including YouTube, Bilibili, Twitter/X, TikTok, Douyin.
  Features: quality/format selection, subtitle/thumbnail embedding, SponsorBlock ad removal, aria2c multi-thread acceleration,
  FFmpeg post-processing, metadata writing. Works with single URLs, playlists, channels, and live streams.
category: media
version: 2026.12.12
brand: AI Skills 创作小店
price: 0
tags:
  - 视频下载
  - 媒体工具
  - YouTube
  - Bilibili
  - 自动化
specs:
  - SPEC-DEFAULT
author: ERIC
author_email: gyc567@gmail.com
author_twitter: https://twitter.com/EricBlock2100
author_blog: https://topdigg.com
---

# yt-dlp 视频下载器

基于 [yt-dlp](https://github.com/yt-dlp/yt-dlp) 的视频下载技能，封装了常用下载场景的 CLI 与 Python 接口。

## 安装要求

- Python 3.8+
- yt-dlp（已全局安装在 `/Users/jie/.hermes/hermes-agent/venv/bin/yt-dlp`）
- FFmpeg（用于合并音视频、转码、嵌入字幕/缩略图）
- 可选：aria2c（多线程加速）

## 核心功能

| 场景 | 对应脚本/命令 |
|---|---|
| 单视频下载（最佳画质+音频合并） | `scripts/download.py --url <URL> --best` |
| 指定画质/格式下载 | `scripts/download.py --url <URL> -f "bv*[height<=1080]+ba"` |
| 仅下载音频（转 MP3） | `scripts/download.py --url <URL> --audio-only --audio-format mp3` |
| 下载字幕（含自动生成） | `scripts/download.py --url <URL> --write-subs --sub-langs zh,en` |
| 下载封面/缩略图 | `scripts/download.py --url <URL> --write-thumbnail --embed-thumbnail` |
| 批量下载（播放列表/频道） | `scripts/download.py --url <PLAYLIST_URL> --playlist-items 1-10` |
| 直播流录制 | `scripts/download.py --url <LIVE_URL> --live-from-start` |
| SponsorBlock 剔除广告段 | `scripts/download.py --url <URL> --sponsorblock-remove all` |
| 信息提取（不下载） | `scripts/info.py --url <URL> --json` |

## 快速开始

```bash
# 单视频：最佳画质下载到 ~/Downloads/yt-dlp/
python3 ~/.config/alma/skills/yt-dlp/scripts/download.py --url "https://www.youtube.com/watch?v=y1-9yeYLJUo" --best

# 仅音频 MP3
python3 ~/.config/alma/skills/yt-dlp/scripts/download.py --url "https://www.youtube.com/watch?v=y1-9yeYLJUo" --audio-only --audio-format mp3

# 获取视频信息（JSON）
python3 ~/.config/alma/skills/yt-dlp/scripts/info.py --url "https://www.youtube.com/watch?v=y1-9yeYLJUo" --json
```

## Python 接口

```python
from scripts.download import download_video
from scripts.info import extract_info

# 下载
result = download_video(
    url="https://www.youtube.com/watch?v=y1-9yeYLJUo",
    output_dir="~/Downloads/yt-dlp",
    format="bv*[height<=1080]+ba/best",
    write_subs=True,
    sub_langs=["zh", "en"],
    embed_thumbnail=True,
    sponsorblock_remove=["all"]
)

# 仅提取信息
info = extract_info("https://www.youtube.com/watch?v=y1-9yeYLJUo")
print(info["title"], info["duration"], info["formats"])
```

## 输出目录结构

```
~/Downloads/yt-dlp/
├── 视频标题 [video_id].mp4
├── 视频标题 [video_id].zh.vtt
├── 视频标题 [video_id].en.vtt
├── 视频标题 [video_id].jpg (封面)
└── .metadata.json (元数据备查)
```

## 依赖版本

- yt-dlp: 2026.12.12
- FFmpeg: 9.1 (Homebrew)
- Python: 3.11+
- aria2c: 可选（加速下载）

## 常用参数速查

| 参数 | 说明 |
|---|---|
| `-f, --format` | 格式选择器，如 `bv*[height<=720]+ba` |
| `--audio-only` | 仅下载音频 |
| `--audio-format mp3` | 音频转 MP3 |
| `--write-subs` | 写入字幕 |
| `--sub-langs zh,en` | 指定字幕语言 |
| `--write-thumbnail` | 下载缩略图 |
| `--embed-thumbnail` | 嵌入缩略图到视频 |
| `--embed-metadata` | 写入元数据 |
| `--sponsorblock-remove all` | 移除赞助/广告/片头片尾 |
| `--playlist-items 1-5` | 仅下载播放列表第 1-5 项 |
| `--live-from-start` | 直播从头录制 |
| `--concurrent-fragments 4` | 片段并发下载数 |
| `--downloader aria2c` | 使用 aria2c 加速 |

## 许可与出处

MIT License —— 可商用、可修改、可分发。
基于 yt-dlp (https://github.com/yt-dlp/yt-dlp)，遵循其 Unlicense 协议。
本 Skill 由 ERIC 整理封装，归属 **AI Skills 创作小店**。

---

<!-- ERIC-AUTHOR-INFO:START -->
---

## 📬 作者信息

**ERIC** — AI技术专家，专注于人工智能和自动化工具的研究与应用

| 渠道 | 链接 |
|------|------|
| 📧 邮箱 | gyc567@gmail.com |
| 🐦 Twitter | [@EricBlock2100](https://twitter.com/EricBlock2100) |
| 💬 微信 | 360369487 |
| ▶️ YouTube | [@0XBitFinance](https://www.youtube.com/@0XBitFinance) |
| 🌐 个人技术博客 | [topdigg.com](https://topdigg.com) |

> 本 Skill 由 ERIC 免费提供。想深入交流或获取更多同类 Skill，欢迎通过上表任一渠道联系。

<!-- ERIC-AUTHOR-INFO:END -->