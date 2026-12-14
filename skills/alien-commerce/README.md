# 外星人科普剧情带货（alien-commerce）

> **AI Skills 创作小店** 出品 · 让地球科技从外星人的误解里长出来。

带货视频最常见的死法是**先卖货、后补知识**。观众划走不是不喜欢商品，
是前 3 秒就在喊"买它"。

这个 Skill 换一条路：让外星人先犯一个错。观众看他把地球科技理解成反重力场，
跟着笑，顺手把知识点听了，最后发现他理解错的那件事，正是自己要买的东西。

**科普是钩子，商品是答案。**

## 产出什么

1. **科普事实卡**：每条结论四件套（结论 / 依据 / 来源 / 状态），带量纲，可被第二个人查证
2. **脚本卡**：六段 + 八节拍（钩子 → 外星设定 → 反差误解 → 真相科普 → 证据 → 商品带出 → 行动指令 → 免责）
3. **分镜与生成提示词**：景别、机位、光线、画幅、时长齐全
4. **字幕与发布包**：SRT + 成片 + 封面 + 文案 + 话题标签
5. **机械校验器**：三道闸门，不过不交付

## 快速开始

把下面这句发给你的 Agent（豆包工作、WorkBuddy、Codex、Muse 等均可）：

> 用 https://github.com/gyc567/great-skill-center/tree/main/skills/alien-commerce 帮我做一条外星人视角的科普带货视频，商品是 30 厘米口径的麦饭石不粘锅

手动安装：

```bash
npx -y skills add gyc567/great-skill-center -g --skill alien-commerce --agent '*' -y
```

## 三道机械闸门

```bash
# 1. 脚本卡（可同时联查事实卡）
python3 scripts/aliencheck.py check-script examples/script.example.md --claims examples/claims.example.md

# 2. 科普事实卡（可同时联查脚本卡）
python3 scripts/aliencheck.py check-claims examples/claims.example.md examples/script.example.md

# 3. 发布包目录
python3 scripts/aliencheck.py check-package examples/publish-package
```

退出码：`0` = PASS，`1` = FAIL（列出每个问题），`2` = 用法错误。

### 管什么

| 闸门 | 拦住的问题 |
|------|-----------|
| `check-script` | 段落/节拍缺失或乱序、钩子超过 3 秒、结论没有依据、台词时长对不上目标时长、绝对化与疗效红线、敏感品类没有免责、漏了 AIGC 标注与素材授权 |
| `check-claims` | 事实缺字段、依据或来源是占位符、状态取值非法、量化结论没有单位、脚本结论在事实卡里查不到出处、「待核验」结论混进了台词 |
| `check-package` | 缺文件、空文件、SRT 序号断档或时间轴倒退、单条字幕过长、字幕总时长对不上、字幕里有红线词、话题标签数量或格式不对、文案超长或漏标注 |

## 目录结构

```
alien-commerce/
├── SKILL.md
├── README.md
├── LICENSE
├── scripts/aliencheck.py            # 机械校验器（零依赖，Python 3）
├── templates/script-card.md         # 脚本卡模板
├── templates/claims-card.md         # 科普事实卡模板
├── templates/publish-package.md     # 发布包结构与打包清单
├── examples/script.example.md       # 不粘锅示例（可直接跑校验器）
├── examples/claims.example.md
├── examples/publish-package/        # 完整发布包示例
└── tests/test_aliencheck.py         # 正反例双向测试
```

## 跑测试

```bash
python3 -m unittest discover -s tests -v
```

正例必须 PASS、反例必须 FAIL，两个方向都测——只测正例的校验器等于没测。

## 设计取舍

- **商品带出必须排在真相科普之后**：这是整个 Skill 的核心约束。顺序反了，脚本校验直接 FAIL。
- **结论必须逐字来自事实卡**：科普不是文案，脚本里每一句结论都要能追回到出处；校验器会逐字比对，抄错一个字就拦下。
- **量化结论必须带单位**：`110-120 度` 算带量纲，`110-120` 不算——没有量纲的数字在科普里等于没有数字。
- **待核验的结论不进台词**：查不到出处的科普，宁可删掉，也不要让它出现在带货视频里。

## License

MIT（见 [LICENSE](LICENSE)）。

---

> **ERIC** · AI技术专家，专注于人工智能和自动化工具的研究与应用
> 邮箱 `gyc567@gmail.com` · Twitter `@EricBlock2100` · 微信 `360369487`
> YouTube `@0XBitFinance` · 博客 `topdigg.com`
>
> 品牌：**AI Skills 创作小店** · 如需定制化开发，可直接联系 ERIC。
