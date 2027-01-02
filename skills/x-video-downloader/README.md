# x-video-downloader

X / Twitter 公开帖视频下载 Skill：链接进来，最高清 MP4 落盘。
无 API key、无登录、无广告、无强制等待——ssstwitter 手工粘贴的自动化替代。

## 一句话安装

把下面这句发给你的 Agent（豆包工作 / WorkBuddy / Codex / Muse 等）：

```text
分析并安装 https://github.com/gyc567/great-skill-center/tree/main/skills/x-video-downloader
```

## 能力清单

- 单帖 / 批量下载公开 X 视频、GIF、原图，附带 MP3 提取（需 ffmpeg）
- 清晰度可选：`best` / `worst` / 短边像素上限（如 `-q 720`）
- `--info` 列全部 variant，`--url-only` 只给直链
- 双引擎：FxTwitter 公开 JSON 优先，失败自动降级 yt-dlp
  （直播回放/HLS/超长视频兜底，`pip install yt-dlp`）
- Range 分片断点续传 + 总长校验，抗 video.twimg.com 掐断长连接
- `manifest.jsonl` 出处账：作者、原帖 URL、sha256、下载时间

## 快速开始

```bash
python3 scripts/x_download.py https://x.com/user/status/1234567890
python3 scripts/x_download.py --batch urls.txt -o downloads/x
```

零依赖（Python 3.9+ 标准库）。只支持公开帖，不绕过私密账号；
下载他人内容注意版权，二次发布/商用前确认授权。

详细说明见 [SKILL.md](SKILL.md)，调研报告见
[references/research-2027-01-02.md](references/research-2027-01-02.md)。
