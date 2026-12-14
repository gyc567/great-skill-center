#!/usr/bin/env python3
"""viral-video-copy 复刻卡机械校验器（零依赖，Python 3）。

用法:
    python3 scripts/copycheck.py check-card <复刻卡.md>

校验:
    1. 五段齐全: 原片拆解 / 可复制公式 / 新脚本 / 分镜与提示词 / 红线检查
    2. 钩子标注: 新脚本段出现「钩子」且标注秒数 <= 3
    3. 时长偏差: 卡内声明「原片时长: X秒」「新片时长: Y秒」时,
       |Y-X|/X <= 30%, 超出必须同段写明「偏差理由」
    4. 红线词拦截: 按词表 + 正则模式三类拦截，命中即 FAIL
       - 绝对化/排名 (只查新脚本段): 投放文案里的夸张表述
       - 功效/疗效 (查新脚本 + 分镜段): 生成画面与字幕里的违规承诺
       - 搬运/侵权 (查新脚本 + 分镜段): 素材来源红线
       (红线检查段里列举这些词做自查不算违规)

退出码: 0 = PASS, 1 = FAIL, 2 = 用法错误
"""
import re
import sys

SECTIONS = ["原片拆解", "可复制公式", "新脚本", "分镜与提示词", "红线检查"]

# 逐字命中的红线词（不分段，全局精确匹配）
REDLINE_WORDS = [
    "治愈", "治疗", "根治", "药到病除", "包治", "药到病除",
    "100%有效", "百分百有效", "百分之百有效",
    "直接搬运", "搬运原片", "下载原片发布", "去水印发布",
    "克隆他的声音", "克隆她的声音", "冒充官方",
]

# 绝对化 / 排名类：只查新脚本（投放文案），拍摄清单里的「最好在窗边拍」不误伤
ABSOLUTE_PATTERNS = [
    (r"(?:全网|全球|全国|行业|品类|同类|销量|排名|市场份额)第一", "绝对化排名"),
    (r"第一(?:品牌|名|人|家)", "绝对化排名"),
    (r"最(?:好|佳|优|强|棒|牛|便宜|低价|划算|有效|安全|干净|先进|专业|高端|顶级)", "绝对化用语"),
    (r"绝对(?:安全|有效|可靠|不会|无|干净|放心)", "绝对化用语"),
    (r"国家级|世界级|全球领先|遥遥领先|前所未有|独家首创", "绝对化用语"),
    (r"包(?:您|你)(?:满意|喜欢|放心)", "承诺用语"),
    (r"保证(?:效果|有效|成功|满意|清洁|去除)", "承诺用语"),
]

# 功效 / 疗效类：新脚本 + 分镜都查（生成画面与字幕同样受管）
EFFICACY_PATTERNS = [
    (r"无副作用|零副作用", "功效承诺"),
    (r"(?:立刻|马上|瞬间|一次)(?:见效|变白|变瘦|治好|见效)", "功效承诺"),
    (r"特效|速效|奇效", "功效承诺"),
    (r"永久(?:干净|去除|有效|不掉色)", "功效承诺"),
    (r"彻底(?:去除|清除|解决)", "功效承诺"),
    (r"(?:100\s*%|百分百|百分之百)(?:有效|有用|干净|去除|安全|治愈|见效|成功|保证)", "功效承诺"),
    (r"万能|绝无仅有|包治百病", "功效承诺"),
]

# 搬运 / 侵权类：新脚本 + 分镜都查
INFRINGEMENT_PATTERNS = [
    (r"搬(?:运|用)原(?:片|视频|音频|BGM|字幕)", "搬运红线"),
    (r"下载原(?:片|视频)(?:后)?(?:发布|二发|重发)", "搬运红线"),
    (r"去水印(?:后)?(?:发布|重发|二发)", "搬运红线"),
    (r"1:1(?:照搬|复制|搬运)|照搬原片|直接照搬", "搬运红线"),
    (r"他人肖像|未授权(?:使用)?(?:他人)?肖像", "肖像红线"),
]


def split_sections(text):
    """按五段标题切分，返回 {段名: 内容}。标题需出现在行首附近（# 或数字编号均可）。"""
    positions = []
    for name in SECTIONS:
        m = re.search(r"(?m)^[^\n]{0,12}" + re.escape(name), text)
        if m:
            positions.append((m.start(), name))
    positions.sort()
    out = {}
    for i, (start, name) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(text)
        out[name] = text[start:end]
    return out


def _scan(text, patterns, label):
    hits = []
    for pattern, kind in patterns:
        m = re.search(pattern, text)
        if m:
            hits.append(f"{label}命中[{kind}]: {m.group(0)}")
    return hits


def check_card(text):
    errors = []
    sections = split_sections(text)

    # 1. 五段齐全
    for name in SECTIONS:
        if name not in sections:
            errors.append(f"缺段: {name}")
        elif len(sections[name].strip()) < 20:
            errors.append(f"段落过短(疑似空段): {name}")
    if errors:
        return errors

    script = sections["新脚本"]
    storyboard = sections["分镜与提示词"]

    # 2. 钩子 <= 3 秒
    hook = re.search(r"钩子[^\n]{0,30}?(\d+(?:\.\d+)?)\s*秒", script)
    if not hook:
        errors.append("新脚本段未标注钩子秒数（需形如「钩子（0-3秒）」）")
    elif float(hook.group(1)) > 3:
        errors.append(f"钩子超时: {hook.group(1)}秒 > 3秒")

    # 3. 时长偏差
    orig = re.search(r"原片时长[:：]?\s*(\d+(?:\.\d+)?)\s*秒", text)
    new = re.search(r"新片时长[:：]?\s*(\d+(?:\.\d+)?)\s*秒", text)
    if orig and new:
        o, n = float(orig.group(1)), float(new.group(1))
        if o > 0 and abs(n - o) / o > 0.30 and "偏差理由" not in text:
            errors.append(
                f"时长偏差过大: 原片{o:g}秒→新片{n:g}秒（>{30}%）且未写偏差理由"
            )
    elif orig or new:
        errors.append("时长声明不完整: 原片时长与新片时长需同时声明")

    # 4. 红线词
    # 逐字红线词全局查（红线检查段自己列举这些词做自查，不算违规 → 只查正文三段）
    body = script + storyboard
    for word in REDLINE_WORDS:
        if word in body:
            errors.append(f"红线词命中: {word}")

    errors += _scan(script, ABSOLUTE_PATTERNS, "绝对化")
    errors += _scan(body, EFFICACY_PATTERNS, "功效")
    errors += _scan(body, INFRINGEMENT_PATTERNS, "侵权")

    return errors


def main(argv):
    if len(argv) != 3 or argv[1] != "check-card":
        print(__doc__)
        return 2
    with open(argv[2], encoding="utf-8") as f:
        text = f.read()
    errors = check_card(text)
    if errors:
        print("FAIL")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("PASS: 五段齐全 / 钩子<=3秒 / 时长偏差合规 / 无红线词")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
