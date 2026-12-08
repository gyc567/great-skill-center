#!/usr/bin/env python3
"""auto 匹配 —— 按产品类型给出主角 / 危险场景 / 反转道具候选。

为什么是查表而不是让模型现编：
    这三项一旦编错，后面整条链路都白跑 —— 反转道具兜不住风，"神反转"就变成巧合。
    候选必须来自人工筛过的、确实能兜住风/接住人的道具集。

用法：
    python3 match_params.py --product-type "火锅" --seed 42
    python3 match_params.py --product-type "咖啡" --count 3 --json
    python3 match_params.py --list
"""

import argparse
import json
import random
import sys

# --- 唯一事实源：与 references/auto-match.md 保持一致 ---
TABLE = {
    "咖啡": {
        "protagonists": ["滑板小伙", "骑行女孩", "跑酷少年", "街舞青年"],
        "danger_scenes": ["山城陡坡", "海边悬崖公路", "地下车库螺旋坡", "废弃天台"],
        "reversal_props": ["大白床单", "遮阳伞", "横幅", "快递气泡膜"],
    },
    "烘焙": {
        "protagonists": ["面包师学徒", "甜品博主", "烘焙店主"],
        "danger_scenes": ["高空吊篮", "热气球", "摩天轮顶端"],
        "reversal_props": ["烤盘纸", "裱花袋", "烘焙手套"],
    },
    "火锅": {
        "protagonists": ["美食探店博主", "外卖骑手", "厨师长"],
        "danger_scenes": ["火山口边缘", "滚烫岩浆河", "沸腾火锅模型"],
        "reversal_props": ["锅盖", "围裙", "大漏勺"],
    },
    "民宿": {
        "protagonists": ["背包客", "自驾旅人", "摄影师"],
        "danger_scenes": ["雪山垭口", "沙漠腹地", "热带雨林"],
        "reversal_props": ["帐篷布", "睡袋", "旅行毯"],
    },
    "户外装备": {
        "protagonists": ["徒步者", "露营玩家", "登山客"],
        "danger_scenes": ["悬崖峭壁", "激流河道", "暴风雪山"],
        "reversal_props": ["冲锋衣", "登山绳", "天幕"],
    },
    "洗车": {
        "protagonists": ["洗车小哥", "赛车手", "改装玩家"],
        "danger_scenes": ["泥泞赛道", "暴雨山路", "沙尘暴"],
        "reversal_props": ["洗车海绵", "毛巾", "高压水枪"],
    },
    "美妆": {
        "protagonists": ["美妆博主", "素人女孩", "化妆师"],
        "danger_scenes": ["镜子迷宫", "光影隧道", "霓虹都市"],
        "reversal_props": ["化妆镜", "粉扑", "面膜"],
    },
    "数码": {
        "protagonists": ["科技博主", "电竞玩家", "极客青年"],
        "danger_scenes": ["数据洪流", "电路迷宫", "赛博城市"],
        "reversal_props": ["充电线", "耳机", "平板"],
    },
    "运动": {
        "protagonists": ["跑者", "攀岩者", "羽毛球爱好者"],
        "danger_scenes": ["翼装飞行", "攀岩岩壁", "城市天台跑道"],
        "reversal_props": ["瑜伽垫", "攀岩绳", "羽毛球拍"],
    },
    "汽车": {
        "protagonists": ["车主", "自驾博主", "越野玩家"],
        "danger_scenes": ["悬崖公路", "泥石流区", "结冰湖面"],
        "reversal_props": ["帐篷", "车顶行李箱", "充气泵"],
    },
}

DEFAULT = {
    "protagonists": ["滑板小伙", "骑行女孩", "跑酷少年"],
    "danger_scenes": ["山城陡坡", "海边悬崖", "废弃天台"],
    "reversal_props": ["大白床单", "遮阳伞", "横幅"],
}

CITY_CANDIDATES = ["街角", "老城区巷口", "桥头", "江边老街", "城中村天台脚下"]

# 类型关键词 → TABLE 键。用户可能写"社区咖啡店""火锅/餐饮"。
ALIASES = {
    "咖啡": ["咖啡", "茶饮", "奶茶"],
    "烘焙": ["烘焙", "甜品", "面包", "蛋糕"],
    "火锅": ["火锅", "餐饮", "美食", "烧烤", "餐厅"],
    "民宿": ["民宿", "酒店", "客栈", "度假"],
    "户外装备": ["户外", "装备", "露营", "登山", "徒步"],
    "洗车": ["洗车", "汽服", "汽车美容"],
    "美妆": ["美妆", "护肤", "化妆"],
    "数码": ["数码", "3c", "电子", "科技"],
    "运动": ["运动", "健身", "球"],
    "汽车": ["汽车", "车", "自驾"],
}


def resolve_type(product_type: str):
    """返回 (表项, 来源标记)。先精确匹配，再关键词匹配，最后兜底。"""
    pt = (product_type or "").strip()
    if not pt:
        return DEFAULT, "default"
    if pt in TABLE:
        return TABLE[pt], "exact"
    for key, words in ALIASES.items():
        if any(w in pt.lower() or w in pt for w in words):
            return TABLE[key], f"alias:{key}"
    for key in TABLE:
        if key in pt:
            return TABLE[key], f"partial:{key}"
    return DEFAULT, "default"


def build(product_type: str, count: int = 3, seed: int = None):
    entry, source = resolve_type(product_type)
    rng = random.Random(seed)
    combos = []
    used = set()
    for _ in range(count * 6):
        if len(combos) >= count:
            break
        combo = {
            "protagonist": rng.choice(entry["protagonists"]),
            "danger_scene": rng.choice(entry["danger_scenes"]),
            "reversal_prop": rng.choice(entry["reversal_props"]),
            "brand_city": rng.choice(CITY_CANDIDATES),
        }
        key = (combo["protagonist"], combo["danger_scene"], combo["reversal_prop"])
        if key in used:
            continue
        used.add(key)
        combos.append(combo)
    return {
        "product_type": product_type,
        "source": source,
        "is_default": source == "default",
        "candidates": combos,
    }


def main():
    ap = argparse.ArgumentParser(description="按产品类型匹配主角/场景/反转道具候选")
    ap.add_argument("--product-type", default="", help="产品类型，如 咖啡/火锅/民宿")
    ap.add_argument("--count", type=int, default=3, help="返回几组候选（默认 3）")
    ap.add_argument("--seed", type=int, default=None, help="随机种子，便于复现")
    ap.add_argument("--list", action="store_true", help="列出全部已映射的产品类型")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    if args.list:
        for k in sorted(TABLE):
            print(f"{k}\t{len(TABLE[k]['protagonists'])}/{len(TABLE[k]['danger_scenes'])}/{len(TABLE[k]['reversal_props'])}")
        print(f"\n共 {len(TABLE)} 个类型，另有 1 组兜底")
        return 0

    result = build(args.product_type, args.count, args.seed)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"产品类型：{result['product_type'] or '(空)'}    匹配来源：{result['source']}")
    if result["is_default"]:
        print("⚠️  未命中映射表，已用兜底组合 —— 建议手动挑一组更贴产品的")
    print()
    for i, c in enumerate(result["candidates"], 1):
        print(f"候选 {i}: 主角={c['protagonist']} / 场景={c['danger_scene']} / "
              f"道具={c['reversal_prop']} / 城市={c['brand_city']}")
    print()
    print("提示：优先选道具与卖点有物理关联的那组（详见 references/auto-match.md）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
