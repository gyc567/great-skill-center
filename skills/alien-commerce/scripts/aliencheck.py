#!/usr/bin/env python3
"""alien-commerce 外星人科普剧情带货 —— 机械校验器（零依赖，Python 3）。

用法:
    python3 scripts/aliencheck.py check-script <脚本卡.md> [--claims <事实卡.md>]
    python3 scripts/aliencheck.py check-claims <事实卡.md> [脚本卡.md]
    python3 scripts/aliencheck.py check-package <发布包目录>

校验项:
  check-script
    1. 六段齐全（选品与知识点/剧情设定/台词脚本/科普事实/分镜与提示词/红线检查）
    2. 八个节拍齐全且顺序固定（钩子→…→免责）
    3. 钩子时长 <= 3 秒
    4. 科普结论必须带非占位依据
    5. 目标时长与台词字数一致（±30%）
    6. 红线词拦截（绝对化/疗效/虚假权威/100%）
    7. 敏感品类（医疗·保健·金融·医美·贷款）必须写免责提示
    8. 红线检查段须含 AIGC 标注与素材授权声明
  check-claims
    1. 每条事实必须有 结论/依据/来源/状态
    2. 依据与来源不得是占位符
    3. 状态取值只能是 可核验 / 待核验
    4. 量化结论必须带单位
    5. 与脚本联查：脚本里的每条结论必须能在事实卡找到，
       且「待核验」结论不得进入台词脚本
  check-package
    1. 七个必备文件齐全且非空
    2. SRT 序号连续、时间轴递增、每条不超过 6 秒
    3. 字幕总时长与脚本目标时长一致（±25%）
    4. 字幕文本不得含红线词（上屏即广告法风险）
    5. 话题标签 3-8 个且以 # 开头
    6. 发布文案不超过 60 字，且含话题标签与 AIGC 标注

退出码: 0 = PASS, 1 = FAIL, 2 = 用法错误
"""

import argparse
import os
import re
import sys

# ---------------------------------------------------------------- 常量

SECTIONS = ["选品与知识点", "剧情设定", "台词脚本", "科普事实", "分镜与提示词", "红线检查"]

BEATS = ["钩子", "外星设定", "反差误解", "真相科普", "证据", "商品带出", "行动指令", "免责"]

# 命中即失败（全局，除「红线检查」段外）——这些是硬红线，任何位置出现都算违规
HARD_REDLINE = [
    "100%有效", "百分百有效", "百分之百有效", "100%治愈", "100%根治",
    "包治", "根治", "药到病除", "包治百病", "特效", "无副作用", "纯天然无害",
    "绝对安全", "绝对不会", "永久有效", "永不",
]

# 只查「台词脚本」「分镜与提示词」两段——别的地方出现可能是正常描述
SCRIPT_REDLINE = [
    "最好", "最佳", "最优", "最强", "最便宜", "最划算", "第一名", "销量第一",
    "全网第一", "全球第一", "行业第一", "第一品牌", "独家首创", "绝无仅有",
    "国家级", "世界级", "全球领先", "遥遥领先", "前所未有", "包您满意",
    "包你满意", "治愈", "治疗", "根治", "药到病除", "特效",
    "专家称", "专家表示", "专家推荐", "权威认证", "央视推荐", "国家认证",
    "clinically proven", "医生都推荐",
]

# 量化结论里允许跟���数字的单位（长的排前面）
UNITS = [
    "毫秒", "微秒", "分钟", "小时", "个月", "千瓦", "千克", "公斤", "毫升", "厘米",
    "毫米", "公里", "纳米", "微米", "赫兹", "毫安", "美元", "人民币",
    "℃", "°C", "‰", "ppm", "mAh", "GHz", "MHz", "kg", "ml", "km", "cm", "mm",
    "nm", "kW", "Hz", "TB", "GB", "MB", "kg", "mg", "µm", "mN/m", "mN",
    "kPa", "MPa", "Pa", "kcal", "kJ", "lux", "dB", "fps", "Ω", "N", "J", "Hz",
    "%", "％", "倍", "秒", "分", "天", "日", "周", "年", "克", "斤", "升",
    "米", "度", "元", "块", "人", "次", "个", "台", "件", "种", "类", "款",
    "季", "点", "亿", "万", "s", "ms", "L", "g", "W", "V", "A",
]

