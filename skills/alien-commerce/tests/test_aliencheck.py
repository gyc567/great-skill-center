#!/usr/bin/env python3
"""alien-commerce 机械校验器的正反例双向测试。

原则：正例必须 PASS，反例必须 FAIL。只测正例的校验器等于没测。
"""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from aliencheck import (  # noqa: E402
    check_claims,
    check_package,
    check_script,
    parse_claims,
    parse_srt,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

GOOD_SCRIPT = """# 外星人科普剧情带货脚本卡

## 1. 选品与知识点

- 商品：麦饭石不粘炒锅（家用厨房锅具，30 厘米口径）
- 科普知识点：低表面能涂层为什么能让液体滚下去
- 目标时长：60秒
- 平台：抖音

## 2. 剧情设定

- 外星人身份：诺瓦，来自半人马座
- 反差误解：以为是反重力场

## 3. 台词脚本

### 钩子（0-3秒）

台词：外星人炒菜，蛋自己滑下了。
画面：俯拍特写。

### 外星设定

台词：我是来自半人马座的诺瓦，任务是记录地球人的日常科技。
画面：中景。

### 反差误解

台词：按照我们星球的常识，能让物体自己滑走的，只有反重力场。
画面：想象画面。

台词：我申请升级装备！
画面：举手。

### 真相科普

结论：PTFE 涂层表面张力极低，水在其上的接触角约 110-120 度，表现为不润湿。
依据：PTFE 表面张力约 18.5 mN/m，接触角大于 90 度即不润湿。
台词：真相是，这个锅的涂层表面极不亲水，水滴在上面会缩成球。
画面：微距。

台词：接触角大约120度，所以油和蛋只能滚下去。
画面：示意图。

### 证据

台词：看，同样一滴水，在普通锅里摊成一片，
画面：分屏。

台词：在不粘锅上缩成一颗小球。
画面：特写。

### 商品带出

台词：所以挑不粘锅，看的不是贵不贵，而是涂层接触角够不够大；
画面：产品实拍。

台词：这款30厘米口径的麦饭石不粘锅，
画面：正面。

台词：官方标称260度空烧没问题。
画面：参数角标。

### 行动指令

台词：想要的话，点下方链接，30厘米口径家里灶台放得下。
画面：购物车。

### 免责

台词：不粘锅仍需按说明控制火候使用，涂层磨损请及时更换；
画面：提示图标。

台词：以上是工艺科普，不构成选购承诺。
画面：角标。

## 4. 科普事实

- 结论：PTFE 涂层表面张力极低，水在其上的接触角约 110-120 度，表现为不润湿。
  依据：PTFE 表面张力约 18.5 mN/m。
  来源：材料表面与界面教材接触角章节。
  状态：可核验

## 5. 分镜与提示词

- 镜1（0-2.4秒）俯拍微距，冷白顶光，竖屏 9:16，AI 生成
- 镜2（2.4-8秒）中景，暖调厨房光，AI 生成

## 6. 红线检查

- 所有画面为 AI 生成，已按平台要求标注 AIGC。
- 音乐、字体使用平台商用授权素材，无搬运、无第三方 Logo。
"""

GOOD_CLAIMS = """# 科普事实卡

- 结论：PTFE 涂层表面张力极低，水在其上的接触角约 110-120 度，表现为不润湿。
  依据：PTFE 表面张力约 18.5 mN/m，接触角大于 90 度即不润湿。
  来源：材料表面与界面教材接触角章节。
  状态：可核验
"""

SENSITIVE_SCRIPT = GOOD_SCRIPT.replace(
    "- 商品：麦饭石不粘炒锅（家用厨房锅具，30 厘米口径）",
    "- 商品：家用减肥保健仪",
)


def _write_package(directory, srt=None, script=None, copy_text=None, tags=None):
    """搭一个最小发布包。"""
    script = script if script is not None else """# 脚本卡

## 1. 选品与知识点

- 商品：不粘锅
- 目标时长：20秒

## 2. 剧情设定

- 外星人身份：诺瓦

## 3. 台词脚本

### 钩子（0-3秒）

台词：外星人炒菜，蛋自己滑下了。
"""
    srt = srt if srt is not None else _make_srt(8, 2.5)
    copy_text = copy_text if copy_text is not None else "外星人炒菜，蛋为什么滑下去？#不粘锅 #科普 #AI生成"
    tags = tags if tags is not None else "#不粘锅\n#科普\n#外星人视角\n"
    files = {
        "script.md": script,
        "claims.md": GOOD_CLAIMS,
        "subtitle.srt": srt,
        "video.mp4": "fake-mp4",
        "cover.jpg": "fake-jpg",
        "copy.md": copy_text,
        "tags.txt": tags,
    }
    for name, content in files.items():
        with open(os.path.join(directory, name), "w", encoding="utf-8") as handle:
            handle.write(content)
    return directory


def _make_srt(count, seconds_each, start=0.0, index_offset=0, text="外星人炒菜，蛋自己滑下了。"):
    def ts(sec):
        ms = int(round(sec * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return "%02d:%02d:%02d,%03d" % (h, m, s, ms)

    out = []
    t = start
    for i in range(count):
        out.append("%d\n%s --> %s\n%s\n" % (i + 1 + index_offset, ts(t), ts(t + seconds_each), text))
        t += seconds_each
    return "\n".join(out)


class TestScriptPositive(unittest.TestCase):
    def test_good_script_passes(self):
        errors, _ = check_script(GOOD_SCRIPT)
        self.assertEqual(errors, [], "正例不该有错误：%s" % errors)

    def test_good_script_with_claims_passes(self):
        errors, _ = check_script(GOOD_SCRIPT, GOOD_CLAIMS)
        self.assertEqual(errors, [], "正例不该有错误：%s" % errors)

    def test_sensitive_category_with_disclaimer_passes(self):
        errors, _ = check_script(SENSITIVE_SCRIPT)
        self.assertEqual(errors, [], "带免责的敏感品类应通过：%s" % errors)

    def test_redline_word_listed_in_check_section_does_not_fail(self):
        """红线检查段里列举违规词做自查，不算违规。"""
        text = GOOD_SCRIPT.replace(
            "- 音乐、字体使用平台商用授权素材，无搬运、无第三方 Logo。",
            "- 音乐、字体使用平台商用授权素材，无搬运、无第三方 Logo。\n- 全文没有出现「100%有效」这类表述。",
        )
        errors, _ = check_script(text)
        self.assertEqual(errors, [], "自查列举不该被判违规：%s" % errors)


class TestScriptNegative(unittest.TestCase):
    def test_missing_section_fails(self):
        text = GOOD_SCRIPT.replace("## 5. 分镜与提示词", "## 5. 别的段落")
        errors, _ = check_script(text)
        self.assertTrue(any("分镜与提示词" in e for e in errors))

    def test_missing_beat_fails(self):
        start = GOOD_SCRIPT.index("### 证据\n")
        end = GOOD_SCRIPT.index("### 商品带出\n")
        text = GOOD_SCRIPT[:start] + GOOD_SCRIPT[end:]
        errors, _ = check_script(text)
        self.assertTrue(any("证据" in e for e in errors))

    def test_beats_out_of_order_fails(self):
        text = GOOD_SCRIPT.replace(
            "### 商品带出\n",
            "### 商品带出\n",
        )
        # 把「行动指令」整段挪到「商品带出」前面
        block = ("### 行动指令\n\n台词：想要的话，点下方链接，30厘米口径家里灶台放得下。\n"
                 "画面：购物车。\n\n")
        text = GOOD_SCRIPT.replace(block, "")
        text = text.replace("### 商品带出\n", block + "### 商品带出\n")
        errors, _ = check_script(text)
        self.assertTrue(any("顺序" in e for e in errors))

    def test_slow_hook_fails(self):
        text = GOOD_SCRIPT.replace("### 钩子（0-3秒）", "### 钩子（0-8秒）")
        errors, _ = check_script(text)
        self.assertTrue(any("3 秒" in e or "钩子" in e for e in errors))

    def test_long_hook_copy_fails(self):
        text = GOOD_SCRIPT.replace(
            "台词：外星人炒菜，蛋自己滑下了。\n画面：俯拍特写。",
            "台词：外星人第一次来到地球就看见地球人炒菜，锅里的蛋居然自己滑了下来。\n画面：俯拍特写。",
        )
        errors, _ = check_script(text)
        self.assertTrue(any("钩子台词" in e for e in errors))

    def test_missing_conclusion_fails(self):
        text = GOOD_SCRIPT.replace(
            "结论：PTFE 涂层表面张力极低，水在其上的接触角约 110-120 度，表现为不润湿。\n", "")
        errors, _ = check_script(text)
        self.assertTrue(any("结论" in e for e in errors))

    def test_missing_reason_fails(self):
        text = GOOD_SCRIPT.replace(
            "依据：PTFE 表面张力约 18.5 mN/m，接触角大于 90 度即不润湿。\n", "")
        errors, _ = check_script(text)
        self.assertTrue(any("依据" in e for e in errors))

    def test_placeholder_reason_fails(self):
        text = GOOD_SCRIPT.replace(
            "依据：PTFE 表面张力约 18.5 mN/m，接触角大于 90 度即不润湿。",
            "依据：待补充")
        errors, _ = check_script(text)
        self.assertTrue(any("占位符" in e for e in errors))

    def test_duration_mismatch_fails(self):
        text = GOOD_SCRIPT.replace("- 目标时长：60秒", "- 目标时长：20秒")
        errors, _ = check_script(text)
        self.assertTrue(any("台词时长" in e for e in errors))

    def test_hard_redline_fails(self):
        text = GOOD_SCRIPT.replace(
            "台词：所以挑不粘锅，看的不是贵不贵，而是涂层接触角够不够大；",
            "台词：所以挑不粘锅，100%有效，回头客都说好；")
        errors, _ = check_script(text)
        self.assertTrue(any("红线" in e for e in errors))

    def test_absolute_superlative_in_script_fails(self):
        text = GOOD_SCRIPT.replace(
            "台词：官方标称260度空烧没问题。", "台词：这是全网第一的不粘锅。")
        errors, _ = check_script(text)
        self.assertTrue(any("红线词" in e for e in errors))

    def test_false_authority_fails(self):
        text = GOOD_SCRIPT.replace(
            "台词：官方标称260度空烧没问题。", "台词：专家称这是最好的不粘锅。")
        errors, _ = check_script(text)
        self.assertTrue(any("红线词" in e for e in errors))

    def test_sensitive_category_without_disclaimer_fails(self):
        text = SENSITIVE_SCRIPT.replace("以上是工艺科普，不构成选购承诺。", "以上是工艺科普。")
        errors, _ = check_script(text)
        self.assertTrue(any("敏感品类" in e for e in errors))

    def test_missing_aigc_marker_fails(self):
        text = GOOD_SCRIPT.replace(
            "- 所有画面为 AI 生成，已按平台要求标注 AIGC。", "- 画面已完成。")
        errors, _ = check_script(text)
        self.assertTrue(any("AIGC" in e for e in errors))

    def test_missing_license_statement_fails(self):
        text = GOOD_SCRIPT.replace(
            "- 音乐、字体使用平台商用授权素材，无搬运、无第三方 Logo。", "- 素材已处理。")
        errors, _ = check_script(text)
        self.assertTrue(any("授权" in e for e in errors))

    def test_conclusion_not_in_claims_card_fails(self):
        errors, _ = check_script(GOOD_SCRIPT, GOOD_CLAIMS.replace(
            "PTFE 涂层表面张力极低", "石墨烯涂层表面张力极低"))
        self.assertTrue(any("出处" in e for e in errors))

    def test_unverified_conclusion_in_script_fails(self):
        claims = GOOD_CLAIMS.replace("状态：可核验", "状态：待核验")
        errors, _ = check_script(GOOD_SCRIPT, claims)
        self.assertTrue(any("待核验" in e for e in errors))


class TestClaims(unittest.TestCase):
    def test_good_claims_pass(self):
        errors, _ = check_claims(GOOD_CLAIMS)
        self.assertEqual(errors, [], "正例不该有错误：%s" % errors)

    def test_good_claims_with_script_pass(self):
        errors, _ = check_claims(GOOD_CLAIMS, GOOD_SCRIPT)
        self.assertEqual(errors, [], "正例不该有错误：%s" % errors)

    def test_empty_card_fails(self):
        errors, _ = check_claims("# 科普事实卡\n\n暂时没有内容。\n")
        self.assertTrue(any("没有任何事实条目" in e for e in errors))

    def test_missing_field_fails(self):
        errors, _ = check_claims("- 结论：某结论\n  依据：某依据\n")
        self.assertTrue(any("来源" in e or "状态" in e for e in errors))

    def test_placeholder_source_fails(self):
        errors, _ = check_claims(GOOD_CLAIMS.replace(
            "来源：材料表面与界面教材接触角章节。", "来源：待补充"))
        self.assertTrue(any("占位符" in e for e in errors))

    def test_bad_status_fails(self):
        errors, _ = check_claims(GOOD_CLAIMS.replace("状态：可核验", "状态：好像对的"))
        self.assertTrue(any("状态" in e for e in errors))

    def test_number_without_unit_fails(self):
        errors, _ = check_claims("- 结论：接触角大约 110。\n  依据：实验测量。\n"
                                 "  来源：教材。\n  状态：可核验\n")
        self.assertTrue(any("单位" in e for e in errors))

    def test_number_with_unit_passes(self):
        errors, _ = check_claims("- 结论：接触角大约 110 度。\n  依据：实验测量。\n"
                                 "  来源：教材。\n  状态：可核验\n")
        self.assertEqual(errors, [])

    def test_range_with_unit_passes(self):
        errors, _ = check_claims("- 结论：接触角约 110-120 度。\n  依据：实验测量。\n"
                                 "  来源：教材。\n  状态：可核验\n")
        self.assertEqual(errors, [])

    def test_redline_in_conclusion_fails(self):
        errors, _ = check_claims("- 结论：它能根治所有问题。\n  依据：实验测量。\n"
                                 "  来源：教材。\n  状态：可核验\n")
        self.assertTrue(any("红线" in e for e in errors))

    def test_parse_claims_reads_all_fields(self):
        entries = parse_claims(GOOD_CLAIMS)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["状态"], "可核验")
        self.assertIn("教材", entries[0]["来源"])


class TestPackage(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="alien-pkg-")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_good_package_passes(self):
        _write_package(self.dir)
        errors, _ = check_package(self.dir)
        self.assertEqual(errors, [], "正例不该有错误：%s" % errors)

    def test_missing_file_fails(self):
        _write_package(self.dir)
        os.remove(os.path.join(self.dir, "cover.jpg"))
        errors, _ = check_package(self.dir)
        self.assertTrue(any("cover.jpg" in e for e in errors))

    def test_empty_file_fails(self):
        _write_package(self.dir)
        open(os.path.join(self.dir, "video.mp4"), "w").close()
        errors, _ = check_package(self.dir)
        self.assertTrue(any("空文件" in e for e in errors))

    def test_srt_index_not_continuous_fails(self):
        _write_package(self.dir, srt=_make_srt(8, 2.5).replace("2\n", "5\n"))
        errors, _ = check_package(self.dir)
        self.assertTrue(any("序号" in e for e in errors))

    def test_srt_cue_too_long_fails(self):
        _write_package(self.dir, srt=_make_srt(8, 7.0))
        errors, _ = check_package(self.dir)
        self.assertTrue(any("6 秒" in e for e in errors))

    def test_srt_total_duration_mismatch_fails(self):
        _write_package(self.dir, srt=_make_srt(8, 1.0))
        errors, _ = check_package(self.dir)
        self.assertTrue(any("总时长" in e for e in errors))

    def test_srt_redline_word_fails(self):
        _write_package(self.dir, srt=_make_srt(8, 2.5, text="这是100%有效的不粘锅。"))
        errors, _ = check_package(self.dir)
        self.assertTrue(any("红线" in e for e in errors))

    def test_too_few_tags_fails(self):
        _write_package(self.dir, tags="#不粘锅\n#科普\n")
        errors, _ = check_package(self.dir)
        self.assertTrue(any("话题标签" in e for e in errors))

    def test_tag_without_hash_fails(self):
        _write_package(self.dir, tags="不粘锅\n#科普\n#外星人视角\n")
        errors, _ = check_package(self.dir)
        self.assertTrue(any("# 开头" in e for e in errors))

    def test_copy_too_long_fails(self):
        _write_package(self.dir, copy_text="外星人炒菜" + "啊" * 70 + " #科普 #AI生成")
        errors, _ = check_package(self.dir)
        self.assertTrue(any("60 字" in e for e in errors))

    def test_copy_without_aigc_marker_fails(self):
        _write_package(self.dir, copy_text="外星人炒菜，蛋为什么滑下去？#不粘锅 #科普")
        errors, _ = check_package(self.dir)
        self.assertTrue(any("AIGC" in e for e in errors))

    def test_missing_directory_fails(self):
        errors, _ = check_package(os.path.join(self.dir, "nope"))
        self.assertTrue(any("不存在" in e for e in errors))


class TestSrtParser(unittest.TestCase):
    def test_valid_srt_parses(self):
        cues = parse_srt(_make_srt(3, 2.0))
        self.assertEqual(len(cues), 3)
        self.assertEqual(cues[0][0], 1)
        self.assertAlmostEqual(cues[0][1], 0.0, places=3)
        self.assertAlmostEqual(cues[0][2], 2.0, places=3)

    def test_broken_srt_returns_none(self):
        self.assertIsNone(parse_srt("1\nnot a timestamp\n字幕\n"))


class TestShippedExamples(unittest.TestCase):
    """仓库里自带的示例必须过自己的校验器 —— 示例坏了别人第一个踩。"""

    def test_example_script_passes(self):
        with open(os.path.join(ROOT, "examples", "script.example.md"), encoding="utf-8") as handle:
            text = handle.read()
        with open(os.path.join(ROOT, "examples", "claims.example.md"), encoding="utf-8") as handle:
            claims = handle.read()
        errors, _ = check_script(text, claims)
        self.assertEqual(errors, [], "示例脚本应通过：%s" % errors)

    def test_example_claims_pass(self):
        with open(os.path.join(ROOT, "examples", "claims.example.md"), encoding="utf-8") as handle:
            claims = handle.read()
        with open(os.path.join(ROOT, "examples", "script.example.md"), encoding="utf-8") as handle:
            script = handle.read()
        errors, _ = check_claims(claims, script)
        self.assertEqual(errors, [], "示例事实卡应通过：%s" % errors)

    def test_example_package_passes(self):
        errors, _ = check_package(os.path.join(ROOT, "examples", "publish-package"))
        self.assertEqual(errors, [], "示例发布包应通过：%s" % errors)


if __name__ == "__main__":
    unittest.main()
