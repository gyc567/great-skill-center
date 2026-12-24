#!/usr/bin/env python3
"""Alien-commerce script checker: pacing, product reveal, micro scenes, compliance."""
import argparse
import re
import sys

SEG_RE = re.compile(r"【(\d+):(\d+)-(\d+):(\d+)\s*([^】]*)】")
BANNED = ["根治", "治愈", "疗效", "保证有效", "全网最低", "销量第一", "最好用", "100%有效", "包治"]
WARN_WORDS = ["最好", "第一", "100%", "最强", "神器", "秒杀", "立刻见效"]


def parse(text):
    matches = list(SEG_RE.finditer(text))
    segs = []
    for i, m in enumerate(matches):
        start = int(m.group(1)) * 60 + int(m.group(2))
        end = int(m.group(3)) * 60 + int(m.group(4))
        body = text[m.end(): matches[i + 1].start() if i + 1 < len(matches) else len(text)]
        dialogue = ""
        dm = re.search(r"【台词】(.*?)(?=【|$)", body, re.S)
        if dm:
            dialogue = re.sub(r"(外星人|地球人)[：:]", "", dm.group(1))
            dialogue = re.sub(r"[\s，。！？、；：\"\"''…—·,.!?;:]", "", dialogue)
        segs.append({"start": start, "end": end, "name": m.group(5).strip(),
                     "body": body, "dialogue_chars": len(dialogue)})
    return segs


def check(text, product=None):
    errors, warnings = [], []
    segs = parse(text)
    if len(segs) < 4:
        errors.append("segments too few: %d (need >=4)" % len(segs))
        return errors, warnings, segs
    total = segs[-1]["end"]
    if not (25 <= total <= 240):
        warnings.append("total %ss outside 25-240s" % total)
    for a, b in zip(segs, segs[1:]):
        if b["start"] > a["end"] + 1:
            warnings.append("time gap: %s ends %ss, %s starts %ss" % (a["name"], a["end"], b["name"], b["start"]))
        if b["start"] < a["end"] - 1:
            errors.append("time overlap: %s / %s" % (a["name"], b["name"]))
    first = segs[0]
    if first["end"] - first["start"] > 8:
        warnings.append("opening segment %ss too long, hook within 5-8s" % (first["end"] - first["start"]))
    if not re.search(r"错|停|别|全是|凭什么", first["body"]):
        warnings.append("opening lacks conflict words")
    for s in segs:
        dur = max(s["end"] - s["start"], 1)
        rate = s["dialogue_chars"] / dur
        if rate > 5.5:
            errors.append("%s dialogue %d chars/%ds = %.1f/s too fast" % (s["name"], s["dialogue_chars"], dur, rate))
        elif rate > 5.0:
            warnings.append("%s dialogue %.1f/s slightly fast" % (s["name"], rate))
        elif s["dialogue_chars"] == 0:
            warnings.append("%s has no dialogue" % s["name"])
    micro = [s for s in segs if re.search(r"微观|缩小进入|内部世界", s["body"])]
    if len(micro) < 2:
        errors.append("micro scenes only %d (need >=2)" % len(micro))
    if product:
        hits = [s for s in segs if product in s["body"] or product in s["name"]]
        if not hits:
            errors.append("product keyword not found: %s" % product)
        else:
            pos = hits[0]["start"] / total if total else 0
            if pos < 0.35:
                errors.append("product reveal at %ss (%.0f%%) too early" % (hits[0]["start"], pos * 100))
            elif pos > 0.70:
                errors.append("product reveal at %ss (%.0f%%) too late" % (hits[0]["start"], pos * 100))
            elif not (0.40 <= pos <= 0.67):
                warnings.append("product reveal at %.0f%%, suggest 45-60%%" % (pos * 100))
    for w in BANNED:
        if w in text:
            errors.append("banned claim word: %s" % w)
    for w in WARN_WORDS:
        if w in text:
            warnings.append("absolute claim word, verify basis: %s" % w)
    # 2026-12-23 user rule: no burned-in AI label; platform declaration only.
    if not re.search(r"勾选[^\n]{0,20}内容由\s*AI\s*生成|平台[^\n]{0,20}AI[^\n]{0,10}声明", text):
        errors.append("missing platform AI declaration checkbox (burned-in label is banned)")
    if not re.search(r"外壳|排名|数字对比|What-if|争议裁决|Top\s*\d|vs\b", text, re.I):
        errors.append("nova shell: declare science shell (ranking/number-contrast/what-if/verdict, 2026-12-23)")
    if not re.search(r"封面大字|大字问句|cover.*question", text, re.I):
        errors.append("nova cover: no big-question cover spec (dual shot + 3-6 word yellow/white question, 2026-12-23)")
    if not re.search(r"Team\s+\w+\s+or\s+Team|站队|报队名", text):
        errors.append("nova ending: no team-choice ending (Team X or Team Y? + Comment your team, 2026-12-23)")
    for line in text.splitlines():
        if re.search(r"禁止|不得|不要|无烧录|不烧录|禁烧录", line):
            continue
        if re.search(r"AI\s*生成标注全程|AI\s*标注全程|画面加\s*AI\s*标识|左上角[^\n]{0,12}AI生成|AILabel", line):
            errors.append("burned-in AI label banned (2026-12-23): " + line.strip()[:80])
            break
    if "实拍" not in text:
        warnings.append("no real-shot demo segment")
    return errors, warnings, segs



