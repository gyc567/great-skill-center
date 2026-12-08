#!/usr/bin/env python3
"""分镜表校验器 —— 机械判定时间轴、景别、衔接点、带货转场点。

分镜表最容易出的三类错，全部可机械判定：
    1. 时间轴有缝 / 重叠 / 末行对不上总时长
    2. 景别不交替（连续三镜同景别 = 没有节奏）
    3. 两段衔接点或带货转场点没标 / 标错位置

用法：
    python3 lint_storyboard.py 分镜.md --duration 45
    python3 lint_storyboard.py 分镜.md --duration 45 --split-at 26 --strict
"""

import argparse
import re
import sys

TIME_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[-~—]\s*(\d+(?:\.\d+)?)\s*s?")

# 景别归类
WIDE = ["大远景", "远景", "大广角", "广角全景", "航拍", "全景"]
CLOSE = ["极近景", "微距", "特写", "近景", "中近景"]
POV = ["pov", "POV", "第一视角", "主观视角", "第一人称"]

REQUIRED_HEADERS = ["时间段", "景别", "画面动作", "运镜"]


def classify_shot(shot: str) -> str:
    s = shot.strip()
    if any(k in s for k in POV):
        return "pov"
    if any(k in s for k in CLOSE):
        return "close"
    if any(k in s for k in WIDE):
        return "wide"
    return "other"


def parse_table(text: str):
    """返回 (headers, rows)。rows 为 list[list[str]]。"""
    lines = [l.rstrip() for l in text.splitlines()]
    table_lines = [l for l in lines if l.strip().startswith("|")]
    if not table_lines:
        return None, []
    header_cells = [c.strip() for c in table_lines[0].strip().strip("|").split("|")]
    rows = []
    for l in table_lines[1:]:
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if not cells or all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) < len(header_cells):
            cells += [""] * (len(header_cells) - len(cells))
        rows.append(cells[:len(header_cells)])
    return header_cells, rows


def col_index(headers, keyword):
    for i, h in enumerate(headers):
        if keyword in h:
            return i
    return None


