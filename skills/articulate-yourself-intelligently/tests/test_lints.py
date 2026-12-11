#!/usr/bin/env python3
"""双向验证：正例必须 PASS，改坏的正例必须 FAIL。

运行：
    python3 -m unittest discover -s tests -v
"""

import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
FIX = os.path.join(HERE, "fixtures")
sys.path.insert(0, SCRIPTS)

import lint_album  # noqa: E402
import lint_draft  # noqa: E402


def read(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as f:
        return f.read()


def read_json(name):
    return json.loads(read(name))


def failed_codes(res):
    return {code for code, _, ok, _ in res.rows if not ok}


class Base(unittest.TestCase):
    def lint_text(self, text, framework):
        p = os.path.join(FIX, "_tmp_draft.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        try:
            res = lint_draft.Result()
            sections = lint_draft.parse_h2(text)
            lint_draft.lint_common(text, res)
            if framework == "micro":
                lint_draft.lint_micro(sections, res)
            elif framework == "pyramid":
                lint_draft.lint_pyramid(sections, res)
            else:
                lint_draft.lint_synthesis(text, sections, res)
            return res
        finally:
            if os.path.exists(p):
                os.remove(p)


class TestAlbumLint(Base):
    def lint(self, data):
        return lint_album.lint_album(data)

    def test_good_passes(self):
        res = self.lint(read_json("album-good.json"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_too_few_ideas_fails(self):
        d = read_json("album-good.json")
        d["ideas"] = d["ideas"][:5]
        self.assertIn("A02", failed_codes(self.lint(d)))

    def test_too_many_ideas_fails(self):
        d = read_json("album-good.json")
        extra = copy.deepcopy(d["ideas"])
        for i, x in enumerate(extra):
            x["id"] = f"X{i}"
            x["claim"] = f"另一条完全不同的主张关于{i}号议题与方法论演进"
        d["ideas"].extend(extra)
        self.assertIn("A02", failed_codes(self.lint(d)))

    def test_missing_field_fails(self):
        d = read_json("album-good.json")
        del d["ideas"][0]["proof"]
        self.assertIn("A03", failed_codes(self.lint(d)))

    def test_long_claim_fails(self):
        d = read_json("album-good.json")
        claim = "这是一个长得念都念不完、远超四十个字上限的核心主张，一口气根本读不下来，而且句子里塞满了重复的修饰语"
        self.assertGreater(lint_album.char_count(claim), 40)
        d["ideas"][0]["claim"] = claim
        self.assertIn("A04", failed_codes(self.lint(d)))

    def test_thin_why_fails(self):
        d = read_json("album-good.json")
        d["ideas"][0]["why"] = "很重要。"
        self.assertIn("A05", failed_codes(self.lint(d)))

    def test_placeholder_proof_fails(self):
        d = read_json("album-good.json")
        d["ideas"][0]["proof"] = "暂无"
        self.assertIn("A06", failed_codes(self.lint(d)))

    def test_negative_proof_is_not_placeholder(self):
        d = read_json("album-good.json")
        d["ideas"][0]["proof"] = "连续三个月无新增粉丝，复盘后定位到选题过于发散。"
        res = self.lint(d)
        self.assertNotIn("A06", failed_codes(res))

    def test_narrow_domain_fails(self):
        d = read_json("album-good.json")
        d["ideas"][0]["connects_to"] = ["写作"]
        self.assertIn("A07", failed_codes(self.lint(d)))

    def test_duplicate_ideas_fails(self):
        d = read_json("album-good.json")
        d["ideas"][1] = copy.deepcopy(d["ideas"][0])
        d["ideas"][1]["id"] = "I09"
        self.assertIn("A08", failed_codes(self.lint(d)))


class TestMicroLint(Base):
    def lint(self, text):
        return self.lint_text(text, "micro")

    def test_good_passes(self):
        res = self.lint(read("micro-good.md"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_missing_amplify_fails(self):
        text = read("micro-good.md").split("## Amplify")[0] + "## Solution\n先建专辑再写。\n"
        self.assertIn("M01", failed_codes(self.lint(text)))

    def test_amplify_without_cost_fails(self):
        text = read("micro-good.md").replace(
            "时间花出去，账号没留下任何可复用的资产，纯属浪费。",
            "账号每天照常更新，只是还在原地踏步。")
        self.assertIn("M03", failed_codes(self.lint(text)))

    def test_vague_solution_fails(self):
        text = read("micro-good.md").replace(
            "先建一个九条观点的专辑，每篇从里面挑一条展开。先写推理再写句子，停止每次从零开始。",
            "凡事都有两面性，看开一点就好。")
        self.assertIn("M04", failed_codes(self.lint(text)))

    def test_unfilled_placeholder_fails(self):
        text = read("micro-good.md").replace("去年我每周", "在{location}我每周")
        self.assertIn("G01", failed_codes(self.lint(text)))

    def test_ai_slop_fails(self):
        text = read("micro-good.md").replace("这不是文笔差", "这是颠覆认知的底层逻辑，非常震撼")
        self.assertIn("G02", failed_codes(self.lint(text)))


class TestPyramidLint(Base):
    def lint(self, text):
        return self.lint_text(text, "pyramid")

    def test_good_passes(self):
        res = self.lint(read("pyramid-good.md"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_conclusion_at_end_fails(self):
        text = read("pyramid-good.md")
        parts = text.split("## Main Idea")
        idea, rest = parts[1].split("## Arguments")
        moved = rest.split("## Evidence")[0] + "## Evidence" + rest.split("## Evidence")[1] + "\n## Main Idea" + idea
        self.assertIn("P01", failed_codes(self.lint(moved)))

    def test_only_two_arguments_fails(self):
        text = read("pyramid-good.md")
        head, rest = text.split("### 3.")
        _, tail = rest.split("## Evidence")
        text = head + "## Evidence" + tail
        self.assertIn("P03", failed_codes(self.lint(text)))

    def test_thin_argument_body_fails(self):
        text = read("pyramid-good.md").replace(
            "句子再漂亮，没有判断撑腰，读者看完只会觉得\"话挺多，什么都没说\"。", "同上。")
        self.assertIn("P04", failed_codes(self.lint(text)))

    def test_vague_evidence_fails(self):
        text = read("pyramid-good.md").replace(
            "我自己的账号做了三十天对照：改观点库写法的十篇，平均读完率 54%，之前随机选题的十篇只有 37%，差出 17 个百分点。",
            "很多人都这样，大家应该都懂。")
        self.assertIn("P06", failed_codes(self.lint(text)))


class TestSynthesisLint(Base):
    def lint(self, text):
        return self.lint_text(text, "synthesis")

    def test_good_passes(self):
        res = self.lint(read("synthesis-good.md"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{failed_codes(res)}")

    def test_missing_cross_domain_fails(self):
        text = read("synthesis-good.md").split("## Cross-Domain")[0] + \
            "## Unique Solution\n1. 一\n2. 二\n3. 三\n"
        self.assertIn("Y01", failed_codes(self.lint(text)))

    def test_cross_domain_without_mapping_fails(self):
        text = read("synthesis-good.md")
        start = text.index("跨域概念：")
        end = text.index("## Unique Solution")
        text = text[:start] + "物理学里有个概念叫熵，就是混乱度。我们要减少混乱。\n\n" + text[end:]
        self.assertIn("Y04", failed_codes(self.lint(text)))

    def test_too_few_steps_fails(self):
        text = read("synthesis-good.md")
        idx = text.index("## Unique Solution")
        text = text[:idx] + "## Unique Solution\n1. 坚持，保持自律。\n"
        self.assertIn("Y05", failed_codes(self.lint(text)))

    def test_single_lead_type_fails(self):
        text = read("synthesis-good.md")
        text = text.replace("你缺的是自律吗？", "").replace("每天平均有 47 分钟花在\"随手看一下\"上",
                                                            "时间都被刷手机占掉了")
        text = text.replace("分心就像往漏水的桶里倒水，你倒得再卖力，桶也不会满。", "分心会消耗精力。")
        res = self.lint(text)
        self.assertIn("Y06", failed_codes(res))


if __name__ == "__main__":
    unittest.main()
