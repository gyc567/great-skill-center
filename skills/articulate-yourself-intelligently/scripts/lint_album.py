#!/usr/bin/env python3
"""观点库校验器 —— 校验 inner-album.json 是否达到「内心金曲专辑」标准。

拦的是最常见的三种病：
  1. 条数不够（少于 8 条 = 库存不足）
  2. 只有口号没有推理（claim 有，why 只有一句话）
  3. 换汤不换药（同一观点换几种说法凑数）

用法：
    python3 lint_album.py inner-album.json
"""

import argparse
import json
import re
import sys

MIN_IDEAS = 8
MAX_IDEAS = 10
MAX_CLAIM_CHARS = 40
MIN_WHY_CHARS = 30
MIN_DOMAINS = 2
SIM_THRESHOLD = 0.45

REQUIRED_FIELDS = ("id", "claim", "why", "proof", "connects_to")
PLACEHOLDER_PROOF = ("todo", "tbd", "暂无", "待补充", "待核实", "待定")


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
    """字数口径：汉字计 1，英数字母串计 1，标点/空白不计。"""
    return len(re.findall(r"[一-鿿]", text)) + len(re.findall(r"[A-Za-z0-9]+", text))


def bigrams(text):
    """提取汉字二元组作为观点指纹。"""
    cjk = "".join(re.findall(r"[一-鿿]", text))
    return {cjk[i:i + 2] for i in range(len(cjk) - 1)} if len(cjk) >= 2 else set()


def jaccard(a, b):
    return len(a & b) / len(a | b) if (a or b) else 0.0


def lint_album(data, res=None):
    res = res or Result()

    ideas = data.get("ideas") if isinstance(data, dict) else None
    res.check("A01", "JSON 含 ideas 数组", isinstance(ideas, list))
    if not isinstance(ideas, list):
        return res

    n = len(ideas)
    res.check("A02", f"观点条数 {MIN_IDEAS}~{MAX_IDEAS}（实际 {n}）",
              MIN_IDEAS <= n <= MAX_IDEAS,
              "少于 8 条 = 库存不够，发言时还是会现场憋" if n < MIN_IDEAS
              else ("超过 10 条 = 还没收敛，把换汤不换药的合并" if n > MAX_IDEAS else ""))

    # 字段完整性
    incomplete = []
    for i, item in enumerate(ideas):
        if not isinstance(item, dict):
            incomplete.append(f"第{i + 1}条不是对象")
            continue
        for f in REQUIRED_FIELDS:
            v = item.get(f)
            if v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, list) and not v):
                incomplete.append(f"{item.get('id', i + 1)} 缺「{f}」")
    res.check("A03", "每条含 id/claim/why/proof/connects_to", not incomplete,
              "；".join(incomplete[:4]))

    # 主张长度
    long_claims = [x.get("id", i) for i, x in enumerate(ideas)
                   if isinstance(x, dict) and char_count(str(x.get("claim", ""))) > MAX_CLAIM_CHARS]
    res.check("A04", f"每条主张 ≤{MAX_CLAIM_CHARS} 字", not long_claims,
              f"念不顺的主张：{long_claims[:4]}")

    # 推理深度
    thin_why = [x.get("id", i) for i, x in enumerate(ideas)
                if isinstance(x, dict) and char_count(str(x.get("why", ""))) < MIN_WHY_CHARS]
    res.check("A05", f"每条推理 why ≥{MIN_WHY_CHARS} 字", not thin_why,
              f"只有口号没有推理：{thin_why[:4]}")

    # 证据不是占位符 —— "暂无/待补充"子串匹配；单字"无/n/a"只能整串匹配，
    # 否则会误伤"三个月无新增粉丝"这类正常证据。
    def is_placeholder(s):
        s = str(s or "").strip().lower()
        if not s:
            return False
        if s in ("无", "n/a", "na", "无数据", "没有"):
            return True
        return any(p in s for p in PLACEHOLDER_PROOF if len(p) >= 2)

    fake_proof = [x.get("id", i) for i, x in enumerate(ideas)
                  if isinstance(x, dict) and is_placeholder(x.get("proof"))]
    res.check("A06", "证据不是占位符（暂无/待补充）", not fake_proof,
              f"没填证据：{fake_proof[:4]}")

    # 可连接领域
    narrow = [x.get("id", i) for i, x in enumerate(ideas)
              if isinstance(x, dict) and len(x.get("connects_to") or []) < MIN_DOMAINS]
    res.check("A07", f"每条可连接领域 ≥{MIN_DOMAINS}", not narrow,
              f"只能讲一个领域的：{narrow[:4]}")

    # 换汤不换药检测
    grams = [bigrams(str(x.get("claim", ""))) if isinstance(x, dict) else set() for x in ideas]
    dup_pairs = []
    for i in range(len(ideas)):
        for j in range(i + 1, len(ideas)):
            s = jaccard(grams[i], grams[j])
            if s >= SIM_THRESHOLD:
                a = ideas[i].get("id", i) if isinstance(ideas[i], dict) else i
                b = ideas[j].get("id", j) if isinstance(ideas[j], dict) else j
                dup_pairs.append(f"{a}↔{b}({s:.0%})")
    res.check("A08", "观点之间无重复（相似度 <45%）", not dup_pairs,
              f"换汤不换药：{dup_pairs[:4]}")

    return res


def main():
    ap = argparse.ArgumentParser(description="观点库校验")
    ap.add_argument("path", help="inner-album.json")
    args = ap.parse_args()
    try:
        with open(args.path, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as e:
        print(f"❌ 读不到文件：{e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        res = Result()
        res.check("A00", "JSON 合法", False, str(e))
        return res.render(f"观点库校验 · {args.path}")

    return lint_album(data).render(f"观点库校验 · {args.path}")


if __name__ == "__main__":
    sys.exit(main())
