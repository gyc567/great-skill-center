# yt-dlp 视频下载器

> 基于 [yt-dlp](https://github.com/yt-dlp/yt-dlp) 的视频下载技能，支持 YouTube、Bilibili、Twitter/X、TikTok、抖音等 1000+ 站点。

## 功能特性

- ✅ 单视频/播放列表/频道/直播流下载
- ✅ 画质/格式自选（支持 VP9/AV1/H.265）
- ✅ 音视频自动合并、仅音频转 MP3
- ✅ 字幕下载与嵌入（多语言、自动生成字幕）
- ✅ 缩略图/封面下载与嵌入
- ✅ 元数据写入（标题、描述、标签、上传日期等）
- ✅ SponsorBlock 广告段/片头片尾自动剔除
- ✅ aria2c 多线程加速下载
- ✅ FFmpeg 后处理（转码、嵌入字幕/缩略图/元数据）
- ✅ Cookies 认证（浏览器导出/文件）
- ✅ 代理支持（HTTP/SOCKS5）

## 安装要求

- Python 3.8+
- yt-dlp ≥ 2026.12.12（已全局安装）
- FFmpeg ≥ 9.1（用于合并、转码、嵌入）
- 可选：aria2c（多线程加速）、deno/node（YouTube PO Token 解密）

## 快速开始

```bash
# 单视频最佳画质下载
python3 scripts/download.py --url "https://www.youtube.com/watch?v=VIDEO_ID" --best

# 仅音频 MP3
python3 scripts/download.py --url "https://www.youtube.com/watch?v=VIDEO_ID" --audio-only --audio-format mp3

# 获取视频信息（JSON）
python3 scripts/info.py --url "https://www.youtube.com/watch?v=VIDEO_ID" --json
```

## 常用参数

| 参数 | 说明 |
|---|---|
| `--best` | 最佳画质（自动合并音视频） |
| `-f, --format` | 格式选择器，如 `bv*[height<=1080]+ba` |
| `--audio-only / -x` | 仅下载音频 |
| `--audio-format mp3` | 音频转 MP3 |
| `--write-subs` | 写入字幕 |
| `--sub-langs zh,en` | 指定字幕语言 |
| `--write-thumbnail` | 下载缩略图 |
| `--embed-thumbnail` | 嵌入缩略图到视频 |
| `--embed-metadata` | 写入元数据 |
| `--sponsorblock-remove all` | 移除赞助/广告/片头片尾 |
| `--cookies-from-browser chrome` | 从 Chrome 导入 cookies |
| `--proxy http://127.0.0.1:7897` | 设置代理 |

## Python 接口

```python
from scripts.download import download_video
from scripts.info import extract_info

# 下载视频
result = download_video(
    url="https://www.youtube.com/watch?v=VIDEO_ID",
    output_dir="~/Downloads/yt-dlp",
    format="bv*+ba/best",
    write_subs=True,
    sub_langs=["zh", "en"],
    embed_thumbnail=True,
    sponsorblock_remove=["all"]
)

# 仅提取信息
info = extract_info("https://www.youtube.com/watch?v=VIDEO_ID")
print(info["title"], info["duration"])
```

## 输出目录

```
~/Downloads/yt-dlp/
├── 视频标题 [video_id].webm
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
- deno: 可选（YouTube PO Token 解密）

## 测试验证

已验证下载 YouTube 视频 `https://www.youtube.com/watch?v=y1-9yeYLJUo`：
- 格式：WebM
- 时长：3605.76 秒（≈ 1 小时）
- 大小：1.8 GB
- 码率：4.2 Mbps
- 包含中英文字幕、缩略图、元数据

## 许可与出处

MIT License —— 可商用、可修改、可分发。
基于 yt-dlp (https://github.com/yt-dlp/yt-dlp)，遵循其 Unlicense 协议。
本 Skill 由 ERIC 整理封装，归属 **AI Skills 创作小店**。

---

**ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
YouTube `@0XBitFinance` · 博客 `topdigg.com`

品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。