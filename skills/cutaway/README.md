# 3D 拆解动画大师（cutaway）

> 📦 **本 Skill 由 AI Skills 创作小店 整理分发**，版权归原作者 Nyxera0x、whaleyxbt 所有。
> 许可：MIT（可商用，保留版权声明）。上游仓库：https://github.com/Nyxera0x/cutaway
> 如需定制化开发，可直接联系 ERIC —— 邮箱 gyc567@gmail.com · 微信 360369487 · Telegram @fatoshi_block

一张参考图进去，一个会自己拆开的 3D 物件出来。

> 英文版原始说明见 [README.upstream.md](README.upstream.md)

---

## 一、这是什么

用**纯代码**写的 three.js 机械拆解场景：外壳、电路、齿轮、内脏逐层分离，
每个部件都有独立按钮和特写机位，页面带章节切换、遥测面板和 60fps 影片 + 同步程序化配乐。

**不需要任何外部 3D 资产**（模型、贴图都不带），全部由代码生成 —— 所以产出物是**单文件 HTML**，
双击就能在浏览器打开，还能直接发给别人。

| 你想要的 | 产出 |
|---|---|
| 3D 可拆解模型 / 爆炸图 / 剖面视图 | 逐层分离的白壳 + 绿色发光 + 引线标注 |
| 交互控制台 | 每部件一个按钮、特写机位、章节切换、遥测卡片 |
| 可分享成品 | 单文件 HTML，离线可跑，0 外部依赖 |
| 成片 | 60fps mp4 + 与画面共用时间轴的程序化配乐 |

---

## 二、装起来要什么

| 依赖 | 版本 | 说明 |
|---|---|---|
| Node.js | **20+** | 必需 |
| npm 依赖 | 见 `package.json` | esbuild / playwright / three |
| Playwright Chromium | 最新 | 录屏和截图用 |
| ffmpeg | 最新 | 只有出 mp4 时需要 |
| Python 3 | 最新 | 只有出配乐时需要 |

首次安装：

```bash
cd <skill目录>
npm install
npx playwright install chromium
```

> Chromium 约 360MB，装完 `cutaway-out/` 里的 HTML 直接双击就能看。

---

## 三、怎么用

### 构建一个现成示例

```bash
node sims/build.mjs tarantula-film
```

输出：`cutaway-out/dist/tarantula-film.html`（单文件，约 885KB）

内置三个可直接跑的示例：

| 名称 | 说明 |
|---|---|
| `tarantula-film` | 机器人蜘蛛拆解片（默认推荐） |
| `piranha-film` | 食人鱼机械体 |
| `wasp-film` | 黄蜂机械体 |

### 换成自己的物件

1. 把参考图给 Agent，让它读 `docs/PROMPTS.md` 和 `docs/LESSONS.md`
2. Agent 写 `sims/<name>/` 下的场景代码 + `timeline.json` 时间轴
3. 构建：

```bash
node sims/build.mjs <name>
```

### 录成影片

```bash
node sims/capture.mjs <name> --size 1600x900 --out film.mp4
```

### 配乐

```bash
python3 run_sfx.py <name>
```

---

## 四、目录结构

```
cutaway/
├── SKILL.md              主入口
├── README.md             本文件（中文）
├── README.upstream.md    上游原始英文说明
├── LICENSE               MIT（上游版权声明）
├── package.json          npm 依赖
├── paths.mjs             路径解析
├── sheet.mjs             部件清单表
├── wave.mjs              波形/配乐辅助
├── run_sfx.py            音效生成入口
├── sims/                 场景源码
│   ├── build.mjs         构建脚本
│   ├── capture.mjs       录屏/截图脚本
│   ├── kit/              通用运行时
│   ├── green/            绿幕场景 + 3 个审查工具
│   ├── tarantula-film/   机器人蜘蛛
│   ├── piranha-film/     食人鱼
│   └── wasp-film/        黄蜂
├── sfx/                  音效与配乐工具
└── docs/                 工作方法与提示词
```

---

## 五、工作方法（上游总结）

1. **一张参考图定风格** —— Agent 读图后重建，绝不直接导入图片
2. **为这张图列检查清单** —— 10~12 条编号项，每轮逐条判定「是 / 部分 / 否」
3. **量化而非凭感觉** —— 深色机构占比和比例都要对图测量
4. **先出静帧** —— 第 2 轮后停下等用户确认，没点头不进入录制
5. **影片复用最接近的示例** —— 身体部分 1:1 改，只换躯干，每个部件配专属机位
6. **10 秒短版**另写脚本、另做开场和收尾

---

## 六、注意事项

- **产物路径是相对当前工作目录的** —— 在哪个目录跑 `build.mjs`，`cutaway-out/` 就出现在哪
- 录屏需要 Playwright Chromium；只出 HTML 也需要 npm 依赖
- 场景代码由 Agent 生成，改动前建议先跑一次 `node sims/build.mjs <name>` 确认基线可构建
- npm 12 默认拦截 install scripts，若 esbuild 报错，执行 `npm install-scripts approve esbuild`

---

## 七、许可与署名

本 Skill 基于 [Nyxera0x/cutaway](https://github.com/Nyxera0x/cutaway) 整理分发，
原作 MIT 许可，版权声明完整保留在 `LICENSE` 中。

MIT 允许商用、修改、再分发，**唯一硬性要求是保留版权声明和许可文本** —— 请勿删除 `LICENSE`。

上游还基于 [whaleyxbt/claude-motion](https://github.com/whaleyxbt/claude-motion)（MIT）构建，
运行时、帧捕获、声音引擎和审查规则均来自那里；录音样本为 Freesound 的 CC0 内容，
由 [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) 整理，
来源见 `sfx/samples/SOURCES.md`。
