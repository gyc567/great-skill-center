#!/usr/bin/env python3
"""资产图提示词校验器 —— 去 AI 味的主战场，机械判定。

「去 AI 味」在提示词层面就是一件事：形容词必须能换算成物理量。
所以本校验器不判断图好不好看，只判断**该写的摄影参数有没有写**。

预期格式（每个资产图一个二级标题）：

    ## @图1 主角三视图定妆照
    - 类型：基础资产图
    - 用途：0-30s 人物一致性基准
    - 中文提示词：...
    - 英文提示词：...
    - 负面提示词：...

用法：
    python3 lint_asset_prompts.py 资产图提示词.md
"""

import argparse
import re
import sys

CINEMA_PARAMS = [
    "35mm", "柯达", "胶片", "高反差", "侧逆光", "逆光", "暗部深邃", "皮肤毛孔",
    "毛孔", "汗渍", "颗粒", "高速快门", "动态模糊", "非cg", "非CG", "无磨皮",
    "手持", "跟拍",
]

IPHONE_PARAMS = [
    "iphone", "iPhone", "手机直拍", "手持直拍", "自然暖光", "日常抓拍",
    "轻微手抖", "真实环境光", "无滤镜", "生活化构图", "接地气",
]

SLOP_WORDS = ["好莱坞大片", "大片感", "大片质感", "震撼", "史诗", "电影感", "高级感", "氛围感"]

REQUIRED_FIELDS = ["类型", "用途", "中文提示词", "英文提示词", "负面提示词"]

HEAD_RE = re.compile(r"^##\s*(.+?)\s*$", re.M)


def parse_blocks(text: str):
    """按二级标题切块，返回 [(标题, 块正文)]。"""
    out = []
    matches = list(HEAD_RE.finditer(text))
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append((m.group(1), text[start:end]))
    return out


def field(block: str, name: str) -> str:
    m = re.search(rf"^\s*[-*]\s*\**{re.escape(name)}\**\s*[:：]\s*(.+?)\s*$",
                  block, re.M)
    if m:
        return m.group(1).strip()
    m = re.search(rf"^\s*\**{re.escape(name)}\**\s*[:：]\s*(.+?)\s*$", block, re.M)
    return m.group(1).strip() if m else ""


def lint(path, res=None):
    from lint_script import Result

    res = res or Result()
    with open(path, encoding="utf-8") as f:
        text = f.read()

    blocks = parse_blocks(text)
    res.check("A01", f"解析到 {len(blocks)} 个资产图", len(blocks) > 0,
              "没找到 '## @图N ...' 二级标题")

    # A02 总数 ≤5
    res.check("A02", f"资产图总数 ≤5（实际 {len(blocks)}）", len(blocks) <= 5,
              "超过 5 张就不是锚点图了 —— 删掉可复用的，只留差异化的")

    if not blocks:
        return res

    ids = []
    for title, _ in blocks:
        m = re.search(r"@图\s*(\d+)", title)
        ids.append(int(m.group(1)) if m else None)

    res.check("A03", "每张图都有 @图N 编号", all(i is not None for i in ids),
              f"缺编号的：{[t for t, i in zip([b[0] for b in blocks], ids) if i is None]}")
    if all(i is not None for i in ids):
        res.check("A04", f"编号连续 1~{len(ids)}", sorted(ids) == list(range(1, len(ids) + 1)),
                  f"实际编号：{ids}")

    kinds = []
    for title, block in blocks:
        # 只认「类型」字段，不看标题 —— 标题里带"锚点"而类型字段没写，同样算未标注
        t = field(block, "类型").lower()
        kinds.append("base" if ("基础" in t or "base" in t) else
                     ("anchor" if ("锚点" in t or "anchor" in t) else "other"))

    res.check("A05", "每张图标注了 基础/锚点 类型", "other" not in kinds,
              f"未标注的：{[b[0] for b, k in zip(blocks, kinds) if k == 'other']}")
    res.check("A06", "基础资产图 ≥1 且 关键锚点图 ≥1",
              kinds.count("base") >= 1 and kinds.count("anchor") >= 1,
              f"基础 {kinds.count('base')} 张 / 锚点 {kinds.count('anchor')} 张")

    # 字段完整性
    miss = []
    for title, block in blocks:
        for f in REQUIRED_FIELDS:
            if not field(block, f):
                miss.append(f"{title} 缺「{f}」")
    res.check("A07", "每张图含 类型/用途/中英提示词/负面提示词", not miss,
              "；".join(miss[:4]))

    # 摄影参数：只有「前段（电影段）」图受检 —— iPhone 结尾图反而不该有电影参数，
    # 那是画质反差的一部分。全都标 iPhone 来绕过检查也是漏洞，所以要求至少 1 张前段图。
    def phone_hits(block):
        body = field(block, "中文提示词") + " " + field(block, "英文提示词")
        return {p for p in IPHONE_PARAMS if p.lower() in body.lower()}

    def cinema_hits(block):
        body = field(block, "中文提示词") + " " + field(block, "英文提示词")
        return {p for p in CINEMA_PARAMS if p.lower() in body.lower()}

    cin_hits = []
    front_count = 0
    for (title, block), k in zip(blocks, kinds):
        if k == "other":
            continue
        if len(phone_hits(block)) >= 3:
            continue  # iPhone 结尾图，免检电影参数
        front_count += 1
        hits = cinema_hits(block)
        if len(hits) < 5:
            cin_hits.append(f"{title} 只命中 {len(hits)} 个摄影参数词")
    res.check("A08", "前段（电影段）资产图命中 ≥5 个摄影参数词", not cin_hits and front_count >= 1,
              "；".join(cin_hits[:3]) + " —— '大片感' 不是参数，35mm/侧逆光/毛孔/颗粒才是"
              if cin_hits else ("没有前段电影感资产图" if front_count == 0 else ""))

    # 结尾 iPhone 直拍
    iph = [title for (title, block), k in zip(blocks, kinds)
           if k != "other" and len(phone_hits(block)) >= 3]
    res.check("A09", "至少 1 张图命中 iPhone 直拍参数（≥3 个）", bool(iph),
              "结尾反差图缺失 —— 没有 iPhone 直拍就没有画质反转")

    # 禁词单独出现
    slop = []
    for title, block in blocks:
        body = field(block, "中文提示词") + " " + field(block, "英文提示词")
        hit = [w for w in SLOP_WORDS if w in body]
        if hit:
            params = {p for p in CINEMA_PARAMS if p.lower() in body.lower()}
            if len(params) < 5:
                slop.append(f"{title}: {hit}")
    res.check("A10", "无未翻译的 AI 味形容词", not slop, "；".join(slop[:3]))

    # 英文提示词应为英文为主
    non_en = []
    for title, block in blocks:
        en = field(block, "英文提示词")
        if not en:
            continue
        cjk = len(re.findall(r"[一-鿿]", en))
        if cjk > max(8, len(en) * 0.2):
            non_en.append(title)
    res.check("A11", "英文提示词是英文", not non_en, f"中文过多：{non_en[:3]}")

    return res


def main():
    ap = argparse.ArgumentParser(description="资产图提示词机械校验")
    ap.add_argument("path")
    args = ap.parse_args()
    try:
        res = lint(args.path)
    except OSError as e:
        print(f"❌ 读不到文件：{e}", file=sys.stderr)
        return 2
    return res.render(f"资产图提示词校验 · {args.path}")


if __name__ == "__main__":
    sys.exit(main())