# 敏感品类 —— 命中就必须在「免责」节拍里给出提示
SENSITIVE_WORDS = [
    "医疗", "保健", "药", "减肥", "瘦身", "医美", "美容针", "金融", "理财",
    "投资", "股票", "基金", "贷款", "借贷", "保险", "处方", "诊断", "治疗",
]

DISCLAIMER_MARKERS = ["不构成", "非专业建议", "不代替", "仅供参考", "请咨询", "非投资建议"]

AI_MARKERS = ["AI", "AIGC", "人工智能生成", "数字人", "合成"]

PLACEHOLDERS = [
    "tbd", "todo", "待补充", "待定", "待查", "xxx", "xxx", "？？", "???",
    "……", "n/a", "na", "none", "空", "同上", "略",
]

# 台词语速（字/秒，含标点停顿）
SPEED = 4.5


# ---------------------------------------------------------------- 解析工具


def _norm(text):
    """去掉空白与常见标点，用于比较。"""
    return re.sub(r"[\s，。！？、：；,.!?;:'\"“”‘’（）()\[\]【】—\-…]+", "", text or "")


def _is_placeholder(text):
    t = (text or "").strip()
    if not t:
        return True
    low = t.lower()
    for p in PLACEHOLDERS:
        if low == p or low.startswith(p):
            return True
    return False


def split_sections(text):
    """按 `## N. 标题` 切成 {标题: 正文}。"""
    out = {}
    current = None
    buf = []
    for line in (text or "").splitlines():
        m = re.match(r"^##\s+(?:\d+[.、)]\s*)?(.+?)\s*$", line)
        if m:
            if current is not None:
                out[current] = "\n".join(buf)
            current = m.group(1).strip()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        out[current] = "\n".join(buf)
    return out


def _match_section(sections, name):
    """按名字取段，允许标题里带编号或补充说明。"""
    for key, body in sections.items():
        if key == name or key.startswith(name) or name in key:
            return body
    return None


def split_beats(body):
    """把「台词脚本」段按 `### ` 切成 [(节拍名, 正文)]，保持原顺序。"""
    beats = []
    current = None
    buf = []
    for line in (body or "").splitlines():
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m:
            if current is not None:
                beats.append((current, "\n".join(buf)))
            current = m.group(1).strip()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        beats.append((current, "\n".join(buf)))
    return beats


def _beat_name(title):
    """从 `钩子（0-3秒）` 里取出节拍名 `钩子`。"""
    t = re.sub(r"[（(【\[].*?[）)】\]]", "", title or "")
    t = re.sub(r"^[\d.、\s]+", "", t).strip()
    for b in BEATS:
        if t.startswith(b):
            return b
    return t


def _field(body, name):
    """取 `名称：值` 形式的字段值（取第一处）。"""
    m = re.search(r"^\s*[-\*\+]?\s*%s\s*[:：]\s*(.*)$" % re.escape(name), body or "", re.M)
    return m.group(1).strip() if m else ""


def _fields(body, name):
    """取所有 `名称：值` 字段值。"""
    out = []
    for m in re.finditer(r"^\s*[-\*\+]?\s*%s\s*[:：]\s*(.*)$" % re.escape(name), body or "", re.M):
        out.append(m.group(1).strip())
    return out


def _has(text, markers):
    low = (text or "")
    return any(m in low for m in markers)


# ---------------------------------------------------------------- check-script


