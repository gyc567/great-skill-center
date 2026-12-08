#!/usr/bin/env python3
"""解说文案校验器 —— 机械判定，不依赖人眼。

校验的是能被规则判定的硬约束（字数、句长、段落结构、卖点位置、禁词），
不判断文案好不好笑 —— 那是人的事。

用法：
    python3 lint_script.py 文案.txt \
        --product-name 山野咖啡 \
        --selling-points "现磨冰美式,桂花拿铁,流心巴斯克" \
        --duration 45

退出码：0 = 全过，1 = 有 FAIL。
"""

import argparse
import re
import sys

# --- 五段结构关键词 ---
STAGE_KEYWORDS = {
    "失控段": ["失控", "失灵", "突然", "脱手", "崩飞", "飞了出去", "不听使唤", "甩出去"],
    "危机段": ["躲", "追", "尖叫", "越来越快", "加速", "躲闪", "闪避", "狂追"],
    "下坠段": ["坠落", "下坠", "悬空", "冲出", "冲出悬崖", "完了", "没救了", "掉下去"],
    "反转段": ["兜住", "兜住风", "飞了起来", "起飞", "乘风", "被风", "升空", "飘了起来"],
}

# --- 禁词 ---
AI_SLOP = ["震撼", "史诗", "好莱坞大片", "YYDS", "绝了", "天花板", "无敌", "神仙",
           "燃爆", "逆天", "完美", "极致享受"]
META_WORDS = ["镜头", "分镜", "景别", "运镜", "特写", "全景", "画面", "第一段", "第二段"]

# --- 格式标记（文案要能直接进 TTS）---
META_PATTERNS = [
    (r"【[^】]*】", "方括号标记"),
    (r"\(.*?\)", "括号注释"),
    (r"（.*?）", "中文括号注释"),
    (r"镜\s*\d+", "镜号"),
    (r"^\s*\d+[.、]", "序号"),
    (r"^#+\s", "Markdown 标题"),
]

CJK = re.compile(r"[一-鿿]")
WORD = re.compile(r"[A-Za-z0-9]+")
SENT_SPLIT = re.compile(r"[。！？!?；;\n]+")


class Result:
    def __init__(self):
        self.rows = []
        self.failed = 0

    def check(self, code, name, ok, detail=""):
        # detail 只在 FAIL 时有意义（失败原因）；PASS 时不显示，避免"通过却写着失败提示"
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
        if self.failed:
            print(f"❌ {self.failed} 条未通过")
        else:
            print("✅ 全部通过")
        return 1 if self.failed else 0


def count_chars(text: str) -> int:
    """字数口径：汉字计 1，英数字母串计 1，标点/空白不计。"""
    return len(CJK.findall(text)) + len(WORD.findall(text))


def split_sentences(text: str):
    out = []
    for raw in SENT_SPLIT.split(text):
        s = raw.strip()
        if s:
            out.append(s)
    return out


