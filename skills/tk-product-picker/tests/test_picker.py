#!/usr/bin/env python3
"""picker.py 正反例测试。零依赖：python3 tests/test_picker.py

按项目规则走「正反例双向验证」：
- 正例必须 PASS
- 每个判定项都要有一个「改坏后必须 FAIL」的反例
"""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from picker import check_product, check_list, rank  # noqa: E402


def base_product():
    """一个各项都合规的产品。"""
    return {
        "id": "p-001",
        "name": "折叠硅胶沥水篮",
        "category": "家居",
        "url": "https://example.com/product/1",
        "price_usd": 19.99,
        "unit_cost_usd": 5.20,
        "shipping_usd": 2.10,
        "platform_fee_rate": 0.06,
        "creators": ["@acct_a", "@acct_b", "@acct_c"],
        "competing_videos": 40,
        "published_at": "2026-01-01T08:00:00+00:00",
    }


GOOD_LIST = """
# 选品日报 2026-01-01

## 今日爆款清单
- 折叠硅胶沥水篮 —— 来源链接 https://example.com/p/1，毛利率 62%，带货账号数 3，增速 +1820 views/h
- 便携迷你加湿器 —— 来源链接 https://example.com/p/2，毛利率 55%，带货账号数 4，增速 +960 views/h

## 利润测算
两个品按成本表逐项算过，头程 + 尾程 + 平台费都算了。

## 合规结论
无侵权品牌词，无受限品类，已过认证要求。

## 今天别做
带电的桌面加湿器 —— 需 3C 认证，暂不测。

## 数据缺口
亚马逊榜单今天没抓到，原因待查。
"""


def run_rank(tmp):
    t0 = [{
        "id": "p-001", "name": "折叠硅胶沥水篮", "views": 10000, "sales": 20,
        "captured_at": "2026-01-01T10:00:00+00:00",
        "published_at": "2026-01-01T08:00:00+00:00",
    }, {
        "id": "p-002", "name": "老品大盘", "views": 900000, "sales": 900,
        "captured_at": "2026-01-01T10:00:00+00:00",
        "published_at": "2026-01-01T08:00:00+00:00",
    }]
    t1 = [{
        "id": "p-001", "name": "折叠硅胶沥水篮", "views": 28000, "sales": 260,
        "creators": ["@a", "@b"], "competing_videos": 40,
        "captured_at": "2026-01-01T12:00:00+00:00",
        "published_at": "2026-01-01T08:00:00+00:00",
    }, {
        "id": "p-002", "name": "老品大盘", "views": 900100, "sales": 902,
        "creators": ["@x", "@y", "@z"], "competing_videos": 900,
        "captured_at": "2026-01-01T12:00:00+00:00",
        "published_at": "2026-01-01T08:00:00+00:00",
    }]
    p0, p1 = tmp / "t0.json", tmp / "t1.json"
    p0.write_text(json.dumps(t0), encoding="utf-8")
    p1.write_text(json.dumps(t1), encoding="utf-8")
    rows = rank(str(p0), str(p1), min_creators=2, saturation_ratio=30)
    by_id = {r["id"]: r for r in rows}
    # 增速：p-001 每小时 +9000 播放；p-002 每小时 +50
    assert abs(by_id["p-001"]["d_views_h"] - 9000.0) < 1e-6, by_id["p-001"]
    assert abs(by_id["p-002"]["d_views_h"] - 50.0) < 1e-6, by_id["p-002"]
    # 饱和比：p-001 = 40/2 = 20（不预警），p-002 = 900/3 = 300（预警）
    assert by_id["p-001"]["saturation"] == 20
    assert by_id["p-002"]["saturation"] == 300


# ---------------- check-product 正例 ----------------

def test_good_product_passes():
    errors, warnings = check_product(base_product())
    assert errors == [], f"合规品不应报错: {errors}"


def test_margin_computed():
    p = base_product()
    check_product(p)
    # (19.99*0.94 - 5.20 - 2.10) / 19.99 = 0.5748...
    assert 0.57 < p["_gross_margin"] < 0.58, p["_gross_margin"]


# ---------------- check-product 反例 ----------------

def test_low_margin_fails():
    p = base_product()
    p["unit_cost_usd"] = 15.0
    errors, _ = check_product(p)
    assert any("毛利不足" in e for e in errors), errors


def test_missing_price_fails():
    p = base_product()
    del p["price_usd"]
    errors, _ = check_product(p)
    assert any("无法算毛利" in e for e in errors), errors


def test_restricted_category_without_cert_fails():
    p = base_product()
    p["category"] = "3C"
    errors, _ = check_product(p)
    assert any("未提供资质证明" in e for e in errors), errors


def test_restricted_category_with_cert_only_warns():
    p = base_product()
    p["category"] = "美妆"
    p["certification"] = "FDA 备案号 X"
    errors, warnings = check_product(p)
    assert errors == [], errors
    assert any("受限品类" in w for w in warnings), warnings


def test_ip_brand_fails():
    p = base_product()
    p["name"] = "Disney 儿童沥水篮"
    errors, _ = check_product(p)
    assert any("品牌词" in e for e in errors), errors


