import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from alien_check import check, check_nova

GOOD = pathlib.Path(__file__).resolve().parents[1].joinpath(
    "examples/sample-jingdian-chuchen.md").read_text(encoding="utf-8")


def test_sample_passes():
    errors, warnings, segs = check(GOOD, "静电除尘掸")
    assert errors == [], errors
    assert len(segs) == 6


def test_product_too_early_fails():
    bad = GOOD.replace("鸡毛掸子痛点", "静电除尘掸痛点")
    errors, _, _ = check(bad, "静电除尘掸")
    assert any("too early" in e for e in errors)


def test_banned_word_fails():
    errors, _, _ = check(GOOD + "\n根治灰尘", "静电除尘掸")
    assert any("banned" in e for e in errors)


def test_missing_platform_ai_declaration_fails():
    bad = GOOD.replace("内容由AI生成", "直接发布")
    errors, _, _ = check(bad, "静电除尘掸")
    assert any("platform AI declaration" in e for e in errors)


def test_burned_in_ai_label_fails():
    bad = GOOD + "\n组装：AI生成标注全程（左上角）"
    errors, _, _ = check(bad, "静电除尘掸")
    assert any("burned-in AI label banned" in e for e in errors)


def test_fast_dialogue_fails():
    bad = GOOD.replace("扫！扫！扫！你大扫除的方法全错了！",
                       "扫扫扫你大扫除的方法全错了家家户户都这样扫了这么多年全是错的错的错的")
    errors, _, _ = check(bad, "静电除尘掸")
    assert any("too fast" in e for e in errors)


def test_nova_cow_script_warns_height_and_number():
    cow = (pathlib.Path(__file__).resolve().parents[3] /
           "alien-commerce/nova-tiktok/ep-cow/script-draft.md")
    if not cow.exists():
        return
    errors, warnings = check_nova(cow.read_text(encoding="utf-8"))
    assert errors == [], errors
    assert any("height lock" in w for w in warnings)


def test_nova_missing_question_fails():
    errors, _ = check_nova("Nova explains cows. 微观世界。截图保存。")
    assert any("rhetorical question" in e for e in errors)
