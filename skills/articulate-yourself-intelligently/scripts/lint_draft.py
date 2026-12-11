#!/usr/bin/env python3
"""成稿结构校验器 —— 按框架（micro / pyramid / synthesis）机械判定。

拦的是写文章时最常见的五种病：
  1. 结构缺块（三段式只有问题和解法，中间没放大）
  2. 结论后置（金字塔原理把答案藏到最后）
  3. 跨域掉书袋（只扔个"熵"的名词，没建立映射）
  4. 解法全是空话（"多读书""坚持练习"）
  5. 句式单一（全篇没有例子/比喻/数据/设问）

成稿格式：用二级标题标出结构块，见 references/frameworks.md。

用法：
    python3 lint_draft.py draft.md --framework micro
    python3 lint_draft.py draft.md --framework pyramid
    python3 lint_draft.py draft.md --framework synthesis
"""

import argparse
import re
import sys

PLACEHOLDER = re.compile(r"\{[a-z_][a-z_0-9]*\}")

AI_SLOP = [
    "震撼", "史诗", "绝绝子", "YYDS", "yyds", "赋能", "抓手", "引爆",
    "爆款密码", "教科书级", "降维打击", "认知觉醒", "底层逻辑",
]

# 各框架的结构块（二级标题别名）
ALIASES = {
    "problem": ["problem", "问题", "痛点"],
    "amplify": ["amplify", "放大", "代价"],
    "solution": ["solution", "解法", "解决方案"],
    "main_idea": ["main idea", "main_idea", "核心观点", "核心结论", "结论"],
    "arguments": ["arguments", "论点", "支撑论点"],
    "evidence": ["evidence", "证据", "数据与案例", "案例"],
    "introduction": ["introduction", "引言", "开头"],
    "cross_domain": ["cross-domain", "cross_domain", "cross domain", "跨域", "跨域综合", "跨域概念"],
    "unique_solution": ["unique solution", "unique_solution", "独特解法", "行动方案", "具体步骤"],
}

COST_WORDS = ["失去", "代价", "后果", "恶化", "浪费", "损失", "成本", "错过", "没人", "失败", "白忙"]
ACTION_WORDS = ["先", "用", "做", "改", "停止", "开始", "建立", "步骤", "记录", "拆", "写", "问"]

# 乐高积木识别
LEGO_PATTERNS = {
    "personal": r"(我曾经|我自己|那年|当时|去年|前年|第一次|\b(19|20)\d\d\s*年)",
    "metaphor": r"(就像|好比|如同|相当于|打个比方)",
    "data": r"\d+(?:\.\d+)?\s*(%|倍|万|千|个|天|分钟|小时|元|次)",
    "question": r"[？?]",
    "reframe": r"(不是.{0,24}而是|换个角度|反过来说|换一种看法)",
    "quote": r"(《[^》]+》|「[^」]{4,}」|“[^”]{4,}”)",
}
LEGO_NAMES = {
    "personal": "个人经历",
    "metaphor": "比喻",
    "data": "数据",
    "question": "设问",
    "reframe": "重构视角",
    "quote": "引语",
}


class Result:
    def __init__(self):
        self.rows = []
        self.failed = 0

    def check(self, code, name, ok, detail=""):
        self.rows.append((code, name, ok, "" if ok else detail))
        if not ok:
            self.failed += 1

    def render(self, title):
        print(f"{title}")
        print("=" * 68)
        for code, name, ok, detail in self.rows:
            mark = "✅" if ok else "❌"
            line = f"  {mark} {code} {name}"
            if detail:
                line += f" — {detail}"
            print(line)
        print("-" * 68)
        print("❌ %d 条未通过" % self.failed if self.failed else "✅ 全部通过")
        return 1 if self.failed else 0


def char_count(text):
    return len(re.findall(r"[一-鿿]", text)) + len(re.findall(r"[A-Za-z0-9]+", text))


