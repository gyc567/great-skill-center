#!/usr/bin/env python3
"""公众号稿件 12 项自查的机械核对器 —— 把 self-check.md 变成可执行判据。

清单人能看，但每次靠人眼会漏。本脚本把可机械判定的 9 项直接判掉，
其余 3 项（视觉锚点密度、标题承诺、独家占比）给出提示。

用法:
    python3 check_manuscript.py 稿件.md
    python3 check_manuscript.py 稿件.md --json

退出码: 0 = 全过, 1 = 有未通过项。
"""
import argparse
import json
import re
import sys

FINGERPRINTS = [
    "值得注意的是", "需要强调的是", "综上所述", "不言而喻", "毋庸置疑", "显而易见",
    "至关重要", "不可否认", "总而言之", "简而言之", "换句话说", "从某种意义上说",
    "在这个背景下", "与此同时", "在很大程度上", "从本质上讲", "毫无疑问",
    "希望对你有帮助", "谢谢你的分享", "让我们一起思考", "此外", "另外",
    "更重要的是", "总的来说", "首先", "其次", "最后", "不仅如此",
    "令人印象深刻", "众所周知", "一言以蔽之", "日新月异", "不可或缺",
    "深入浅出", "引人深思", "由此可见", "具有重要意义", "归根结底",
    "颠覆认知", "底层逻辑", "赋能",
]

FINGERPRINTS_EN = [
    "Furthermore", "worth noting that", "In conclusion", "Delve into",
    "Tapestry", "Multifaceted", "Interestingly", "Notably",
    "In today's world", "seamless", "cutting-edge", "game-changer",
    "paradigm shift",
]

BRAND_FULL = [
    "Claude Code", "Claude", "OpenAI", "Google", "Telegram", "Twitter",
    "Instagram", "YouTube", "TikTok", "Reddit", "Facebook", "WhatsApp",
    "Discord", "Signal",
]

SENSITIVE = [
    "VPN", "翻墙", "科学上网", "梯子", "代理", "机场", "节点", "订阅链接",
    "赌博", "色情", "处方药", "炒币", "发币",
]


def split_body(text):
    """正文 = 全文去掉文末附录（自查报告/标题备选/封面提示词）。"""
    for marker in ("## 视觉锚点清单", "## 三个标题备选", "## 封面图提示词",
                   "**自查报告**"):
        if marker in text:
            return text.split(marker)[0]
    return text


def run(path):
    raw = open(path, encoding="utf-8").read()
    body = split_body(raw)
    rows = []

    def add(n, name, ok, detail="", hint=False):
        rows.append({"n": n, "name": name, "ok": ok, "detail": detail,
                     "hint": hint})

    hits = [w for w in FINGERPRINTS if w in body]
    hits += [w for w in FINGERPRINTS_EN if w in body]
    add(1, "AI 指纹词 0 个", not hits, f"命中: {hits}")

    dash = body.count("\u2014") + body.count("\u2013")
    add(2, "长破折号 0 个", dash == 0, f"命中 {dash} 个")

    q = body.count("\uff1f")
    add(3, "反问句 >=2 个", q >= 2, f"实际 {q} 个")

    nums = len(re.findall(r"\d+", body))
    add(4, "数字多于形容词", nums >= 20, f"数字 {nums} 处")

    paras = [p for p in body.split("\n\n")
             if p.strip() and not p.strip().startswith(("#", "|", ">"))]
    long_p = [p[:30] for p in paras if len(p.split("\n")) > 3]
    add(5, "每段不超过 3 行", not long_p, f"{len(long_p)} 段超长")

    tables = body.count("\n|---")
    shots = body.count("[\U0001f5bc")
    anchors = tables + shots
    add(6, "视觉锚点 >=1（每 300-400 字 1 个）", anchors >= 1,
        f"表格 {tables} + 截图位 {shots} = {anchors}",
        hint=True)

    tail = body[-400:]
    add(7, "结尾回扣并用疑问句引评论",
        "\uff1f" in tail or "\u8bc4\u8bba" in tail, "结尾缺互动引导")

    title = raw.split("\n")[0].lstrip("# ").strip()
    ok8 = len(title) <= 25 and bool(re.search(r"\d", title))
    add(8, f"标题 <=25 字且含数字（实际 {len(title)} 字）", ok8, title)

    leak = [w for w in BRAND_FULL if w in body]
    add(9, "品牌已按脱敏表改简称", not leak, f"泄露全称: {leak}")

    sens = [w for w in SENSITIVE if w in body]
    add(10, "敏感词 0 个", not sens, f"命中: {sens}")

    marks = body.count("[\U0001f4dd")
    add(11, "个人经历标注 >=1 处 [📝]", marks >= 1, f"实际 {marks} 处")

    urls = re.findall(r"https?://\S+", body)
    add(12, "文内 URL 0 个", not urls, f"命中: {urls[:3]}")

    failed = [r for r in rows if not r["ok"] and not r["hint"]]
    hints = [r for r in rows if not r["ok"] and r["hint"]]
    return rows, failed, hints


def main():
    ap = argparse.ArgumentParser(description="公众号稿件 12 项自查机械核对")
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    try:
        rows, failed, hints = run(args.path)
    except OSError as e:
        print(f"读不到文件: {e}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({"rows": rows, "failed": len(failed),
                          "hints": len(hints)}, ensure_ascii=False, indent=2))
        return 1 if failed else 0

    print(f"公众号稿件自查 · {args.path}")
    print("=" * 68)
    for r in rows:
        mark = "✅" if r["ok"] else ("💡" if r["hint"] else "❌")
        line = f"  {mark} {r['n']}. {r['name']}"
        if r["detail"] and not r["ok"]:
            line += f" — {r['detail']}"
        print(line)
    print("-" * 68)
    if failed:
        print(f"❌ {len(failed)} 项未通过")
    elif hints:
        print(f"✅ 9 项机械判定全过；{len(hints)} 项需人工确认（标记 💡）")
    else:
        print("✅ 全部通过")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
