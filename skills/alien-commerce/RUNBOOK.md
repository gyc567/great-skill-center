# RUNBOOK — 唯一入口（P0 写死，2026-12-23）

> 任何 Agent 做 Nova 科普/外星人带货视频，**先读本文件**，再读三卡+声音卡。冲突时：用户当次指令 > 本 RUNBOOK > SKILL.md 旧章节 > 旧集 README/续跑包。不得临场换性别、换音色、换身高、换 BGM、加烧录标注。

## 写死常量（机器校验，改须用户拍板+改校验器）

| 项 | 写死值 |
|---|---|
| 角色 | Nova=成年女性外星人；地球人=成年亚洲女性。禁止男性角色/男声 |
| 身高 | Nova=女主×1.12，容差 1.10–1.14，Nova 更高约半头；0.90 作废 |
| 参考顺序 | ①标尺图 nova-heroine-height-scale-1.12.webp ②alien-three-view.webp ③heroine-v4-three-view.webp ④本段首帧 |
| 地球人声 | 豆包 VV 原声 `multi_female_vv_v3_uranus_bigtts`，不变调 |
| Nova 声 | 原女声底座中位 189Hz，容差 180–198Hz；禁 Dacey/-2/-3.5 半音/回声电子音 |
| 语速 | 英文 2.6–3.1 词/秒逐句实测；中文 ≤4.2 字/秒 |
| BGM | 组装步才加：Mixkit 候选二 bgm-free-mixkit270.mp3，音量0.35，淡入0.5s，58s起淡出，整片-16 LUFS；生成段禁 BGM |
| AI 标注 | 禁烧录「AI生成」（任何位置/全程）；只勾平台「内容由AI生成」声明 |
| 收藏物 | 半透明叠主题/微观图，占屏≤65%，禁大黑块/空白框 |
| 确认点 | ①选题+文案 ②首帧 ③成片发布；未确认不进下一步、不自动发布 |

## 八步门禁（每步过 gate_check 才进下一步）

1. **定题**：三锁（人群×场景×悖论/痛点）+三筛≥11；Nova 只地球/宇宙冷门奇观，非 AI 题材。
2. **文案**：反问0-3s→否定3-7s→数字7-10s；四门禁；事实逐句标源；`alien_check.py --nova` PASS。
3. **声音/白模**：VV+189Hz 干声先行，逐句语速实测；逐秒分镜（前10s逐秒）。
4. **首帧**：先4后2；三卡拼装提示词；逐张量身高1.10-1.14、查脸/服装/性别；用户确认。
5. **视频**：逐段生成（钩子/缩放/收尾优先真生成，微观可静帧推镜试点须用户定）；逐段抽中帧比首帧+量身高+量F0，超差只重抽该段≤1次自动。
6. **组装**：字幕模板（英34/中42、中文16字断行、标题前3.5s、无AILabel）；收藏表半透明；BGM 按上表；抽帧查溢出/黑块/水印。
7. **发布**：防重复查 project.json；勾平台AI声明；删文案文件名尾；上传版≤14MB；用户确认后发，回报完整URL。
8. **复盘**：24h 收藏率/完播/关注（带货加点击成交退货）写回 topic-bank 与 project.json。

## 状态机

每集目录放 `project.json`（模板 templates/project.json）。状态只能顺序推进：
`topic→script→voice→firstframe→video→assembly→publish→review→done`，任一步可→`blocked`（写 blocked_reason），blocked 只能回原步。生成/发布前先查状态防重复；每步完成写 evidence（文件路径/量测值/校验输出），无 evidence 不许推进。校验：`python3 scripts/gate_check.py <project.json>`。

## 提示词拼装

禁止手写整段提示词。`python3 scripts/prompt_assemble.py --scene ... --action ... --scale Macro --dialogue ...` 脚本注入角色卡/身高锚/声音锚/风格前缀/禁项，Agent 只填变量，一次只变一个变量。拼装器拒绝男性/男声/Dacey/烧录标注/黑块等违禁变量。

## 成本纪律

视频段是稀缺资源（周约24-30段估算）：首帧先行挡返工；低清试错；失败只重跑失败段；静帧推镜/收藏表停留替代非关键真生成（试点须用户定）；生成前报段数估算。

## 失败模式

见 references/failure-modes.md，逐条拦截。QC 记录逐项打勾，禁止「零漂移」笼统带过。