def check_script(text, claims_text=None):
    """校验一张带货脚本卡，返回 (errors, warnings)。"""
    errors = []
    warnings = []
    sections = split_sections(text)

    # 1) 六段齐全
    for name in SECTIONS:
        if _match_section(sections, name) is None:
            errors.append("缺少段落「%s」" % name)

    script_body = _match_section(sections, "台词脚本")
    story_body = _match_section(sections, "剧情设定")
    pick_body = _match_section(sections, "选品与知识点")
    storyboard_body = _match_section(sections, "分镜与提示词")
    redline_body = _match_section(sections, "红线检查") or ""

    beats = split_beats(script_body or "")
    named = [(_beat_name(t), b, t) for t, b in beats]

    # 2) 八个节拍齐全且顺序固定
    seen = [n for n, _, _ in named]
    for b in BEATS:
        if b not in seen:
            errors.append("缺少节拍「%s」" % b)
    positions = [seen.index(b) for b in BEATS if b in seen]
    if len(positions) == len(BEATS) and positions != sorted(positions):
        errors.append("节拍顺序不对：必须按「%s」的先后出现" % " → ".join(BEATS))
    if len(set(seen)) != len(seen):
        errors.append("节拍重复：%s" % "、".join(sorted({n for n in seen if seen.count(n) > 1})))

    # 3) 钩子 <= 3 秒
    for name, body, orig in named:
        if name != "钩子":
            continue
        secs = [int(x) for x in re.findall(r"(\d+)\s*秒", orig)]
        if not secs:
            errors.append("钩子节拍必须标注秒数，例如「钩子（0-3秒）」")
        elif max(secs) > 3:
            errors.append("钩子必须在前 3 秒内讲完，标注的秒数最大是 %d" % max(secs))
        hook_chars = sum(len(_norm(t)) for t in _fields(body, "台词"))
        if hook_chars > 3 * SPEED:
            errors.append(
                "钩子台词 %d 字，前 3 秒最多约 %d 字（按 %g 字/秒）" % (hook_chars, int(3 * SPEED), SPEED)
            )

    # 4) 真相科普必须有结论与依据
    truth = ""
    for name, body, _ in named:
        if name == "真相科普":
            truth = body
    conclusions = _fields(truth, "结论")
    if not conclusions:
        errors.append("「真相科普」节拍必须写「结论：」")
    else:
        for c in conclusions:
            if _is_placeholder(c):
                errors.append("结论是占位符：%s" % c)
    reasons = _fields(truth, "依据")
    if not reasons:
        errors.append("「真相科普」节拍必须写「依据：」，科普不能只有结论")
    else:
        for r in reasons:
            if _is_placeholder(r):
                errors.append("依据是占位符：%s —— 科普结论必须能追溯到依据" % r)

    # 5) 目标时长 vs 台词字数
    target = _field(pick_body or "", "目标时长")
    if target:
        m = re.search(r"(\d+(?:\.\d+)?)\s*秒", target)
        if not m:
            errors.append("「目标时长」写法不对：%s（应形如「目标时长：40秒」）" % target)
        else:
            want = float(m.group(1))
            chars = 0
            for _, body, _ in named:
                for line in _fields(body, "台词"):
                    chars += len(_norm(line))
            if chars == 0:
                errors.append("「台词脚本」里没有任何「台词：」行")
            else:
                est = chars / SPEED
                if not (want * 0.7 <= est <= want * 1.3):
                    errors.append(
                        "台词时长与目标不符：目标 %.0f 秒，按 %d 字估算约 %.0f 秒（允许 ±30%%）"
                        % (want, chars, est)
                    )
    else:
        warnings.append("没有写「目标时长」，无法核对时长")

    # 6) 红线词
    checked = "\n".join([script_body or "", storyboard_body or ""])
    for w in HARD_REDLINE:
        if w in (text or "") and w not in redline_body:
            errors.append("命中硬红线词「%s」" % w)
    for w in SCRIPT_REDLINE:
        if w in checked:
            errors.append("台词/分镜命中红线词「%s」" % w)

    # 7) 敏感品类必须有免责
    product = _field(pick_body or "", "商品")
    hit = [s for s in SENSITIVE_WORDS if s in (product or "") or s in (story_body or "")]
    disclaimer = ""
    for name, body, _ in named:
        if name == "免责":
            disclaimer = body
    if hit and not _has(disclaimer, DISCLAIMER_MARKERS):
        errors.append(
            "商品/剧情涉及敏感品类（%s），「免责」节拍必须写明「%s」等提示"
            % ("、".join(hit[:3]), "/".join(DISCLAIMER_MARKERS[:3]))
        )

    # 8) 红线检查段：AIGC 标注 + 素材授权
    if not _has(redline_body, AI_MARKERS):
        errors.append("「红线检查」段必须写明 AI/AIGC 标注")
    if not _has(redline_body, ["授权", "版权", "自有素材", "无侵权"]):
        errors.append("「红线检查」段必须写明素材授权/版权声明")

    # 联查事实卡
    if claims_text is not None:
        errors.extend(_cross_check_claims(named, claims_text))

    return errors, warnings


