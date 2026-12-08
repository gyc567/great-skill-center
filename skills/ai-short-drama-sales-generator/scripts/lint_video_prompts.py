#!/usr/bin/env python3
"""视频生成提示词校验器 —— 机械判定参考图绑定、时间轴、画质过渡、卡点指南。

最容易漏的一条：**参考图「挂上」不等于「模型知道它干什么」**。
所以本校验器要求：编号不但要列出来，还要在正文里被真正引用。

预期格式：

    === 第一段视频提示词（0s - 26s）===
    参考图：@图1, @图2
    【整体风格】9:16竖屏，无字幕，……
    【时间轴】
    [0-2.5s] 大远景 —— 沿用 @图2 的场景布局……

    === 剪辑卡点指南 ===
    - BGM切换点：第 34 秒
    - 画质切换点：第 34 秒
    - 转场方式：硬切

用法：
    python3 lint_video_prompts.py 视频提示词.md --assets 资产图提示词.md --duration 45
"""

import argparse
import re
import sys

SEG_RE = re.compile(r"===\s*第([一二三四五六])段视频提示词\s*[（(]\s*(\d+(?:\.\d+)?)\s*s?\s*[-~—]\s*(\d+(?:\.\d+)?)\s*s?\s*[）)]\s*===")
BRACKET_RE = re.compile(r"\[\s*(\d+(?:\.\d+)?)\s*[-~—]\s*(\d+(?:\.\d+)?)\s*s\s*\]")
REF_RE = re.compile(r"@图\s*(\d+)")
GUIDE_RE = re.compile(r"===\s*剪辑卡点指南\s*===")


def split_segments(text: str):
    """按 '=== 第N段视频提示词（a - b s）===' 切段。"""
    segs = []
    matches = list(SEG_RE.finditer(text))
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        segs.append({
            "no": m.group(1),
            "start": float(m.group(2)),
            "end": float(m.group(3)),
            "body": text[start:end],
        })
    return segs, matches


