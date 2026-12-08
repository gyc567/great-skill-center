#!/usr/bin/env python3
"""校验器双向验证 —— 正例必须 PASS，反例（改坏的）必须 FAIL。

规则：改坏正例 → 对应规则从 PASS 变 FAIL。
只测正例等于没测；反例测不出来 = 校验器是摆设。

运行：
    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
FIX = os.path.join(HERE, "fixtures")
sys.path.insert(0, SCRIPTS)

import lint_script  # noqa: E402
import lint_storyboard  # noqa: E402
import lint_asset_prompts  # noqa: E402
import lint_video_prompts  # noqa: E402
import match_params  # noqa: E402

SP = ["现磨冰美式", "桂花拿铁", "流心巴斯克"]


def read(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as f:
        return f.read()


def failed_codes(res):
    return {code for code, _, ok, _ in res.rows if not ok}


class TestScriptLint(unittest.TestCase):
    """解说文案校验器"""

    def lint(self, text):
        return lint_script.lint(text, "山野咖啡", SP, 45, "大白床单")

    def test_good_passes(self):
        res = self.lint(read("script-good.txt"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_missing_selling_point_fails(self):
        text = read("script-good.txt").replace("流心巴斯克一勺就流心。\n", "")
        codes = failed_codes(self.lint(text))
        self.assertIn("S05", codes)

    def test_brand_mentioned_early_fails(self):
        text = read("script-good.txt")
        text = text.replace("滑板小伙在山城陡坡上。", "滑板小伙在山野咖啡门口的陡坡上。")
        codes = failed_codes(self.lint(text))
        self.assertIn("S07", codes)

    def test_ai_slop_fails(self):
        text = read("script-good.txt").replace("他整个人都凉了。", "他整个人都震撼了。")
        codes = failed_codes(self.lint(text))
        self.assertIn("S09", codes)

    def test_shot_number_fails(self):
        text = read("script-good.txt").replace("他整个人都凉了。", "【镜头7】他整个人都凉了。")
        codes = failed_codes(self.lint(text))
        self.assertTrue({"S10", "S11"} & codes)

    def test_too_short_fails(self):
        text = read("script-good.txt").replace(
            "滑板小伙在山城陡坡上。\n他冲得比风还快。\n风把外套吹得猎猎响。\n", "")
        codes = failed_codes(self.lint(text))
        self.assertIn("S01", codes)

    def test_long_sentence_fails(self):
        text = read("script-good.txt").replace(
            "他伸手去抓护栏。", "他伸手去抓那个锈迹斑斑随时会断掉的护栏。")
        codes = failed_codes(self.lint(text))
        self.assertIn("S03", codes)

    def test_missing_stage_fails(self):
        text = read("script-good.txt")
        for w in ["兜住大风", "飞了起来", "兜住", "起飞", "乘风", "被风", "升空", "飘了起来"]:
            text = text.replace(w, "展开")
        codes = failed_codes(self.lint(text))
        self.assertIn("S04", codes)

    def test_unplanted_prop_fails(self):
        text = read("script-good.txt").replace("那块大白床单突然兜住大风。", "那块布突然兜住大风。")
        codes = failed_codes(self.lint(text))
        self.assertIn("S08", codes)


class TestStoryboardLint(unittest.TestCase):
    """分镜表校验器"""

    def lint(self, text, split_at=26):
        p = os.path.join(FIX, "_tmp_storyboard.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        try:
            return lint_storyboard.lint(p, 45.0, split_at)
        finally:
            os.remove(p)

    def test_good_passes(self):
        res = self.lint(read("storyboard-good.md"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_time_gap_fails(self):
        text = read("storyboard-good.md").replace("| 12.5-15.0s |", "| 13.0-15.0s |")
        codes = failed_codes(self.lint(text))
        self.assertIn("B05", codes)

    def test_wrong_join_shot_size_fails(self):
        text = read("storyboard-good.md").replace(
            "| 23.0-26.0s | 速度越来越快了 | 极近景特写 |",
            "| 23.0-26.0s | 速度越来越快了 | 大广角全景 |")
        codes = failed_codes(self.lint(text))
        self.assertIn("B13", codes)

    def test_missing_join_marker_fails(self):
        text = read("storyboard-good.md").replace("两段衔接点（段1末尾）", "")
        codes = failed_codes(self.lint(text))
        self.assertIn("B13", codes)

    def test_sales_point_misplaced_fails(self):
        text = read("storyboard-good.md").replace(
            "| 33.0-35.5s | 他以为这下彻底完了 | 极近景特写 |",
            "| 33.0-35.5s | 他以为这下彻底完了 | 极近景特写 |")
        text = text.replace("| 7.5-10.0s | 前轮突然就偏了 | 极近景特写 |",
                            "| 7.5-10.0s | 前轮突然就偏了 | 极近景特写 | 带货转场点 |")
        text = text.replace("带货转场点 + 画质切换点", "")
        codes = failed_codes(self.lint(text))
        self.assertIn("B14", codes)

    def test_repeated_shot_size_fails(self):
        text = read("storyboard-good.md")
        text = text.replace("| 7.5-10.0s | 前轮突然就偏了 | 极近景特写 |",
                            "| 7.5-10.0s | 前轮突然就偏了 | 中近景 |")
        text = text.replace("| 10.0-12.5s | 刹车片直接崩飞 | 大远景 |",
                            "| 10.0-12.5s | 刹车片直接崩飞 | 中近景 |")
        text = text.replace("| 12.5-15.0s | 他伸手去抓护栏 | 中近景 |",
                            "| 12.5-15.0s | 他伸手去抓护栏 | 中近景 |")
        codes = failed_codes(self.lint(text))
        self.assertIn("B11", codes)

    def test_empty_action_fails(self):
        text = read("storyboard-good.md").replace(
            "| 28.0-30.5s | 下一秒连人带板冲出山崖 | 大远景 | 人与板冲出崖口，背景是深渊 | 固定 |",
            "| 28.0-30.5s | 下一秒连人带板冲出山崖 | 大远景 |  | 固定 |")
        codes = failed_codes(self.lint(text))
        self.assertIn("B12", codes)

    def test_wrong_total_duration_fails(self):
        text = read("storyboard-good.md").replace("| 42.0-45.0s |", "| 42.0-48.0s |")
        codes = failed_codes(self.lint(text))
        self.assertIn("B06", codes)


class TestAssetLint(unittest.TestCase):
    """资产图提示词校验器"""

    def lint(self, text):
        p = os.path.join(FIX, "_tmp_assets.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        try:
            return lint_asset_prompts.lint(p)
        finally:
            os.remove(p)

    def test_good_passes(self):
        res = self.lint(read("assets-good.md"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_slop_without_params_fails(self):
        text = read("assets-good.md").replace(
            "35mm 柯达胶片实拍质感，高反差强烈侧逆光，暗部深邃，真实皮肤毛孔与汗渍，轻微胶片颗粒，高速快门动态模糊，非 CG 无磨皮，手持跟拍震动感，9:16 竖构图",
            "好莱坞大片质感，高级感，震撼，9:16 竖构图")
        codes = failed_codes(self.lint(text))
        self.assertTrue({"A08", "A10"} & codes)

    def test_too_many_assets_fails(self):
        text = read("assets-good.md")
        extra = """
