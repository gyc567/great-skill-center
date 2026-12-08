#!/usr/bin/env python3
"""一键跑全部校验器 —— 五步产物交付前的总闸门。

用法：
    python3 lint_all.py 文案.txt 分镜.md 资产图提示词.md 视频提示词.md --duration 45

退出码：0 = 全部通过；1 = 有 FAIL；2 = 参数/文件问题。
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lint_script import lint as lint_script_text, Result  # noqa: E402
import lint_storyboard  # noqa: E402
import lint_asset_prompts  # noqa: E402
import lint_video_prompts  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="AI 短剧带货五步产物总校验")
    ap.add_argument("script", help="解说文案")
    ap.add_argument("storyboard", help="分镜表")
    ap.add_argument("assets", help="资产图提示词")
    ap.add_argument("video", help="视频生成提示词")
    ap.add_argument("--duration", type=float, default=45.0)
    ap.add_argument("--product-name", default=None)
    ap.add_argument("--selling-points", default="")
    ap.add_argument("--reversal-prop", default=None)
    ap.add_argument("--split-at", type=float, default=None)
    args = ap.parse_args()

    for p in (args.script, args.storyboard, args.assets, args.video):
        if not os.path.isfile(p):
            print(f"❌ 文件不存在：{p}", file=sys.stderr)
            return 2

    sp = [s for s in re.split(r"[,，、]", args.selling_points) if s.strip()]
    total_failed = 0

    print("① 解说文案")
    print("=" * 68)
    with open(args.script, encoding="utf-8") as f:
        text = f.read()
    r1 = lint_script_text(text, args.product_name, sp, args.duration, args.reversal_prop)
    r1.render("解说文案校验")
    total_failed += r1.failed
    print()

    print("② 分镜表")
    print("=" * 68)
    r2 = lint_storyboard.lint(args.storyboard, args.duration, args.split_at)
    r2.render("分镜表校验")
    total_failed += r2.failed
    print()

    print("③ 资产图提示词")
    print("=" * 68)
    r3 = lint_asset_prompts.lint(args.assets)
    r3.render("资产图提示词校验")
    total_failed += r3.failed
    print()

    print("④ 视频生成提示词")
    print("=" * 68)
    r4 = lint_video_prompts.lint(args.video, args.assets, args.duration)
    r4.render("视频生成提示词校验")
    total_failed += r4.failed
    print()

    print("=" * 68)
    if total_failed:
        print(f"❌ 共 {total_failed} 条未通过 —— 不要进 Step 2（生成配音/出图/出视频）")
        return 1
    print("✅ 五步产物全部通过 —— 可以进生成环节")
    return 0


if __name__ == "__main__":
    sys.exit(main())