def lint(path, assets_path=None, duration=45.0, res=None):
    from lint_script import Result

    res = res or Result()
    with open(path, encoding="utf-8") as f:
        text = f.read()

    segs, _ = split_segments(text)
    res.check("V01", f"解析到 {len(segs)} 段视频提示词", len(segs) >= 2,
              "要两段：前段电影感 + 后段带货")
    if len(segs) < 2:
        return res

    # 资产图编号集合
    asset_ids = set()
    if assets_path:
        try:
            from lint_asset_prompts import parse_blocks
            with open(assets_path, encoding="utf-8") as f:
                atext = f.read()
            for title, _ in parse_blocks(atext):
                m = re.search(r"@图\s*(\d+)", title)
                if m:
                    asset_ids.add(int(m.group(1)))
            res.check("V02", f"读入资产图编号 {sorted(asset_ids)}", bool(asset_ids))
        except (OSError, ImportError) as e:
            res.check("V02", "读入资产图编号", False, str(e))

    # 每段：参考图 / 风格 / 时间轴 / 正文引用
    style_missing, ref_missing, body_ref_missing, tl_gaps = [], [], [], []
    all_refs = set()

    for s in segs:
        body = s["body"]
        head = body.split("\n")[0]
        refs = [int(x) for x in REF_RE.findall(body.split("【时间轴】")[0])]
        if not refs:
            ref_missing.append(f"第{s['no']}段没有参考图行")
        all_refs |= set(refs)

        style = ""
        m = re.search(r"【整体风格】(.*?)(?=【|$)", body, re.S)
        if m:
            style = m.group(1)
        if "9:16" not in style.replace("：", ":").replace(" ", "") and "9:16" not in body[:600]:
            style_missing.append(f"第{s['no']}段未锁 9:16 竖屏")
        if "无字幕" not in body[:800]:
            style_missing.append(f"第{s['no']}段未写 无字幕")

        # 正文是否真的引用了参考图（排除开头那一行）
        # 要求「每一个」列出的参考图都被引用 —— 只引用其中一个等于白挂另一个
        tail = body.split("【时间轴】")[-1] if "【时间轴】" in body else body
        tail_refs = {int(x) for x in REF_RE.findall(tail)}
        if refs:
            unused = sorted(set(refs) - tail_refs)
            if unused:
                body_ref_missing.append(f"第{s['no']}段的参考图 {unused} 没在正文被引用")

        # 时间轴连续性
        spans = [(float(a), float(b)) for a, b in BRACKET_RE.findall(body)]
        if not spans:
            tl_gaps.append(f"第{s['no']}段没有时间轴区间")
        else:
            if abs(spans[0][0] - s["start"]) > 0.3:
                tl_gaps.append(f"第{s['no']}段时间轴起点 {spans[0][0]}s ≠ 段起点 {s['start']}s")
            for i in range(len(spans) - 1):
                if abs(spans[i][1] - spans[i + 1][0]) > 0.3:
                    tl_gaps.append(f"第{s['no']}段 [{spans[i][1]}s] → [{spans[i+1][0]}s] 有缝")
            if abs(spans[-1][1] - s["end"]) > 0.5:
                tl_gaps.append(f"第{s['no']}段时间轴终点 {spans[-1][1]}s ≠ 段终点 {s['end']}s")

    res.check("V03", "每段都有参考图行", not ref_missing, "；".join(ref_missing))
    res.check("V04", "每段锁 9:16 竖屏 + 无字幕", not style_missing, "；".join(style_missing))
    res.check("V05", "参考图编号在正文被真正引用", not body_ref_missing,
              "；".join(body_ref_missing) + " —— 挂上不等于模型知道它干什么")
    res.check("V06", "各段时间轴无缝覆盖本段", not tl_gaps, "；".join(tl_gaps[:4]))

    # 两段之间无缝
    res.check("V07", f"两段之间无缝隙（段1 终点 {segs[0]['end']}s = 段2 起点 {segs[1]['start']}s）",
              abs(segs[0]["end"] - segs[1]["start"]) <= 0.3)

    # 总时长
    res.check("V08", f"末段终点 = 总时长 {duration}s（实际 {segs[-1]['end']}s）",
              abs(segs[-1]["end"] - duration) <= 1.0)

    # 画质过渡指令
    seg2 = segs[1]["body"]
    has_film = any(k in seg2 for k in ["胶片", "35mm", "柯达"])
    has_phone = any(k in seg2 for k in ["iPhone", "iphone", "手机直拍", "手持直拍"])
    has_cut = any(k in seg2 for k in ["不要渐变", "硬切", "一镜之内", "瞬间"])
    res.check("V09", "第二段含画质过渡指令（胶片 → iPhone 手持直拍）",
              has_film and has_phone, f"胶片={has_film} iPhone={has_phone}")
    res.check("V10", "画质过渡是硬切（写明 不要渐变/一镜之内）", has_cut,
              "不写这句，模型会给你做溶解渐变")

    # 参考图编号必须在资产图清单里
    if asset_ids:
        orphan = sorted(all_refs - asset_ids)
        res.check("V11", "引用的 @图N 都在资产图清单中", not orphan,
                  f"资产图里没有这些编号：{orphan}")

    # 剪辑卡点指南
    gm = GUIDE_RE.search(text)
    if not gm:
        res.check("V12", "存在剪辑卡点指南", False, "缺 '=== 剪辑卡点指南 ==='")
    else:
        guide = text[gm.end():]
        need = ["BGM", "画质", "转场"]
        miss = [k for k in need if k not in guide]
        res.check("V12", "卡点指南含 BGM切换点/画质切换点/转场方式", not miss,
                  f"缺：{miss}")
        secs = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*秒", guide)]
        bad = [s for s in secs if s > duration + 0.5]
        res.check("V13", f"卡点秒数在总时长内（实际 {secs}）", not bad,
                  f"越界：{bad}")

    return res


def main():
    ap = argparse.ArgumentParser(description="视频生成提示词机械校验")
    ap.add_argument("path")
    ap.add_argument("--assets", default=None, help="资产图提示词文件（校验 @图N 引用完整性）")
    ap.add_argument("--duration", type=float, default=45.0)
    args = ap.parse_args()
    try:
        res = lint(args.path, args.assets, args.duration)
    except OSError as e:
        print(f"❌ 读不到文件：{e}", file=sys.stderr)
        return 2
    return res.render(f"视频提示词校验 · {args.path}")


if __name__ == "__main__":
    sys.exit(main())