def parse_h2(text):
    """按二级标题切块，返回 [(标题, 正文)]。"""
    parts = re.split(r"^##\s+(.+?)\s*$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]


def find_section(sections, key):
    """按别名匹配结构块，返回 (标题, 正文) 或 None。"""
    wanted = ALIASES[key]
    for title, body in sections:
        tl = title.lower()
        for w in wanted:
            if tl == w or tl.startswith(w):
                return title, body
    return None


def detect_legos(text):
    return [name for name, pat in LEGO_PATTERNS.items() if re.search(pat, text)]


def lint_common(text, res):
    ph = PLACEHOLDER.findall(text)
    res.check("G01", "无未替换占位符", not ph, f"未替换：{sorted(set(ph))}" if ph else "")
    hits = [w for w in AI_SLOP if w in text]
    res.check("G02", "无 AI 味套话", not hits, f"出现：{hits}" if hits else "")


def lint_micro(sections, res):
    order = ["problem", "amplify", "solution"]
    found = [find_section(sections, k) for k in order]
    miss = [k for k, f in zip(order, found) if f is None]
    res.check("M01", "三段结构齐（Problem / Amplify / Solution）", not miss,
              f"缺：{miss}" if miss else "")
    if miss:
        return

    problem = found[0][1]
    amplify = found[1][1]
    solution = found[2][1]

    res.check("M02", f"Problem 段具体（≥40 字，实际 {char_count(problem)}）",
              char_count(problem) >= 40, "写具体场景/人物/动作，别只写一句抽象概念")
    cost_hit = [w for w in COST_WORDS if w in amplify]
    res.check("M03", f"Amplify 段写清了代价（≥30 字，实际 {char_count(amplify)}）",
              char_count(amplify) >= 30 and bool(cost_hit),
              "只复述了问题，没写不解决会失去什么")
    action_hit = [w for w in ACTION_WORDS if w in solution]
    res.check("M04", f"Solution 段给出可执行主张（≥20 字，实际 {char_count(solution)}）",
              char_count(solution) >= 20 and bool(action_hit),
              "解法太抽象，写不出下一步做什么")


def lint_pyramid(sections, res):
    res.check("P01", f"结论先行：首个二级标题是 Main Idea（实际「{sections[0][0]}」）",
              find_section([sections[0]], "main_idea") is not None,
              "金字塔原理要求答案在最前，别憋到最后")

    arg_sec = find_section(sections, "arguments")
    ev_sec = find_section(sections, "evidence")
    res.check("P02", "Arguments 块存在", arg_sec is not None)
    if arg_sec is None:
        res.check("P03", "Arguments 含 3~5 个三级论点", False)
        res.check("P04", "Evidence 块存在", False)
        return

    sub = re.split(r"^###\s+(.+?)\s*$", arg_sec[1], flags=re.M)
    # sub = [pre, title1, body1, ...]
    n_args = (len(sub) - 1) // 2
    res.check("P03", f"Arguments 含 3~5 个三级论点（实际 {n_args}）", 3 <= n_args <= 5,
              "少于 3 个论证单薄，多于 5 个听众记不住")

    thin = []
    for i in range(1, len(sub) - 1, 2):
        body = sub[i + 1]
        if char_count(body) < 20:
            thin.append(sub[i].strip()[:16])
    res.check("P04", "每个论点下有推理（≥20 字）", not thin,
              f"只有标题没有论证：{thin}" if thin else "")

    if ev_sec is None:
        res.check("P05", "Evidence 块存在", False)
        return
    ev = ev_sec[1]
    has_num = bool(re.search(r"\d+(?:\.\d+)?\s*(%|倍|万|千|个|天|分钟|小时|元|次)", ev))
    has_case = any(w in ev for w in ["比如", "例如", "案例", "我曾经", "实测", "那年", "我自己的"])
    res.check("P06", "Evidence 含具体数据或案例", has_num or has_case,
              "证据段不能只有'很多人都这样'")


def lint_synthesis(text, sections, res):
    order = ["introduction", "cross_domain", "unique_solution"]
    found = [find_section(sections, k) for k in order]
    miss = [k for k, f in zip(order, found) if f is None]
    res.check("Y01", "三段结构齐（Introduction / Cross-Domain / Unique Solution）", not miss,
              f"缺：{miss}" if miss else "")
    if miss:
        return

    intro = found[0][1]
    cross = found[1][1]
    uniq = found[2][1]

    res.check("Y02", f"Introduction 有问题+代价（≥60 字，实际 {char_count(intro)}）",
              char_count(intro) >= 60, "长文开头要先把问题和代价铺开")

    has_source = ("跨域概念" in cross) or ("·" in cross) or any(
        w in cross for w in ["物理", "经济", "生物", "工程", "心理", "进化", "历史", "设计"])
    res.check("Y03", "跨域段标明了来源概念/学科", has_source,
              "建议写一行：跨域概念：物理学 · 熵")

    map_words = ["映射", "对应", "放到", "类比", "就像", "好比", "相当于", "同理"]
    map_hit = [w for w in map_words if w in cross]
    res.check("Y04", "跨域概念与主题建立了映射", bool(map_hit),
              "只扔了一个学科名词 —— 写清它对应到本题的哪个环节")

    steps = re.findall(r"^\s*(\d+)[.、)]\s*\S+", uniq, flags=re.M)
    res.check("Y05", f"独特解法是编号步骤且 ≥3 步（实际 {len(steps)}）",
              len(steps) >= 3, "独特解法要落成步骤，不能只有'多读书/坚持'")

    legos = detect_legos(text)
    res.check("Y06", f"全篇用到 ≥3 类表达素材（实际 {len(legos)}）", len(legos) >= 3,
              f"当前识别到：{[LEGO_NAMES[x] for x in legos]} —— 句式太单一")


def main():
    ap = argparse.ArgumentParser(description="成稿结构校验")
    ap.add_argument("path", help="markdown 成稿")
    ap.add_argument("--framework", required=True, choices=["micro", "pyramid", "synthesis"])
    args = ap.parse_args()

    try:
        with open(args.path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print(f"❌ 读不到文件：{e}", file=sys.stderr)
        return 2

    res = Result()
    sections = parse_h2(text)
    lint_common(text, res)
    if args.framework == "micro":
        lint_micro(sections, res)
    elif args.framework == "pyramid":
        lint_pyramid(sections, res)
    else:
        lint_synthesis(text, sections, res)
    return res.render(f"成稿校验 · {args.framework} · {args.path}")


if __name__ == "__main__":
    sys.exit(main())
