# AI 短剧带货一键生成器

> 前 30 秒好莱坞高能短剧 + 后 10 秒荒诞反转带货 —— 输入产品信息，输出全套可投喂的产物。

一条能带货的短视频，结构上不是"广告 + 片子"，而是**同一件事的两面**：主角从一个极端处境里掉进一家店，掉得越荒诞，店越真实。

这个 Skill 把整条链路固化下来，产出的不是思路，是**能直接复制去用的成品**：文案能直接进 TTS，分镜能直接进生图，提示词能直接粘进视频工具。

## 它解决什么

| 常见做法 | 这个 Skill |
|---|---|
| 先写分镜再配音，后面时间轴全错 | 先声后画：配音先行，画面按音频秒级回填 |
| 提示词写"好莱坞大片"，出来全是 AI 味 | 形容词强制翻译成摄影参数：35mm 胶片、侧逆光、皮肤毛孔、高速快门动态模糊 |
| 前后两段拼接跳戏 | 极近景特写 → 大广角全景，硬切无痕 |
| 结尾突然变成广告 | 落地瞬间画质硬切 iPhone 手持直拍，反差本身就是创意 |
| 分镜表靠肉眼查时间轴 | 五个机械校验器，时间轴有缝、卖点提前、参考图没被引用，立刻拦下 |

## 快速开始

```bash
# 1. 按产品类型取候选（主角 / 危险场景 / 反转道具）
python3 scripts/match_params.py --product-type "咖啡" --seed 42

# 2. 写完文案后机械校验
python3 scripts/lint_script.py 文案.txt \
  --product-name 山野咖啡 \
  --selling-points "现磨冰美式,桂花拿铁,流心巴斯克" \
  --reversal-prop 大白床单 --duration 45

# 3. 分镜表校验（时间轴连续性 / 景别交替 / 衔接点 / 带货转场点）
python3 scripts/lint_storyboard.py 分镜.md --duration 45 --split-at 26

# 4. 资产图提示词校验（≤5 张 / 摄影参数 / iPhone 反差）
python3 scripts/lint_asset_prompts.py 资产图提示词.md

# 5. 视频提示词校验（参考图绑定 / 时间轴 / 画质过渡 / 卡点指南）
python3 scripts/lint_video_prompts.py 视频提示词.md --assets 资产图提示词.md --duration 45

# 或者一步跑完
python3 scripts/lint_all.py 文案.txt 分镜.md 资产图提示词.md 视频提示词.md --duration 45
```

## 五步流水线

```
Step 1 脚本生成      →  纯解说文案 220~250 字，7~12 字短句
Step 2 音频生成      →  剪映/魔音 TTS，1.5 倍速，**量出实测总时长**
Step 3 分镜脚本      →  秒级时间线 + 快切分镜 + 两段衔接点 + 带货转场点
Step 4 资产图        →  ≤5 张：主角三视图 / 空镜 / 关键锚点图
Step 5 视频提示词    →  两段可直接粘贴 + 剪辑卡点指南
```

## 六条铁律

1. **先声后画** —— 永远先生成配音音频，再按音频时间线填画面
2. **去 AI 味** —— "大片感"不算参数，35mm 胶片 / 高反差侧逆光 / 真实皮肤毛孔 / 高速快门动态模糊才算
3. **画质反差** —— 前段电影胶片感 → 落地瞬间硬切 iPhone 手持直拍
4. **快切节奏** —— 1.5~2.5 秒一镜，远景 → 特写 → POV 高频交替
5. **无痕拼接** —— 两段靠「极近景特写 → 大广角全景」硬切
6. **带货卡点** —— 带货转场落在总时长 75% 附近

## 内置校验器

项目规则要求「每个 Skill 配一个能机械判定的校验器，并做正反例双向验证」。这里有 5 个：

| 校验器 | 拦什么 |
|---|---|
| `lint_script.py` | 字数越界、短句占比不足、五段结构缺失、卖点/品牌提前、AI 味禁词、镜号残留 |
| `lint_storyboard.py` | 时间轴有缝/重叠/对不上总时长、景别不交替、衔接点景别错、带货转场点位置偏 |
| `lint_asset_prompts.py` | 资产图超 5 张、只写"大片感"没写参数、缺 iPhone 反差图、缺负面提示词 |
| `lint_video_prompts.py` | 参考图只列不引用、引用了不存在的编号、时间轴有缝、画质过渡缺失、卡点指南不全 |
| `match_params.py` | auto 参数匹配（查表，不让模型现编） |

测试：`python3 -m unittest discover -s tests` —— 36 个用例，正例必须 PASS，改坏的正例必须 FAIL。

## 适用范围

- **线下本地生活**：火锅店、烘焙店、民宿、洗车店、景区文旅
- **线上电商带货**：把"飞进实体店"换成"落地掏出装备"（户外装备、便携咖啡机、防晒衣）

## 目录

```
ai-short-drama-sales-generator/
├── SKILL.md                      主文件：铁律 / 参数 / 流程 / 坑
├── references/
│   ├── prompt-templates.md       5 个提示词模板（拆解/文案/分镜/资产/视频）
│   ├── script-formula.md         五段填空公式 + 文案硬规则 + 卖点写法
│   └── auto-match.md             产品类型 → 主角/场景/道具映射表
├── scripts/
│   ├── match_params.py           auto 匹配
│   ├── lint_script.py            文案校验
│   ├── lint_storyboard.py        分镜表校验
│   ├── lint_asset_prompts.py     资产图提示词校验
│   ├── lint_video_prompts.py     视频提示词校验
│   └── lint_all.py               一键全跑
└── tests/
    ├── test_lints.py             正反例双向验证（36 用例）
    └── fixtures/                 合规样例（山野咖啡全链路）
```

## 许可

MIT —— 可商用、可修改、可分发。详见 [LICENSE](LICENSE)。

---

**ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
Telegram https://t.me/fatoshi_block · 频道 https://t.me/cryptochanneleric
加密情报群 https://t.me/btcgogopen · YouTube `@0XBitFinance` · 博客 `topdigg.com`

品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