def test_single_creator_fails():
    p = base_product()
    p["creators"] = ["@only_one"]
    errors, _ = check_product(p)
    assert any("需求不真实" in e for e in errors), errors


def test_missing_url_fails():
    p = base_product()
    p["url"] = ""
    errors, _ = check_product(p)
    assert any("缺来源链接" in e for e in errors), errors


def test_saturation_only_warns():
    p = base_product()
    p["competing_videos"] = 9000
    errors, warnings = check_product(p)
    assert errors == [], errors
    assert any("饱和预警" in w for w in warnings), warnings


def test_spam_word_only_warns():
    p = base_product()
    p["name"] = "全网第一折叠硅胶沥水篮"
    errors, warnings = check_product(p)
    assert errors == [], errors
    assert any("夸大词" in w for w in warnings), warnings


def test_negative_price_fails():
    p = base_product()
    p["price_usd"] = -5
    errors, _ = check_product(p)
    assert any("售价非法" in e for e in errors), errors


def test_zero_price_fails():
    p = base_product()
    p["price_usd"] = 0
    errors, _ = check_product(p)
    assert any("售价非法" in e for e in errors), errors


def test_negative_cost_fails():
    p = base_product()
    p["unit_cost_usd"] = -3
    errors, _ = check_product(p)
    assert any("成本非法" in e for e in errors), errors


def test_fee_rate_out_of_range_fails():
    p = base_product()
    p["platform_fee_rate"] = 1.5
    errors, _ = check_product(p)
    assert any("平台费率非法" in e for e in errors), errors


def test_creators_as_string_counts_as_one():
    """creators 写成单个字符串时只能算 1 个账号——不能把 "@a" 拆成 2 个骗过闸门。"""
    p = base_product()
    p["creators"] = "@a"
    errors, _ = check_product(p)
    assert any("需求不真实" in e for e in errors), errors


def test_empty_creators_fails():
    p = base_product()
    p["creators"] = []
    errors, _ = check_product(p)
    assert any("需求不真实" in e for e in errors), errors


def test_zero_competition_is_blue_ocean_not_flagged():
    """竞争视频数为 0 = 蓝海，不该被饱和预警误伤。"""
    p = base_product()
    p["competing_videos"] = 0
    errors, warnings = check_product(p)
    assert errors == [], errors
    assert not any("饱和" in w for w in warnings), warnings


# ---------------- check-list ----------------

def test_good_list_passes(tmp):
    path = tmp / "list.md"
    path.write_text(GOOD_LIST, encoding="utf-8")
    assert check_list(str(path)) == 0


def test_list_missing_section_fails(tmp):
    path = tmp / "list.md"
    path.write_text(GOOD_LIST.replace("## 利润测算", "## 别的"), encoding="utf-8")
    assert check_list(str(path)) == 1


def test_list_entry_missing_field_fails(tmp):
    bad = GOOD_LIST.replace(
        "便携迷你加湿器 —— 来源链接 https://example.com/p/2，毛利率 55%，带货账号数 4，增速 +960 views/h",
        "便携迷你加湿器 —— 看着挺好")
    path = tmp / "list.md"
    path.write_text(bad, encoding="utf-8")
    assert check_list(str(path)) == 1


def test_list_empty_entries_fails(tmp):
    bad = GOOD_LIST.replace(
        "- 折叠硅胶沥水篮 —— 来源链接 https://example.com/p/1，毛利率 62%，带货账号数 3，增速 +1820 views/h\n"
        "- 便携迷你加湿器 —— 来源链接 https://example.com/p/2，毛利率 55%，带货账号数 4，增速 +960 views/h",
        "（今天没有合格品）")
    path = tmp / "list.md"
    path.write_text(bad, encoding="utf-8")
    assert check_list(str(path)) == 1


def main():
    passed, failed = [], []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        tests = [
            (test_good_product_passes, None),
            (test_margin_computed, None),
            (test_low_margin_fails, None),
            (test_missing_price_fails, None),
            (test_restricted_category_without_cert_fails, None),
            (test_restricted_category_with_cert_only_warns, None),
            (test_ip_brand_fails, None),
            (test_single_creator_fails, None),
            (test_missing_url_fails, None),
            (test_saturation_only_warns, None),
            (test_spam_word_only_warns, None),
            (test_negative_price_fails, None),
            (test_zero_price_fails, None),
            (test_negative_cost_fails, None),
            (test_fee_rate_out_of_range_fails, None),
            (test_creators_as_string_counts_as_one, None),
            (test_empty_creators_fails, None),
            (test_zero_competition_is_blue_ocean_not_flagged, None),
            (run_rank, tmp),
            (test_good_list_passes, tmp),
            (test_list_missing_section_fails, tmp),
            (test_list_entry_missing_field_fails, tmp),
            (test_list_empty_entries_fails, tmp),
        ]
        for fn, arg in tests:
            name = fn.__name__
            try:
                fn(arg) if arg is not None else fn()
                passed.append(name)
                print(f"--- {name}: PASS ---")
            except AssertionError as e:
                failed.append(name)
                print(f"--- {name}: FAIL ({e}) ---")
    print(f"\n测试结果：{len(passed)}/{len(tests)} 通过")
    if failed:
        print("失败：" + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
