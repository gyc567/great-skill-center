#!/usr/bin/env python3
"""正反例双向验证: python3 -m unittest discover -s tests"""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import radar  # noqa: E402

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)


def snap(items):
    fd, path = tempfile.mkstemp(suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False)
    return path


BASE = {"url": "https://example.com/x", "source": "x",
        "published_at": "2026-01-01T08:00:00+00:00", "comments": 1}


class TestRank(unittest.TestCase):
    def test_velocity_beats_total(self):
        # 官号总量大但增速慢; 实测帖总量小增速快 -> 增速榜第一
        t0 = snap([dict(BASE, id="a", title="官号通告", views=280000, likes=1000,
                        bookmarks=500, captured_at="2026-01-01T10:00:00+00:00"),
                   dict(BASE, id="b", title="局部编辑实测", views=90000, likes=800,
                        bookmarks=900, captured_at="2026-01-01T10:00:00+00:00")])
        t1 = snap([dict(BASE, id="a", title="官号通告", views=281464, likes=1010,
                        bookmarks=505, captured_at="2026-01-01T12:00:00+00:00"),
                   dict(BASE, id="b", title="局部编辑实测", views=100006, likes=900,
                        bookmarks=1000, captured_at="2026-01-01T12:00:00+00:00")])
        rows = radar.rank(t0, t1, now=NOW)
        vel = sorted(rows, key=lambda r: -(r["d_views_h"] or 0))
        self.assertEqual(vel[0]["id"], "b")
        self.assertAlmostEqual(vel[0]["d_views_h"], 5003.0)

    def test_blocks(self):
        promo = dict(BASE, id="p", title="大师课 link in bio 报名", views=50000,
                     likes=10, bookmarks=100)
        stale = dict(BASE, id="s", title="旧闻", views=50000, likes=10,
                     bookmarks=100, published_at="2025-12-28T08:00:00+00:00")
        water = dict(BASE, id="w", title="情绪水帖", views=50000, likes=900,
                     bookmarks=50)  # 收藏率 0.1%
        good = dict(BASE, id="g", title="教程帖", views=50000, likes=400,
                    bookmarks=450)  # 藏赞比 >1
        self.assertIsNotNone(radar.block_reason(promo, NOW))
        self.assertIsNotNone(radar.block_reason(stale, NOW))
        self.assertIsNotNone(radar.block_reason(water, NOW))
        self.assertIsNone(radar.block_reason(good, NOW))


class TestCheckReport(unittest.TestCase):
    def _report(self, text):
        fd, path = tempfile.mkstemp(suffix=".md")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_pass_and_fail(self):
        ok = self._report("增速冠军 选题 最推荐 别拍 数据缺口")
        bad = self._report("增速冠军 选题 最推荐")  # 缺别拍/数据缺口
        self.assertEqual(radar.check_report(ok), 0)
        self.assertEqual(radar.check_report(bad), 1)


if __name__ == "__main__":
    unittest.main()
