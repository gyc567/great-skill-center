# 发布包目录结构

> 校验器：`python3 scripts/aliencheck.py check-package <目录>`

```
publish-package/
├── script.md        # 脚本卡（从 templates/script-card.md 填好）
├── claims.md        # 科普事实卡（结论必须逐字同步到 script.md）
├── subtitle.srt     # 字幕，序号从 1 连续，时间轴递增，单条不超过 6 秒
├── video.mp4        # 成片
├── cover.jpg        # 封面
├── copy.md          # 发布文案，60 字以内，含话题标签与 AIGC 标注
└── tags.txt         # 3-8 个话题，每个一行且以 # 开头
```

## 打包清单

- [ ] `script.md` 里写明「目标时长：XX秒」
- [ ] `claims.md` 每条事实四件套齐全，没有占位符
- [ ] `script.md` 的「结论：」逐字来自 `claims.md`
- [ ] `subtitle.srt` 序号连续、时间轴递增、单条 ≤ 6 秒
- [ ] 字幕总时长与「目标时长」相差不超过 25%
- [ ] 字幕文本没有红线词（上屏即广告法风险）
- [ ] `tags.txt` 3-8 个话题，都以 `#` 开头
- [ ] `copy.md` 不超过 60 字，带话题标签，带 AIGC 标注
- [ ] 成片与封面已导出，`video.mp4` / `cover.jpg` 非空
- [ ] 所有画面已按平台要求标注 AIGC，素材授权清楚

## 发布路由

- 抖音 / 小红书：文案直接用 `copy.md`，话题用 `tags.txt`。
- 视频号 / B 站：把 `subtitle.srt` 烧进画面，简介换成 `copy.md` 去掉话题后的正文。
- 多平台一次发布：只改 `copy.md` 与 `tags.txt`，`script.md` / `claims.md` 不动，保证所有平台的科普结论一致。