def check_nova(text):
    """Nova science-episode script checks (v3, 2026-12-17): hook/scale/height lock."""
    errors, warnings = [], []
    head = text[:1200]
    if not re.search(r"\?|？|为什么|Why", head):
        errors.append("nova hook: no rhetorical question in opening (question must come before answer)")
    if not re.search(r"doing it wrong|don't|doesn't|False|不是|假的|搞错", head):
        warnings.append("nova hook: no negation answer after the question")
    if not re.search(r"\d", head):
        warnings.append("nova hook: no number in opening/title area (move a number into Seg1 or title)")
    if "微观" not in text:
        errors.append("nova scale: no micro-world segment")
    if not re.search(r"宏观|Macro|拉回|pulls back|推镜|pushes in|缩小", text):
        warnings.append("nova scale: no macro<->micro zoom chain markers (Macro/Transition/Micro/Return)")
    if not re.search(r"截图|Screenshot|save this|收藏", text):
        errors.append("nova bookmark item: no screenshot/save instruction")
    if re.search(r"黑块|空白面板|black panel", text):
        warnings.append("nova overlay: black/blank panel mentioned - use translucent overlay on micro image instead")
    if not re.search(r"1\.12|身高锁定|高出约半个头|nose-to-eye level", text):
        warnings.append("nova height lock: script/plan does not state 1.12 height ratio, Nova taller (add anchor sentence)")
    if not re.search(r"外壳|排名|数字对比|What-if|争议裁决|Top\s*\d|vs\b", text, re.I):
        errors.append("nova shell: declare science shell (ranking/number-contrast/what-if/verdict, 2026-12-23)")
    if not re.search(r"封面大字|大字问句|cover.*question", text, re.I):
        errors.append("nova cover: no big-question cover spec (dual shot + 3-6 word yellow/white question, 2026-12-23)")
    if not re.search(r"Team\s+\w+\s+or\s+Team|站队|报队名", text):
        errors.append("nova ending: no team-choice ending (Team X or Team Y? + Comment your team, 2026-12-23)")
    for line in text.splitlines():
        if re.search(r"禁止|不得|不要|无烧录|不烧录|禁烧录", line):
            continue
        if re.search(r"AI\s*生成标注全程|AI\s*标注全程|画面加\s*AI\s*标识|左上角[^\n]{0,12}AI生成|AILabel", line):
            errors.append("burned-in AI label banned (2026-12-23): " + line.strip()[:80])
            break
    return errors, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--product", default=None)
    ap.add_argument("--nova", action="store_true", help="Nova science episode checks (hook/scale/height)")
    args = ap.parse_args()
    text = open(args.file, encoding="utf-8").read()
    if args.nova:
        errors, warnings = check_nova(text)
        segs = []
    else:
        errors, warnings, segs = check(text, args.product)
    if segs:
        total = segs[-1]["end"]
        chars = sum(s["dialogue_chars"] for s in segs)
        print("segments %d | total %ss | dialogue %d chars | avg %.1f/s" % (len(segs), total, chars, chars / max(total, 1)))
        for s in segs:
            print("  %3d-%3ds %s dialogue %d" % (s["start"], s["end"], s["name"], s["dialogue_chars"]))
    for w in warnings:
        print("WARN " + w)
    for e in errors:
        print("ERROR " + e)
    print("PASS" if not errors else "FAIL %d errors" % len(errors))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
