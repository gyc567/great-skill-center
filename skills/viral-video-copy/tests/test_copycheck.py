import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from copycheck import check_card  # noqa: E402

GOOD = """
原片时长：15秒
新片时长：16秒
## 1. 原片拆解
钩子是脏污特写加反常识提问，结构为钩子演示证据CTA，停留点是结果延迟揭晓。
## 2. 可复制公式
钩子模板为极端状态特写加秒数提问，骨架占比钩子两成演示近半证据两成。
## 3. 新脚本
钩子（0-3秒）：整颗橙子塞进去，10秒变果汁？随后演示榨汁过程与成品对比。
## 4. 分镜与提示词
镜1特写，镜2榨汁过程，镜3倒出对比，镜4放进通勤包，均为竖屏自然光。
## 5. 红线检查
未搬运原片，音乐已授权，无功效承诺，AI画面已标注，数据已标来源。
"""


class TestCopyCheck(unittest.TestCase):
    def test_good_card_passes(self):
        self.assertEqual(check_card(GOOD), [])

    def test_missing_section_fails(self):
        bad = GOOD.replace("## 2. 可复制公式", "## 2. 想法")
        self.assertTrue(any("缺段" in e for e in check_card(bad)))

    def test_slow_hook_fails(self):
        bad = GOOD.replace("钩子（0-3秒）", "钩子（0-8秒）")
        self.assertTrue(any("钩子超时" in e for e in check_card(bad)))

    def test_duration_drift_fails_without_reason(self):
        bad = GOOD.replace("新片时长：16秒", "新片时长：60秒")
        self.assertTrue(any("时长偏差" in e for e in check_card(bad)))
        ok = bad + "\n偏差理由：新片需完整演示三步操作。\n"
        self.assertFalse(any("时长偏差" in e for e in check_card(ok)))

    def test_redline_word_in_script_fails(self):
        bad = GOOD.replace("10秒变果汁？", "喝了能治愈失眠，10秒变果汁？")
        self.assertTrue(any("红线词" in e for e in check_card(bad)))

    def test_redline_word_in_check_section_ok(self):
        ok = GOOD.replace("无功效承诺", "已自查无治愈等功效承诺")
        self.assertEqual(check_card(ok), [])

    # --- 绝对化 / 排名（只查新脚本段）---

    def test_absolute_ranking_fails(self):
        bad = GOOD.replace("10秒变果汁？", "全网第一，10秒变果汁？")
        self.assertTrue(any("绝对化" in e for e in check_card(bad)))

    def test_absolute_superlative_fails(self):
        bad = GOOD.replace("10秒变果汁？", "最有效，10秒变果汁？")
        self.assertTrue(any("绝对化" in e for e in check_card(bad)))

    def test_absolute_word_in_storyboard_not_checked(self):
        """拍摄清单里的「最好在窗边拍」是拍摄建议，不是投放文案，不应误伤。"""
        ok = GOOD.replace(
            "镜4放进通勤包",
            "镜4放进通勤包，拍摄建议：最好在窗边自然光下拍",
        )
        self.assertEqual(check_card(ok), [])

    # --- 功效 / 疗效（新脚本 + 分镜都查）---

    def test_efficacy_in_storyboard_fails(self):
        bad = GOOD.replace("镜3倒出对比", "镜3倒出对比，字幕：一次见效")
        self.assertTrue(any("功效" in e for e in check_card(bad)))

    def test_efficacy_no_side_effect_fails(self):
        bad = GOOD.replace("10秒变果汁？", "无副作用，10秒变果汁？")
        self.assertTrue(any("功效" in e for e in check_card(bad)))

    # --- 搬运 / 侵权（新脚本 + 分镜都查）---

    def test_infringement_watermark_fails(self):
        bad = GOOD.replace("镜2榨汁过程", "镜2榨汁过程，去水印后发布")
        self.assertTrue(any("侵权" in e for e in check_card(bad)))

    def test_infringement_original_bgm_fails(self):
        bad = GOOD.replace("镜4放进通勤包", "镜4放进通勤包，用搬运原BGM")
        self.assertTrue(any("侵权" in e for e in check_card(bad)))

    # --- 正例仍必须 PASS ---

    def test_plain_copy_still_passes(self):
        self.assertEqual(check_card(GOOD), [])


if __name__ == "__main__":
    unittest.main()