def _cross_check_claims(named, claims_text):
    """脚本里的每条结论都必须逐字来自事实卡；待核验结论不得进脚本。

    named: [(节拍名, 正文, 原标题)]
    """
    errors = []
    entries = parse_claims(claims_text)
    script_conclusions = []
    for item in named:
        name, body = item[0], item[1]
        if name == "真相科普":
            script_conclusions.extend(_fields(body, "结论"))

    for c in script_conclusions:
        if _is_placeholder(c):
            continue
        key = _norm(c)
        match = None
        for entry in entries:
            card = _norm(entry["结论"])
            if key and (key == card or key in card):
                match = entry
                break
        if match is None:
            errors.append(
                "结论「%s」在科普事实卡里找不到出处——脚本里的结论必须逐字来自事实卡" % c[:30]
            )
        elif match["状态"] == "待核验":
            errors.append("结论「%s」状态是「待核验」，不能进入台词脚本" % c[:30])
    return errors


# ---------------------------------------------------------------- check-claims


def parse_claims(text):
    """解析事实卡：每个 `- 结论：...` 起始的条目，其下缩进行为字段。"""
    entries = []
    current = None
    for line in (text or "").splitlines():
        if re.match(r"^\s*[-*+]\s*结论\s*[:：]", line):
            current = {"结论": "", "依据": "", "来源": "", "状态": ""}
            entries.append(current)
            current["结论"] = re.sub(r"^\s*[-*+]\s*结论\s*[:：]\s*", "", line).strip()
            continue
        if current is None:
            continue
        m = re.match(r"^\s+[-*+]?\s*(结论|依据|来源|状态)\s*[:：]\s*(.*)$", line)
        if m:
            current[m.group(1)] = m.group(2).strip()
            continue
        if re.match(r"^\s*[-*+]\s*\S", line):
            current = None
    return entries