def lint(path, duration=45.0, split_at=None, res=None):
    from lint_script import Result  # 复用结果渲染器

    res = res or Result()
    with open(path, encoding="utf-8") as f:
        text = f.read()

    headers, rows = parse_table(text)
    if not headers:
        res.check("B01", "存在分镜表格", False, "没找到 markdown 表格")
        return res

    res.check("B01", f"存在分镜表格（{len(rows)} 行）", True)

    # B02 表头
    missing = [h for h in REQUIRED_HEADERS if col_index(headers, h) is None]
    res.check("B02", "表头含 时间段/景别/画面动作/运镜", not missing,
              f"缺列：{missing}" if missing else "")

    i_time = col_index(headers, "时间")
    i_shot = col_index(headers, "景别")
    i_act = col_index(headers, "动作") if col_index(headers, "动作") is not None else col_index(headers, "画面")
    i_cam = col_index(headers, "运镜")
    i_note = col_index(headers, "备注")
    i_text = col_index(headers, "文案") if col_index(headers, "文案") is not None else col_index(headers, "音频")

    if None in (i_time, i_shot, i_act, i_cam):
        res.check("B03", "必需列可定位", False, "表头缺关键列，后续检查跳过")
        return res

    # B04 时间轴解析
    spans = []
    bad_rows = []
    for n, r in enumerate(rows, 1):
        m = TIME_RE.search(r[i_time])
        if not m:
            bad_rows.append(n)
            continue
        spans.append((n, float(m.group(1)), float(m.group(2)), r))
    res.check("B04", f"每行时间区间可解析（{len(spans)}/{len(rows)} 行）",
              not bad_rows, f"这些行的时间格式看不懂：第 {bad_rows[:5]} 行" if bad_rows else "")
    if not spans:
        return res

    # B05 连续无缝
    gaps = []
    prev_end = None
    for n, s, e, r in spans:
        if prev_end is not None and abs(s - prev_end) > 0.26:
            gaps.append(f"第{n}行起点{s}s ≠ 上行终点{prev_end}s")
        if e <= s:
            gaps.append(f"第{n}行终点不晚于起点")
        prev_end = e
    res.check("B05", "时间轴连续、无缝无重叠", not gaps, "；".join(gaps[:4]))

    # B06 总时长
    total = spans[-1][2]
    res.check("B06", f"末行终点 = 总时长 {duration}s（实际 {total}s）",
              abs(total - duration) <= 1.0,
              f"差 {abs(total - duration):.1f}s —— 以音频实测时长为准改分镜表")

    # B07 首行从 0 开始
    res.check("B07", f"首行从 0s 开始（实际 {spans[0][1]}s）", abs(spans[0][1]) <= 0.26)

    # B08 切镜频率
    durs = [e - s for _, s, e, _ in spans]
    avg = sum(durs) / len(durs) if durs else 0
    res.check("B08", f"平均切镜 1.5~2.5s（实际 {avg:.2f}s）", 1.4 <= avg <= 2.6,
              "太慢就没法在 45 秒里塞进高能节奏")
    too_long = [(n, round(e - s, 2)) for n, s, e, _ in spans if e - s > 3.5]
    res.check("B09", "无超过 3.5s 的镜头", not too_long, f"过长镜头：{too_long[:4]}")

    # B10 景别交替 + 多样性
    kinds = [classify_shot(r[i_shot]) for _, _, _, r in spans]
    kinds = [k for k in kinds if k != "other"]
    distinct = len(set(kinds))
    res.check("B10", f"景别 ≥3 类（实际 {distinct}）", distinct >= 3,
              "远景/特写/POV 至少各出现一次")
    same3 = []
    for i in range(len(kinds) - 2):
        if kinds[i] == kinds[i + 1] == kinds[i + 2] and kinds[i] != "other":
            same3.append(spans[i][0])
    res.check("B11", "无连续三镜同景别", not same3, f"第 {same3[:5]} 行附近")

    # B12 动作/运镜/文案 非空
    empties = []
    for n, s, e, r in spans:
        if not r[i_act].strip():
            empties.append(f"第{n}行无画面动作")
        if not r[i_cam].strip():
            empties.append(f"第{n}行无运镜")
        if i_text is not None and not r[i_text].strip():
            empties.append(f"第{n}行无音频文案（先声后画：每行都要对得上音频）")
    res.check("B12", "每行 画面动作/运镜/音频文案 非空", not empties,
              "；".join(empties[:4]))

    # B13 两段衔接点
    join_idx = None
    for n, s, e, r in spans:
        note = r[i_note].lower() if i_note is not None else ""
        if "衔接" in note or "衔接点" in r[i_shot]:
            join_idx = n
            break
    if join_idx is None:
        res.check("B13", "标出两段视频衔接点", False, "备注里没写「衔接点」")
    else:
        idx = next(k for k, sp in enumerate(spans) if sp[0] == join_idx)
        before = classify_shot(spans[idx][3][i_shot])
        after = classify_shot(spans[idx + 1][3][i_shot]) if idx + 1 < len(spans) else "none"
        res.check("B13", "衔接点前 = 极近景特写，后 = 大广角全景",
                  before == "close" and after == "wide",
                  f"衔接点行景别={before}，下一行={after}（要 close → wide）")

    # B14 带货转场点
    sell_idx = None
    for n, s, e, r in spans:
        note = (r[i_note] if i_note is not None else "") + r[i_shot]
        if "带货" in note or "画质切换" in note or "转场点" in note:
            sell_idx = (n, s)
            break
    if sell_idx is None:
        res.check("B14", "标出带货转场点", False, "没找到「带货转场点」标注")
    else:
        n, s = sell_idx
        pct = s / duration * 100 if duration else 0
        res.check("B14", f"带货转场点在总时长 70%~80%（实际 {pct:.0f}%）",
                  70 <= pct <= 80, f"第 {n}行 {s}s，偏离 75% 太多")

    # B15 分段点（可选）
    if split_at is not None:
        ok = any(abs(s - split_at) <= 1.0 for _, s, _, _ in spans)
        res.check("B15", f"存在落在 {split_at}s 附近的分段起点", ok,
                  "两段视频的起点对不上剪辑点")

    return res


def main():
    ap = argparse.ArgumentParser(description="分镜表机械校验")
    ap.add_argument("path")
    ap.add_argument("--duration", type=float, default=45.0)
    ap.add_argument("--split-at", type=float, default=None, help="两段视频的分界秒数")
    args = ap.parse_args()

    try:
        res = lint(args.path, args.duration, args.split_at)
    except OSError as e:
        print(f"❌ 读不到文件：{e}", file=sys.stderr)
        return 2
    return res.render(f"分镜表校验 · {args.path}")


if __name__ == "__main__":
    sys.exit(main())
