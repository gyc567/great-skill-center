---
name: x-video-downloader
description: Download public X/Twitter post videos, GIFs, photos and MP3 audio by tweet URL or ID — no API key, no login, no ads. Use when the user pastes an x.com/twitter.com status link and wants the video file saved, batch-downloads several tweet videos, asks for the direct MP4 URL, or mentions ssstwitter/twmate-style downloading. Public posts only; never bypass private/protected accounts.
---

# X / Twitter 视频下载（x-video-downloader）

SSSTwitter 这类网页下载站**没有公开 API**（只有网页表单、广告和强制等待），
不适合自动化。本 skill 用 FxTwitter 公开 JSON 直取 `video.twimg.com` 的
MP4 variant——无广告、无等待、可批量、可选清晰度，yt-dlp 作兜底通道。

## 安装

把本目录放进你的 Agent skills 目录即可。脚本零依赖（Python 3.9+ 标准库）。
可选兜底：`pip install yt-dlp`（直播回放/HLS/超长视频时用），
或用环境变量 `YTDLP_BIN` 指定 yt-dlp 路径。MP3 提取需要 ffmpeg。

## 用法

```bash
S=scripts/x_download.py
python3 $S https://x.com/user/status/1234567890   # 最高码率 MP4
python3 $S -q 720 <url>                            # 短边≤720 的最高码率
python3 $S --info <url>                            # 只看元数据+全部 variant
python3 $S --url-only <url>                        # 只给直链
python3 $S --batch urls.txt -o downloads/x         # 批量，一行一链接
python3 $S --images --mp3 <url>                    # 附带原图 + MP3
python3 $S --engine ytdlp <url>                    # 强制走 yt-dlp
```

- 默认 `--engine auto`：FxTwitter 优先，失败自动降级 yt-dlp（重试 30 次抗掐断）。
- 输出命名 `x_<author>_<tweet_id>.mp4`，同目录写 `manifest.jsonl`
  （来源 URL/作者/文件/sha256/下载时间），拆解复刻时留出处账。
- 已存在默认跳过，`--force` 覆盖。批量默认间隔 1 秒（`--sleep` 可调）。
- 下载用 128KiB Range 分片 + 断点续传 + 总长校验。**坑（2027-01-02 实测）**：
  `video.twimg.com` 会提前掐断长连接，一次性 `read()` 拿到的是截断文件
  （30 秒 640×360 只下到 160,000 字节，ffprobe 报 partial file）；
  必须分片 Range 并核对 Content-Range 总长，下完用 ffprobe/ffmpeg 解码验。
- 验收（2027-01-02）：NASA 公开帖 2102748685792596449，`--info` 列出
  480×270/640×360/1280×720/1920×1080 四档 variant；实下并全片解码 OK；
  yt-dlp 2026.12.12 兜底通道同样实测真下成功。

## 路线阶梯（失败时按序降级）

1. **FxTwitter** `api.fxtwitter.com/i/status/<id>`（默认）→
   `tweet.media.videos[].formats[]` 取最高 bitrate MP4。免费无 key，
   约 1000 req/min/IP。只公开帖。
2. **vxTwitter** `api.vxtwitter.com/Twitter/status/<id>`（自动兜底），
   结构 `media_extended[]`。
3. **yt-dlp**：HLS 直播回放、超长视频、多媒体帖、镜像全挂时用。
   需 cookie 的内容只用本人授权的登录态，不借他人账号。
4. **gallery-dl**：整账号 media 时间线/收藏批量归档，通常要 cookie。
5. **Cobalt 自托管 API**：`POST / {url, videoQuality}`；官方
   `api.cobalt.tools` 不给其他项目用，要用就自托管（imputnet/cobalt）。
6. **SSSTwitter / TWMate 等网页站**：仅人工最后兜底，浏览器手动粘贴。
   不要自动化抓它们的表单：无公开 API、广告+强制等待、稳定性不可控。
   任何站要 X 账号密码都立刻停——正规下载站不需要。

## 红线

- 只下公开帖；私密/受保护/已删/年龄限制下不了就如实报，不绕过。
- 下载他人视频注意版权与平台规则：拆解学习、留 manifest 出处；
  二次发布/商用前确认授权，不冒充原创。
- 不把 X cookie、auth_token 写进脚本/聊天/记忆。
- 直链带 `?tag=` 版本参数会过期，要用时重新 `--info` 取新链。

调研全文（SSSTwitter 平台分析 + 全网同类 skill 对比）见
`references/research-2027-01-02.md`。