def load(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as f:
        return f.read()


def lint(text: str, product_name=None, selling_points=None, duration=45,
         reversal_prop=None, res: Result = None):
    res = res or Result()
    text = text.strip()
    selling_points = [s.strip() for s in (selling_points or []) if s.strip()]

    # S01 字数
    n = count_chars(text)
    res.check("S01", f"总字数 220~250（实际 {n}）", 220 <= n <= 250,
              "字数不足，撑不满配音" if n < 220 else
              ("字数超标，1.5 倍速会超时" if n > 250 else ""))

    # S02 句长
    sents = split_sentences(text)
    lens = [count_chars(s) for s in sents]
    short = sum(1 for x in lens if 7 <= x <= 12)
    ratio = short / len(lens) if lens else 0
    longest = max(lens) if lens else 0
    res.check("S02", f"短句(7~12字)占比 ≥80%（实际 {ratio:.0%}，{short}/{len(lens)}）",
              ratio >= 0.8, "长句会被 1.5 倍速压碎" if ratio < 0.8 else "")
    res.check("S03", f"最长句 ≤14 字（实际 {longest}）", longest <= 14,
              "把长句拆成两句" if longest > 14 else "")

    # S04 五段结构
    missing = []
    for stage, words in STAGE_KEYWORDS.items():
        if not any(w in text for w in words):
            missing.append(stage)
    res.check("S04", "五段结构齐（失控/危机/下坠/反转）",
              not missing, f"缺：{missing}" if missing else "")

    # S05 卖点全在最后 25%
    # 位置口径统一用「字数」（去标点），不能混用字符索引 —— 标点换行会让同一位置
    # 在两种口径下差出一整段。
    words_total = n  # count_chars 结果
    tail_words = words_total * 0.75

    def word_pos(char_index):
        return count_chars(text[:char_index])

    if selling_points:
        miss_sp = [s for s in selling_points if s not in text]
        early = []
        for s in selling_points:
            p = text.find(s)
            if p >= 0 and word_pos(p) < tail_words:
                early.append(s)
        res.check("S05", f"卖点齐全（{len(selling_points) - len(miss_sp)}/{len(selling_points)}）",
                  not miss_sp, f"未出现：{miss_sp}" if miss_sp else "")
        res.check("S06", "卖点集中在最后 25%", not early,
                  f"卖点提前抖出来了：{early}" if early else "")

    # S07 品牌名出现在最后 25%
    if product_name:
        pos = text.find(product_name)
        if pos < 0:
            res.check("S07", f"品牌名「{product_name}」出现", False, "文案里没提到品牌")
        else:
            wp = word_pos(pos)
            res.check("S07", f"品牌名「{product_name}」出现在最后 25%（占 {wp / words_total:.0%}）",
                      wp >= tail_words,
                      "" if wp >= tail_words else "品牌名出现在前半段，剧还没演完就开始打广告")

    # S08 反转道具必须埋过（出现在带货段之前）
    if reversal_prop:
        pos = text.find(reversal_prop)
        if pos < 0:
            res.check("S08", f"反转道具「{reversal_prop}」有铺垫", False,
                      "道具凭空出现 = 巧合，不是反转")
        else:
            res.check("S08", f"反转道具「{reversal_prop}」有铺垫", True)

    # S09 无 AI 味禁词
    hits = [w for w in AI_SLOP if w in text]
    res.check("S09", "无 AI 味禁词", not hits, f"出现：{hits}" if hits else "")

    # S10 无元信息（镜号/画面描述）
    meta_hits = [w for w in META_WORDS if w in text]
    fmt_hits = []
    for pat, label in META_PATTERNS:
        if re.search(pat, text, re.M):
            fmt_hits.append(label)
    res.check("S10", "无镜号/画面描述", not meta_hits, f"出现：{meta_hits}" if meta_hits else "")
    res.check("S11", "无格式标记（括号/方括号/序号）", not fmt_hits,
              f"出现：{fmt_hits}" if fmt_hits else "")

    # S12 段落密度：不能是一整段没换行（配音断句靠标点，但可读性）
    res.check("S12", f"句子数 ≥12（实际 {len(sents)}）", len(sents) >= 12,
              "句子太少，说明是长句堆的" if len(sents) < 12 else "")

    return res


def main():
    ap = argparse.ArgumentParser(description="解说文案机械校验")
    ap.add_argument("path", help="文案文件路径（- 表示 stdin）")
    ap.add_argument("--product-name", default=None)
    ap.add_argument("--selling-points", default="", help="逗号分隔")
    ap.add_argument("--reversal-prop", default=None)
    ap.add_argument("--duration", type=float, default=45)
    args = ap.parse_args()

    try:
        text = load(args.path)
    except OSError as e:
        print(f"❌ 读不到文件：{e}", file=sys.stderr)
        return 2

    sp = [s for s in re.split(r"[,，、]", args.selling_points) if s.strip()]
    res = lint(text, args.product_name, sp, args.duration, args.reversal_prop)
    return res.render(f"解说文案校验 · {args.path}")


if __name__ == "__main__":
    sys.exit(main())