def check_claims(text, script_text=None):
    errors = []
    warnings = []
    entries = parse_claims(text)
    if not entries:
        errors.append("事实卡里没有任何事实条目（每条以「- 结论：」开头）")
        return errors, warnings

    for i, e in enumerate(entries, 1):
        for name in ("结论", "依据", "来源", "状态"):
            if not e.get(name):
                errors.append("第 %d 条事实缺「%s」" % (i, name))
        if _is_placeholder(e.get("结论", "")):
            errors.append("第 %d 条结论是占位符" % i)
        if e.get("依据") and _is_placeholder(e["依据"]):
            errors.append("第 %d 条依据是占位符 —— 科普结论必须能追溯到依据" % i)
        if e.get("来源") and _is_placeholder(e["来源"]):
            errors.append("第 %d 条来源是占位符" % i)
        if e.get("状态") and e["状态"] not in ("可核验", "待核验"):
            errors.append("第 %d 条状态只能是「可核验」或「待核验」，实际是「%s」" % (i, e["状态"]))
        # 量化结论必须带单位
        for num in re.finditer(r"\d+(?:\.\d+)?", e.get("结论", "")):
            before = e["结论"][num.start() - 1] if num.start() else ""
            if before.isascii() and before.isalnum():
                continue  # 型号/版本号，如 iPhone 15
            if before == "第":
                continue
            after = e["结论"][num.end():]
            # 区间写法「110-120 度」：跳过区间后半再找单位
            span = re.match(r"\s*[-–—~～至到]\s*\d+(?:\.\d+)?\s*", after)
            if span:
                after = after[span.end():]
            after = after.lstrip()
            if not any(after.startswith(u) for u in UNITS):
                errors.append(
                    "第 %d 条结论的数字「%s」没有单位，科普结论必须带量纲（例：3 分钟 / 25%%）"
                    % (i, num.group(0))
                )
        for w in HARD_REDLINE:
            if w in e.get("结论", ""):
                errors.append("第 %d 条结论命中硬红线词「%s」" % (i, w))

    if script_text is not None:
        beats = split_beats(_match_section(split_sections(script_text), "台词脚本") or "")
        errors.extend(_cross_check_claims(
            [(_beat_name(t), b, t) for t, b in beats], script_text))
    return errors, warnings


# ---------------------------------------------------------------- check-package

PACKAGE_FILES = ["script.md", "claims.md", "subtitle.srt", "video.mp4",
                 "cover.jpg", "copy.md", "tags.txt"]

TIME_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})"
)