## @图6 多余资产图

- 类型：基础资产图
- 用途：没用上
- 中文提示词：多余的一张图
- 英文提示词：an extra unused asset
- 负面提示词：text, watermark
"""
        codes = failed_codes(self.lint(text + extra))
        self.assertIn("A02", codes)

    def test_missing_iphone_shot_fails(self):
        text = read("assets-good.md").replace(
            "iPhone 手机手持直拍质感，自然暖光，轻微手抖，真实环境光，无滤镜，生活化构图，接地气日常抓拍感，9:16 竖构图",
            "自然暖光，真实环境光，9:16 竖构图").replace(
            "iphone handheld straight-shot look, natural warm light, slight hand shake, real ambient light, no filter, everyday casual framing, 9:16 vertical",
            "natural warm light, real ambient light, 9:16 vertical")
        codes = failed_codes(self.lint(text))
        self.assertIn("A09", codes)

    def test_missing_negative_prompt_fails(self):
        text = read("assets-good.md").replace(
            "- 负面提示词：multiple people, different outfits, text, logo, watermark, beauty filter, plastic skin, studio softbox lighting, front-facing glamour pose",
            "")
        codes = failed_codes(self.lint(text))
        self.assertIn("A07", codes)

    def test_missing_anchor_type_fails(self):
        text = read("assets-good.md").replace("- 类型：关键状态锚点图", "- 类型：随便")
        codes = failed_codes(self.lint(text))
        self.assertIn("A05", codes)


class TestVideoLint(unittest.TestCase):
    """视频生成提示词校验器"""

    def lint(self, text):
        p = os.path.join(FIX, "_tmp_video.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        try:
            return lint_video_prompts.lint(p, os.path.join(FIX, "assets-good.md"), 45.0)
        finally:
            os.remove(p)

    def test_good_passes(self):
        res = self.lint(read("video-prompts-good.md"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_ref_not_cited_in_body_fails(self):
        text = read("video-prompts-good.md").replace("沿用 @图1 的服装细节", "沿用参考图的服装细节")
        text = text.replace("沿用 @图1 的脸型", "沿用参考图的脸型")
        text = text.replace("沿用 @图1 的脸型与服装", "沿用参考图的脸型与服装")
        text = text.replace("沿用 @图1 的手部与袖口", "沿用参考图的手部与袖口")
        codes = failed_codes(self.lint(text))
        self.assertIn("V05", codes)

    def test_orphan_ref_fails(self):
        text = read("video-prompts-good.md").replace("参考图：@图1, @图2", "参考图：@图1, @图9")
        codes = failed_codes(self.lint(text))
        self.assertIn("V11", codes)

    def test_timeline_gap_fails(self):
        text = read("video-prompts-good.md").replace("[5.0-7.5s]", "[5.5-7.5s]")
        codes = failed_codes(self.lint(text))
        self.assertIn("V06", codes)

    def test_missing_style_transition_fails(self):
        text = read("video-prompts-good.md").replace(
            "26s-35.5s 延续 35mm 电影胶片感（高反差侧逆光、真实皮肤毛孔、轻微胶片颗粒、非 CG 无磨皮）；"
            "35.5s 落地瞬间画质过渡：一镜之内硬切为 iPhone 手机手持直拍探店质感"
            "（自然暖光、轻微手抖、真实环境光、无滤镜、生活化构图），不要渐变、不要溶解。",
            "26s-45s 全段保持同一画质。")
        codes = failed_codes(self.lint(text))
        self.assertTrue({"V09", "V10"} & codes)

    def test_missing_guide_fails(self):
        text = read("video-prompts-good.md").split("=== 剪辑卡点指南 ===")[0]
        codes = failed_codes(self.lint(text))
        self.assertIn("V12", codes)

    def test_missing_9_16_fails(self):
        text = read("video-prompts-good.md").replace(
            "【整体风格】9:16 竖屏，无字幕，无任何画面文字，手持跟拍震动感，高速快门动态模糊，35mm",
            "【整体风格】无字幕，无任何画面文字，手持跟拍震动感，高速快门动态模糊，35mm")
        codes = failed_codes(self.lint(text))
        self.assertIn("V04", codes)

    def test_missing_ref_row_fails(self):
        text = read("video-prompts-good.md").replace("参考图：@图1, @图2\n", "")
        codes = failed_codes(self.lint(text))
        self.assertIn("V03", codes)


class TestMatchParams(unittest.TestCase):
    """auto 匹配表"""

    def test_known_type_resolves(self):
        r = match_params.build("火锅", 3, seed=1)
        self.assertEqual(r["source"], "exact")
        self.assertFalse(r["is_default"])
        self.assertEqual(len(r["candidates"]), 3)

    def test_alias_resolves(self):
        r = match_params.build("社区咖啡店", 3, seed=1)
        self.assertFalse(r["is_default"])
        self.assertTrue(r["source"].startswith("alias"))

    def test_unknown_type_falls_back(self):
        r = match_params.build("量子纠缠实验室", 3, seed=1)
        self.assertTrue(r["is_default"])
        self.assertEqual(len(r["candidates"]), 3)

    def test_seed_is_reproducible(self):
        a = match_params.build("咖啡", 3, seed=42)
        b = match_params.build("咖啡", 3, seed=42)
        self.assertEqual(a["candidates"], b["candidates"])

    def test_every_type_has_all_three_fields(self):
        for key, v in match_params.TABLE.items():
            for field in ("protagonists", "danger_scenes", "reversal_props"):
                self.assertTrue(v.get(field), f"{key} 缺 {field}")


if __name__ == "__main__":
    unittest.main()
