#!/usr/bin/env python3
"""TK 跨境选品雷达机械校验器（零依赖，Python 3）。

用法:
    python3 picker.py rank T0.json T1.json [--now ISO8601]
    python3 picker.py check-product PRODUCT.json [--min-margin 0.35]
    python3 picker.py check-list LIST.md

子命令说明:
  rank          T0/T1 双快照算 Δviews/h，输出增速榜 vs 总量榜，
                并标出饱和预警（供给远多于出爆款的账号数）。
  check-product 单品准入闸门：毛利 / 品类资质 / 知识产权 / 需求真实性，
                不合格退出码 1，硬拦项逐条写明原因。
  check-list    每日交付清单结构校验：五段齐全 + 每个入选品都带完整证据。

退出码: 0 = PASS, 1 = FAIL, 2 = 用法错误
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone

# ---- 阈值（可用命令行覆盖）----
DEFAULT_MIN_MARGIN = 0.35      # 毛利率下限
DEFAULT_MIN_CREATORS = 2       # 至少几个独立带货账号（不能只有一个账号在喊）
DEFAULT_SATURATION_RATIO = 30  # 竞争视频数 / 爆款账号数 超过即红海预警
DEFAULT_STALE_HOURS = 72       # 快照发布时间超过 72 小时不新鲜

# ---- 需资质的受限品类（跨境平台审核雷区）----
RESTRICTED_CATEGORIES = {
    "3C": ("3c", "electronics", "charger", "earbuds", "powerbank",
           "power bank", "充电", "耳机", "充电宝", "数据线", "手机壳"),
    "美妆": ("beauty", "skincare", "makeup", "美妆", "护肤", "彩妆",
             "面膜", "口红", "精华"),
    "医疗": ("medical", "health device", "医疗器械", "处方", "理疗", "矫正器"),
    "食品保健": ("supplement", "食品", "保健", "减肥", "代餐", "口服", "维生素"),
    "母婴": ("baby", "母婴", "婴儿", "童装", "玩具"),
    "宠物": ("pet", "宠物", "猫", "狗"),
}

# ---- 常见知识产权品牌词（出现在标题里即硬拦）----
IP_BRANDS = [
    "nike", "adidas", "disney", "hello kitty", "sanrio", "lululemon",
    "gucci", "lv", "chanel", "hermes", "coach", "supreme",
    "pokemon", "pokémon", "mario", "minion", "snoopy", "kaws",
    "星巴克", "星巴克", "迪士尼", "三丽鸥", "库洛艾", "泡泡玛特",
    "labubu", "lego", "乐高",
]

# ---- 明显的虚假宣传词（标题里出现即降权）----
SPAM_WORDS = ["best", "no.1", "number one", "#1", "100%", "guaranteed",
              "第一名", "最好", "第一", "永久", "治愈", "包治"]


def parse_time(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def load_json(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("items", data.get("products", []))
    return data


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def creator_count_of(creators):
    """独立带货账号数。

    creators 可能是 list[str]、int、或写成单个字符串。
    写成字符串时按 1 个账号算——不能把 "@a" 拆成 '@' 和 'a' 当成两个账号，
    否则单账号刷量能骗过「至少 2 个账号」这道闸门。
    """
    if creators is None:
        return 0
    if isinstance(creators, bool):
        return 0
    if isinstance(creators, int):
        return max(0, creators)
    if isinstance(creators, str):
        return 1 if creators.strip() else 0
    if isinstance(creators, (list, tuple, set)):
        return len({str(c).strip() for c in creators if str(c).strip()})
    return 0


# ---------------- rank：增速榜 vs 总量榜 ----------------

def rank(t0_path, t1_path, now=None, min_creators=DEFAULT_MIN_CREATORS,
         saturation_ratio=DEFAULT_SATURATION_RATIO, stale_hours=DEFAULT_STALE_HOURS):
    t0 = {str(p["id"]): p for p in load_json(t0_path) if p.get("id") is not None}
    t1_items = load_json(t1_path)
    now = now or datetime.now(timezone.utc)

    rows = []
    for cur in t1_items:
        if cur.get("id") is None:
            continue
        prev = t0.get(str(cur["id"]))
        hours = None
        if prev:
            a, b = parse_time(prev.get("captured_at")), parse_time(cur.get("captured_at"))
            if a and b and b > a:
                hours = (b - a).total_seconds() / 3600

        def delta(key):
            if not prev or prev.get(key) is None or cur.get(key) is None or not hours:
                return None
            return (cur[key] - prev[key]) / hours

        # 独立带货账号数：同款由几个不同账号在卖
        creator_count = creator_count_of(cur.get("creators"))

        competing = cur.get("competing_videos")
        saturation = None
        if competing is not None and creator_count:
            saturation = competing / max(1, creator_count)

        pub = parse_time(cur.get("published_at"))
        stale = bool(pub and (now - pub).total_seconds() > stale_hours * 3600)

        rows.append({
            "id": cur["id"], "name": cur.get("name") or cur.get("title", ""),
            "url": cur.get("url", ""), "views": cur.get("views"),
            "d_views_h": delta("views"), "d_sales_h": delta("sales"),
            "creator_count": creator_count,
            "competing_videos": competing,
            "saturation": saturation,
            "stale": stale,
        })

    by_total = sorted([r for r in rows if r["views"] is not None],
                      key=lambda r: -r["views"])
    total_rank = {r["id"]: i + 1 for i, r in enumerate(by_total)}
    by_vel = sorted([r for r in rows if r["d_views_h"] is not None],
                    key=lambda r: -r["d_views_h"])
    vel_rank = {r["id"]: i + 1 for i, r in enumerate(by_vel)}

    print("增速榜 (Δviews/h) vs 总量榜:")
    for r in by_vel:
        flags = []
        if r["stale"]:
            flags.append("过期")
        if r["creator_count"] < min_creators:
            flags.append(f"账号数<{min_creators}")
        if r["saturation"] is not None and r["saturation"] > saturation_ratio:
            flags.append(f"饱和({r['saturation']:.0f})")
        flag = f"  [{'|'.join(flags)}]" if flags else ""
        print(f"  增速#{vel_rank[r['id']]} 总量#{total_rank.get(r['id'], '-')} "
              f"+{r['d_views_h']:.1f}/h  账号{r['creator_count']}  {r['name']}{flag}")

    no_base = [r for r in rows if r["d_views_h"] is None]
    if no_base:
        print(f"无基线(只看总量) {len(no_base)} 条:")
        for r in no_base:
            print(f"  总量#{total_rank.get(r['id'], '-')} views={r['views']}  {r['name']}")
    return rows


# ---------------- check-product：单品准入闸门 ----------------

def check_product(p, min_margin=DEFAULT_MIN_MARGIN,
                  min_creators=DEFAULT_MIN_CREATORS,
                  saturation_ratio=DEFAULT_SATURATION_RATIO):
    """返回 (errors, warnings)。errors = 硬拦（不能上），warnings = 降权（可上但要在清单里写明）。"""
    errors, warnings = [], []

    # 1. 毛利闸门：价格 - 成本 - 物流 - 平台费，得出毛利率
    price = to_float(p.get("price_usd"))
    cost = to_float(p.get("unit_cost_usd"))
    ship = to_float(p.get("shipping_usd")) or 0.0
    fee_rate = to_float(p.get("platform_fee_rate"))
    if fee_rate is None:
        fee_rate = 0.06  # TikTok Shop 常见佣金档位，缺省按 6% 估，报告里要写明
    if price is None or cost is None:
        errors.append("缺价格或成本（price_usd / unit_cost_usd），无法算毛利")
    elif price <= 0:
        errors.append(f"售价非法（{price}），必须为正数")
    elif cost < 0:
        errors.append(f"成本非法（{cost}），不能为负")
    elif ship < 0:
        errors.append(f"物流费非法（{ship}），不能为负")
    elif fee_rate < 0 or fee_rate > 1:
        errors.append(f"平台费率非法（{fee_rate}），必须在 0–1 之间")
    else:
        landed = cost + ship
        net = price * (1 - fee_rate) - landed
        margin = net / price
        p["_gross_margin"] = round(margin, 4)
        if margin < min_margin:
            errors.append(
                f"毛利不足 {margin:.1%} < {min_margin:.0%}"
                f"（售价 {price}，成本 {landed:.2f}，平台费 {fee_rate:.0%}）"
            )

    # 2. 品类资质闸门：受限品类必须写明认证
    category = (p.get("category") or "").strip().lower()
    title = (p.get("name") or p.get("title") or "")
    title_l = title.lower()
    hit = None
    for cat, words in RESTRICTED_CATEGORIES.items():
        if category == cat.lower() or any(w in category for w in words):
            hit = cat
            break
    if hit:
        cert = (p.get("certification") or "").strip()
        if not cert or cert.lower() in ("none", "null", "n/a", "-"):
            errors.append(f"受限品类「{hit}」未提供资质证明（certification 必填）")
        else:
            warnings.append(f"受限品类「{hit}」：资质 {cert}，上架前复核平台类目要求")

    # 3. 知识产权硬拦：标题里带品牌词
    for brand in IP_BRANDS:
        if brand in title_l:
            errors.append(f"标题含品牌词「{brand}」，侵权风险，硬拦")
            break

    # 4. 需求真实性：独立带货账号数
    creator_count = creator_count_of(p.get("creators"))
    if creator_count < min_creators:
        errors.append(
            f"只有 {creator_count} 个带货账号，需求不真实"
            f"（要求 ≥{min_creators}，单个账号喊爆不等于品类成立）"
        )

    # 5. 饱和预警：竞争视频数远多于出爆款的账号数
    competing = p.get("competing_videos")
    if competing is not None and creator_count:
        ratio = competing / max(1, creator_count)
        if ratio > saturation_ratio:
            warnings.append(
                f"饱和预警：{competing} 条竞争视频 / {creator_count} 个出爆款账号"
                f"（{ratio:.0f}，阈值 {saturation_ratio}），红海，需差异化切入"
            )

    # 6. 虚假宣传词降权
    for w in SPAM_WORDS:
        if w in title_l:
            warnings.append(f"标题含夸大词「{w}」，降权")
            break

    # 7. 证据链：至少要有来源链接
    if not (p.get("url") or "").startswith("http"):
        errors.append("缺来源链接（url 必填，无法回溯证据）")

    return errors, warnings


# ---------------- check-list：每日交付清单结构 ----------------

REQUIRED_SECTIONS = ["今日爆款清单", "利润测算", "合规结论", "今天别做", "数据缺口"]
REQUIRED_ENTRY_FIELDS = ["来源链接", "毛利率", "带货账号数", "增速"]


def check_list(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    errors = []
    for s in REQUIRED_SECTIONS:
        if s not in text:
            errors.append(f"缺段: {s}")

    # 每个入选品条目必须带齐四个字段（防止「爆款清单」里只有名字没有证据）
    if "今日爆款清单" in text:
        start = text.index("今日爆款清单")
        rest = text[start:]
        end = min((rest.find(s) for s in REQUIRED_SECTIONS[1:] if rest.find(s) > 0),
                  default=len(rest))
        block = rest[:end]
        entries = re.findall(r"(?m)^\s*(?:[-*]|\d+[.、)])\s+.+$", block)
        if not entries:
            errors.append("今日爆款清单段没有任何条目")
        for e in entries:
            missing = [f for f in REQUIRED_ENTRY_FIELDS if f not in e]
            if missing:
                errors.append(f"条目缺字段 {','.join(missing)}：{e.strip()[:40]}")

    if errors:
        print("FAIL")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("PASS 清单五段齐全，每条带齐来源/毛利/账号数/增速")
    return 0


# ---------------- CLI ----------------

def main(argv=None):
    p = argparse.ArgumentParser(description="TK 跨境选品雷达机械校验器")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("rank", help="T0/T1 双快照增速榜")
    r.add_argument("t0")
    r.add_argument("t1")
    r.add_argument("--now")
    r.add_argument("--min-creators", type=int, default=DEFAULT_MIN_CREATORS)
    r.add_argument("--saturation-ratio", type=float, default=DEFAULT_SATURATION_RATIO)

    c = sub.add_parser("check-product", help="单品准入闸门")
    c.add_argument("product")
    c.add_argument("--min-margin", type=float, default=DEFAULT_MIN_MARGIN)
    c.add_argument("--min-creators", type=int, default=DEFAULT_MIN_CREATORS)
    c.add_argument("--saturation-ratio", type=float, default=DEFAULT_SATURATION_RATIO)

    l = sub.add_parser("check-list", help="每日交付清单结构校验")
    l.add_argument("list")

    args = p.parse_args(argv)

    if args.cmd == "rank":
        rank(args.t0, args.t1,
             parse_time(args.now) if args.now else None,
             args.min_creators, args.saturation_ratio)
        return 0

    if args.cmd == "check-product":
        product = load_json(args.product)
        if isinstance(product, list):
            # 快照是列表时，取第一条做单品校验（快照通常只关心当前候选）
            if len(product) != 1:
                print(f"FAIL 产品文件是列表且有 {len(product)} 条，"
                      f"check-product 只校验单个产品")
                return 1
            product = product[0]
        if not isinstance(product, dict):
            print("FAIL 产品文件必须是单个 JSON 对象")
            return 1
        errors, warnings = check_product(
            product, args.min_margin, args.min_creators, args.saturation_ratio)
        name = product.get("name") or product.get("title") or "(未命名)"
        for w in warnings:
            print(f"WARN  {w}")
        if errors:
            print(f"FAIL  {name}")
            for e in errors:
                print(f"  - {e}")
            return 1
        margin = product.get("_gross_margin")
        extra = f"，毛利率 {margin:.1%}" if isinstance(margin, float) else ""
        print(f"PASS  {name}{extra}")
        return 0

    return check_list(args.list)


if __name__ == "__main__":
    sys.exit(main())
