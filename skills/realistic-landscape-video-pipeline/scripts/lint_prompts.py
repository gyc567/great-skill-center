#!/usr/bin/env python3
"""提示词结构校验器 —— 机械判定，不依赖人眼。

三种模式：
    master  母图提示词（Step 1）
    dup     双联图提示词（Step 2）
    shots   6 段视频提示词（Step 3）

为什么要有这个：提示词里最常见的静默故障是「模板没替换」和「少写一块结构」。
前者不会报错，只会出一张不对的图；后者模型会自己脑补补上，成片就废了。

用法：
    python3 lint_prompts.py master --file prompts/00_master.txt \
        --location "Lauterbrunnen, Switzerland" \
        --time "6:48 AM" \
        --palette "湿绿,板岩灰,深褐老木,冷白晨雾" \
        --imperfections "muddy puddles,uneven fence posts"

    python3 lint_prompts.py dup --file prompts/dup.txt --expect 3
    python3 lint_prompts.py shots --file prompts/shots.txt --expect 6
"""

import argparse
import re
import sys

import config

PLACEHOLDER = re.compile(r"\{[a-z_][a-z_0-9]*\}")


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


def split_shots(text):
    """按 '## SHOT N' 切段，返回 [(编号, 正文)]。"""
    return [b for b in split_blocks(text) if re.match(r"SHOT\s*\d+", b[0], re.I)]


def split_blocks(text):
    """按任意 '## 标题' 切块，返回 [(标题, 正文)]。"""
    out = []
    parts = re.split(r"^##\s*(.+?)\s*$", text, flags=re.M)
    # parts = [pre, name1, body1, name2, body2, ...]
    for i in range(1, len(parts) - 1, 2):
        out.append((parts[i].strip(), parts[i + 1].strip()))
    return out


def as_list(value):
    """参数既接受列表也接受逗号分隔字符串，统一成列表。"""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    return [p.strip() for p in re.split(r"[,，、]", value) if p.strip()]


def check_placeholders(text, res, code):
    ph = PLACEHOLDER.findall(text)
    res.check(code, "无未替换占位符", not ph,
              f"还是模板状态：{sorted(set(ph))}" if ph else "")


def lint_master(text, args, res):
    res.check("M01", f"含母图尺寸 {config.size_str(config.MASTER_SIZE)}",
              config.size_str(config.MASTER_SIZE) in text.replace("×", "x")
              or config.size_str(config.MASTER_SIZE) in text,
              "母图必须写明输出尺寸，否则模型按自己的来")
    res.check("M02", "含 9:16 竖屏声明", "9:16" in text)
    res.check("M03", "含手机拍摄质感（smartphone / handheld）",
              bool(re.search(r"smartphone|handheld", text, re.I)))
    miss_ex = [e for e in config.MASTER_EXCLUDES if e.lower() not in text.lower()]
    res.check("M04", "含去 AI 味排除项", not miss_ex, f"缺：{miss_ex}")
    check_placeholders(text, res, "M05")

    # 输入参数必须真的落地（这是本模式最有价值的检查）
    if args.location:
        res.check("M06", f"地点「{args.location}」已写入提示词",
                  args.location.lower() in text.lower())
    if args.time:
        res.check("M07", f"时刻「{args.time}」已写入提示词",
                  args.time.lower() in text.lower())
        res.check("M08", "时刻精确到 AM/PM",
                  bool(re.search(r"\d{1,2}:\d{2}\s*(AM|PM)", text, re.I)),
                  "时刻写模糊，后面的光位就没法锚")
    if args.palette:
        palette = as_list(args.palette)
        miss = [p for p in palette if p.lower() not in text.lower()]
        res.check("M09", f"色盘 {len(palette)} 色全部写入", not miss,
                  f"漏：{miss}")
    if args.imperfections:
        imperf = as_list(args.imperfections)
        miss = [p for p in imperf if p.lower() not in text.lower()]
        res.check("M10", f"瑕疵描述 {len(imperf)} 条全部写入", not miss,
                  f"漏：{miss}")
    return res


def lint_dup(text, args, res):
    blocks = split_blocks(text)
    if args.expect:
        res.check("D01", f"双联提示词 {args.expect} 组（实际 {len(blocks)}）",
                  len(blocks) == args.expect,
                  "组数不对 —— 3 组双联才能出 6 张首帧")
    res.check("D02", f"含母图锚定句", config.DUP_ANCHOR in text)
    res.check("D03", "含双联构图句（side by side）", config.DUP_PAIR in text)
    res.check("D04", "含无边框无中缝句", config.DUP_NOBORDER in text)
    res.check("D05", "含左右各成独立构图句", config.DUP_STANDALONE in text)
    check_placeholders(text, res, "D06")
    return res


def lint_shots(text, args, res):
    blocks = split_shots(text)
    res.check("S01", f"解析到视频提示词段（实际 {len(blocks)}）", bool(blocks),
              "没有 '## SHOT N' 标题")
    if not blocks:
        return res
    if args.expect:
        res.check("S02", f"视频提示词 {args.expect} 段（实际 {len(blocks)}）",
                  len(blocks) == args.expect)

    for idx, (name, body) in enumerate(blocks, 1):
        prefix = f"S{idx:02d}"
        num_match = re.search(r"(\d+)", name)
        n = int(num_match.group(1)) if num_match else idx
        anchor = f"{config.ANCHOR_PREFIX} {n}"
        res.check(f"{prefix}a", f"首帧硬锚定（{anchor}）", anchor in body,
                  "首帧不锚定 = 视频和首帧对不上")
        res.check(f"{prefix}b", "含 CAMERA & PHYSICS LOCK 块",
                  config.PHYSICS_LOCK in body)
        res.check(f"{prefix}c", "含纯原生声场句", config.AMBIENT_SOUND in body)
        res.check(f"{prefix}d", "含黑名单句", config.BLACKLIST in body)
        res.check(f"{prefix}e", "含 9:16 竖屏声明", config.ASPECT in body)

        # 原生声场必须是三层：至少 3 个声源
        seg = body.split(config.AMBIENT_SOUND)[-1] if config.AMBIENT_SOUND in body else ""
        seg = seg.split(".")[0]
        sources = [s.strip() for s in re.split(r",\s*|\s+and\s+", seg) if s.strip()]
        res.check(f"{prefix}f", f"原生声场 ≥3 个声源（实际 {len(sources)}）",
                  len(sources) >= 3, "三层结构：底噪 + 环境运动 + 事件声")

    check_placeholders(text, res, "S03")
    return res


def main():
    ap = argparse.ArgumentParser(description="风景片提示词结构校验")
    ap.add_argument("mode", choices=["master", "dup", "shots"])
    ap.add_argument("--file", required=True)
    ap.add_argument("--expect", type=int, default=None)
    ap.add_argument("--location", default=None)
    ap.add_argument("--time", default=None)
    ap.add_argument("--palette", default=None, help="逗号分隔")
    ap.add_argument("--imperfections", default=None, help="逗号分隔")
    args = ap.parse_args()

    try:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print(f"❌ 读不到文件：{e}", file=sys.stderr)
        return 2

    res = Result()
    if args.mode == "master":
        lint_master(text, args, res)
    elif args.mode == "dup":
        lint_dup(text, args, res)
    else:
        lint_shots(text, args, res)
    return res.render(f"提示词校验 · {args.mode} · {args.file}")


if __name__ == "__main__":
    sys.exit(main())
