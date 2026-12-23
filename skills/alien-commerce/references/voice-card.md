# 双人声资产卡（2026-12-23 用户定版，写死）

> 优先级：本卡高于此前所有音色口径。任何 Agent 出 Nova 科普集/外星人带货集配音前先读本卡；与旧集 README、续跑包冲突时以本卡为准。两人均为女性，靠音高层级 + 语调区分，不靠降调科技处理。

## 定版音色（不得临场换）

| 角色 | 定版 | 实现 | 参考样本（资产库） |
|---|---|---|---|
| 地球人女主 | 豆包 VV 原声 | 火山豆包 TTS `multi_female_vv_v3_uranus_bigtts`，原声不做变调/DSP | `~/workspace/alien-commerce/assets/audio/voice/heroine-vv-doubao-reference.mp3`（3.26s，用户 2026-12-23 选定） |
| 外星人 Nova | 原来 Nova 女声底座，中位 189Hz | 见下方复刻路线；禁止 Dacey、禁止 -2/-3.5 半音科技版 | `~/workspace/alien-commerce/assets/audio/voice/nova-189hz-whale-reference.mp3`（鲸鱼集 Demucs 去 BGM 分离，43s）；备份 `nova-189hz-whale-prebgm-backup.mp3`（组装 BGM 前原始 segment 切分） |

## 声学锚点（量测口径）

- Nova：鲸鱼集 10 句量测 F0 中位 **189Hz**，句 F0 范围 168–230Hz，谱质心中位 411Hz；平静陈述语调、无降调/回声/电子感处理痕迹。分析全文 `~/workspace/nova-voice-separation-2026-12-23/analysis.md`。
- 女主 VV：定版小样自相关量测 F0 中位约 258Hz（反问句上扬，2026-12-23 本卡建卡时量测）；VV 是固定音色 ID，QC 认 ID + 听感，不拿 258Hz 当逐句硬门禁。
- 区分度设计：女主更高、反问上扬、替观众发问；Nova 更低一档（约 189Hz）、平稳陈述、否定句落地。两声同框必须一耳分开；听不出两个人 = 不过。

## Nova 复刻路线（按序，选一并记录）

1. **零样本克隆优先**：以 `nova-189hz-whale-reference.mp3` 为参考，从中截干净单句 3–10s（优先 F0 接近 189Hz、无残留 BGM 的陈述句）喂克隆 TTS（如 CosyVoice / GPT-SoVITS 类零样本路线，工具与授权用前现查）。克隆样本与参考同句 A/B 听感接近、F0 中位落 180–198Hz 才算锁定。
2. **TTS + DSP 兜底**：克隆不可用时，用普通成年女性 TTS 底座合成，再整体变调把成句 F0 中位校到约 189Hz（容差 180–198Hz）；只做音高校准，**不加**回声/低通/电子科技感处理（用户选的是原声，不是科技版）。
3. 视频模型自带对白路线：提示词写死声调锚句（见下），成段后逐段量 F0；漂出 180–198Hz 的段重抽或改走独立配音覆盖，不带病组装。

声调锚句（写进生成提示词，逐字复用）：
- EN: `Nova speaks in a calm adult female voice, steady declarative tone, medium-low pitch around 189 Hz, no echo, no robotic effect. The Earth woman speaks in a brighter Asian female voice with upward questioning intonation. Two clearly different female voices.`
- 中文：`Nova 为平稳成年女声、陈述语调、中低音高约189Hz，无回声无电子音；地球女主为更明亮的亚洲女声、反问上扬；两个明显不同的女声。`

## 语速门禁（写死）

- 英文台词 **2.6–3.1 词/秒**，逐句/逐段算：词数 ÷ 该句 TTS 实测时长（ffprobe），不看全片平均、不按词数估时长。
- 中文台词 ≤4.2 字/秒（目标 3.9），同法实测。
- 超速：删词改写后重合成；过慢：先调 TTS 合成语速参数重跑，后期 atempo 上限 1.10 倍，仍不达标就缩句/重切段，禁止加速到不自然。
- 已知偏差：豆包 VV/Dacey 小样实测约 2.1–2.3 词/秒（偏慢），新集合成时必须提速或缩句到达标，不许沿用小样语速直接组装。
- 句间停顿 0.3–0.35s；字幕时间轴跟配音实测走，不跟画面段走。

## 配音 QC（组装前逐项打勾，记录进 QC 文件）

- [ ] 女主全部台词为 VV（`multi_female_vv_v3_uranus_bigtts`）原声，无变调
- [ ] Nova 台词 F0 中位 180–198Hz（量测值记录），无 Dacey、无降调科技处理
- [ ] 双声一耳可分（女主上扬发问 / Nova 平稳陈述），人工听 1 遍
- [ ] 每句语速 2.6–3.1 词/秒（英文）实测达标，超标句已重合成/缩句
- [ ] STT 转写与台词稿逐句一致（或字幕对齐 token 完整 + 人工听核）
- [ ] BGM 在组装步才加（Mixkit 候选二、0.35、-16 LUFS），配音干声先行测时长

## 作废口径（禁止再用）

- Nova = 豆包 Dacey（原声 / -2 半音 / -3.5 半音科技版）：2026-12-23 用户改定原 Nova 189Hz，Dacey 三版小样仅留调研存档（`~/workspace/nova-voice-research-2026-12-23/samples/B/C/D-*.mp3`），不得进成片。
- 地球人 = 鲸鱼集分离女孩声：与 Nova 同底座、区分度衰减，用户已选 VV 替代；`girl-demucs.mp3` 仅作分析对照。
- 「外星人清亮压迫感」旧声调词：与 189Hz 平稳陈述定版冲突，提示词改用上方锚句。
