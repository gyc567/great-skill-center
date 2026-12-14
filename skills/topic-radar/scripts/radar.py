#!/usr/bin/env python3
"""爆款选题雷达机械校验器：增速计算 + 三道拦截 + 报告结构检查。

用法:
  python3 radar.py rank T0.json T1.json [--now ISO8601]
  python3 radar.py check-report REPORT.md

快照格式: JSON 列表, 每条含 id, title, url, source, published_at,
views, likes, comments, bookmarks (拿不到写 null)。
rank 输出增速榜 vs 总量榜, 并标注拦截原因 (过期/收藏率过低/推广词)。
check-report 校验报告五段齐全, 缺段退出码 1。
"""
import argparse
import json
import sys
from datetime import datetime, timezone

PROMO_WORDS = ["link in bio", "masterclass", "优惠码", "卖课", "报名链接",
               "中转站", "affiliate", "discount code", "限时优惠"]
STALE_HOURS = 48
LOW_BOOKMARK_RATE = 0.002  # 浏览过万且收藏率 <0.2% 降权拦截


def parse_time(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def load_snapshot(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("items", [])
    return {str(it["id"]): it for it in data if it.get("id") is not None}


def block_reason(item, now):
    title = (item.get("title") or "").lower()
    for w in PROMO_WORDS:
        if w.lower() in title:
            return f"推广词:{w}"
    pub = parse_time(item.get("published_at"))
    if pub is None:
        return "缺发布时间"
    if now and (now - pub).total_seconds() > STALE_HOURS * 3600:
        return "超48小时"
    views, bm = item.get("views"), item.get("bookmarks")
    if views and views >= 10000 and bm is not None and bm / views < LOW_BOOKMARK_RATE:
        return "收藏率<0.2%"
    return None


def rank(t0_path, t1_path, now=None):
    t0, t1 = load_snapshot(t0_path), load_snapshot(t1_path)
    now = now or datetime.now(timezone.utc)
    rows = []
    for _id, cur in t1.items():
        prev = t0.get(_id)
        hours = None
        if prev:
            a, b = parse_time(prev.get("captured_at")), parse_time(cur.get("captured_at"))
            if a and b and b > a:
                hours = (b - a).total_seconds() / 3600
        def delta(key):
            if not prev or prev.get(key) is None or cur.get(key) is None or not hours:
                return None
            return (cur[key] - prev[key]) / hours
        rows.append({
            "id": _id, "title": cur.get("title", ""), "url": cur.get("url", ""),
            "views": cur.get("views"), "d_views_h": delta("views"),
            "d_likes_h": delta("likes"),
            "blocked": block_reason(cur, now),
        })
    by_total = sorted([r for r in rows if r["views"] is not None],
                      key=lambda r: -r["views"])
    total_rank = {r["id"]: i + 1 for i, r in enumerate(by_total)}
    by_vel = sorted([r for r in rows if r["d_views_h"] is not None],
                    key=lambda r: -r["d_views_h"])
    vel_rank = {r["id"]: i + 1 for i, r in enumerate(by_vel)}
    print("增速榜 (Δviews/h) vs 总量榜:")
    for r in by_vel:
        flag = f"  [拦截:{r['blocked']}]" if r["blocked"] else ""
        print(f"  增速#{vel_rank[r['id']]} 总量#{total_rank.get(r['id'], '-')} "
              f"+{r['d_views_h']:.1f}/h  {r['title']}{flag}")
    no_base = [r for r in rows if r["d_views_h"] is None]
    if no_base:
        print(f"无基线(只看总量) {len(no_base)} 条:")
        for r in no_base:
            flag = f"  [拦截:{r['blocked']}]" if r["blocked"] else ""
            print(f"  总量#{total_rank.get(r['id'], '-')} views={r['views']}  {r['title']}{flag}")
    return rows


REQUIRED_SECTIONS = ["增速冠军", "选题", "最推荐", "别拍", "数据缺口"]


def check_report(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    missing = [s for s in REQUIRED_SECTIONS if s not in text]
    if missing:
        print(f"FAIL 缺段: {', '.join(missing)}")
        return 1
    print("PASS 报告五段齐全")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rank")
    r.add_argument("t0"); r.add_argument("t1"); r.add_argument("--now")
    c = sub.add_parser("check-report")
    c.add_argument("report")
    args = p.parse_args()
    if args.cmd == "rank":
        rank(args.t0, args.t1, parse_time(args.now) if args.now else None)
        return 0
    return check_report(args.report)


if __name__ == "__main__":
    sys.exit(main())