def _srt_seconds(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000.0


def parse_srt(text):
    """解析 SRT，返回 [(序号, 起, 止, 文本)]；解析失败返回 None。"""
    cues = []
    blocks = re.split(r"\n\s*\n", (text or "").strip())
    for block in blocks:
        lines = [ln for ln in block.splitlines() if ln.strip() != ""]
        if len(lines) < 2:
            continue
        idx_line = lines[0].strip()
        if not idx_line.isdigit():
            return None
        m = TIME_RE.search(lines[1])
        if not m:
            return None
        g = [int(x) for x in m.groups()]
        start = _srt_seconds(g[0], g[1], g[2], str(g[3]))
        end = _srt_seconds(g[4], g[5], g[6], str(g[7]))
        cues.append((int(idx_line), start, end, "\n".join(lines[2:])))
    return cues


def check_package(directory):
    errors = []
    warnings = []
    if not os.path.isdir(directory):
        return ["发布包目录不存在：%s" % directory], warnings

    for name in PACKAGE_FILES:
        p = os.path.join(directory, name)
        if not os.path.isfile(p):
            errors.append("发布包缺少 %s" % name)
        elif os.path.getsize(p) == 0:
            errors.append("发布包里的 %s 是空文件" % name)

    def read(name):
        p = os.path.join(directory, name)
        if not os.path.isfile(p):
            return None
        try:
            with open(p, encoding="utf-8") as handle:
                return handle.read()
        except (OSError, UnicodeDecodeError):
            return None

    script_text = read("script.md")
    target = 0.0
    if script_text is not None:
        pick = _match_section(split_sections(script_text), "选品与知识点") or ""
        m = re.search(r"(\d+(?:\.\d+)?)\s*秒", _field(pick, "目标时长"))
        if m:
            target = float(m.group(1))
        else:
            errors.append("script.md 里读不到「目标时长」")

    # SRT
    srt_text = read("subtitle.srt")
    if srt_text is not None:
        cues = parse_srt(srt_text)
        if cues is None:
            errors.append("subtitle.srt 格式不对：序号必须是数字，时间轴形如 00:00:00,000 --> 00:00:03,500")
        else:
            if len(cues) < 8:
                errors.append("subtitle.srt 只有 %d 条字幕，脚本有 8 个节拍，至少 8 条" % len(cues))
            for i, (idx, start, end, body) in enumerate(cues):
                if i == 0 and idx != 1:
                    errors.append("subtitle.srt 序号必须从 1 开始")
                if i > 0 and idx != cues[i - 1][0] + 1:
                    errors.append("subtitle.srt 序号不连续：第 %d 条是 %d" % (i + 1, idx))
                if end <= start:
                    errors.append("subtitle.srt 第 %d 条时间轴倒退或为零长" % idx)
                if end - start > 6:
                    errors.append("subtitle.srt 第 %d 条时长 %.1f 秒，单条字幕不要超过 6 秒" % (idx, end - start))
            if target:
                total = cues[-1][2] - cues[0][1]
                if not (target * 0.75 <= total <= target * 1.25):
                    errors.append(
                        "字幕总时长 %.1f 秒与目标 %.0f 秒不一致（允许 ±25%%）" % (total, target)
                    )
            for idx, _, _, body in cues:
                for w in HARD_REDLINE:
                    if w in body:
                        errors.append("字幕第 %d 条命中硬红线词「%s」" % (idx, w))
                for w in SCRIPT_REDLINE:
                    if w in body:
                        errors.append("字幕第 %d 条命中红线词「%s」" % (idx, w))

    # 话题标签
    tags_text = read("tags.txt")
    if tags_text is not None:
        tags = [t.strip() for t in tags_text.splitlines() if t.strip()]
        if not (3 <= len(tags) <= 8):
            errors.append("话题标签 %d 个，应为 3-8 个" % len(tags))
        for t in tags:
            if not t.startswith("#"):
                errors.append("话题标签「%s」必须以 # 开头" % t)

    # 发布文案
    copy_text = read("copy.md")
    if copy_text is not None:
        plain = re.sub(r"\s+", "", copy_text)
        if len(plain) > 60:
            errors.append("发布文案 %d 字，超过 60 字上限" % len(plain))
        if "#" not in copy_text:
            errors.append("发布文案必须带话题标签")
        if not _has(copy_text, AI_MARKERS):
            errors.append("发布文案必须带 AI/AIGC 标注")

    return errors, warnings


# ---------------------------------------------------------------- CLI


def _read(path):
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main(argv):
    parser = argparse.ArgumentParser(description="外星人科普剧情带货 机械校验器")
    sub = parser.add_subparsers(dest="cmd")

    p_script = sub.add_parser("check-script", help="校验脚本卡")
    p_script.add_argument("file")
    p_script.add_argument("--claims", default=None, help="同时联查科普事实卡")

    p_claims = sub.add_parser("check-claims", help="校验科普事实卡")
    p_claims.add_argument("file")
    p_claims.add_argument("script", nargs="?", default=None, help="同时联查脚本卡")

    p_pkg = sub.add_parser("check-package", help="校验发布包目录")
    p_pkg.add_argument("directory")

    args = parser.parse_args(argv[1:])
    if not args.cmd:
        parser.print_help()
        return 2

    if args.cmd == "check-script":
        text = _read(args.file)
        if text is None:
            print("FAIL 找不到文件：%s" % args.file)
            return 2
        claims = _read(args.claims) if args.claims else None
        if args.claims and claims is None:
            print("FAIL 找不到事实卡：%s" % args.claims)
            return 2
        errors, warnings = check_script(text, claims)
    elif args.cmd == "check-claims":
        text = _read(args.file)
        if text is None:
            print("FAIL 找不到文件：%s" % args.file)
            return 2
        script = _read(args.script) if args.script else None
        if args.script and script is None:
            print("FAIL 找不到脚本卡：%s" % args.script)
            return 2
        errors, warnings = check_claims(text, script)
    else:
        errors, warnings = check_package(args.directory)

    for w in warnings:
        print("WARN  %s" % w)
    if errors:
        print("FAIL  %d 个问题：" % len(errors))
        for e in errors:
            print("  - %s" % e)
        return 1
    print("PASS  %s" % args.cmd)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
