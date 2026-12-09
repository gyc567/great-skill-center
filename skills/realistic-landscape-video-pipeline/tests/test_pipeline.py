#!/usr/bin/env python3
"""校验器双向验证 + ffmpeg 端到端实跑。

三条腿：
  1. 正例必须 PASS
  2. 改坏的正例必须 FAIL（逐条）
  3. 真跑一遍 ffmpeg：合成 6 段假素材 → 剪辑 → 验收，
     并用「原帖那版有 bug 的命令」做对照，验证 F09 真的抓得住。

运行：
    python3 -m unittest discover -s tests -v
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "scripts")
FIX = os.path.join(HERE, "fixtures")
sys.path.insert(0, SCRIPTS)

import config  # noqa: E402
import lint_prompts  # noqa: E402
import plan as plan_mod  # noqa: E402
import seam_cut  # noqa: E402
import verify_final  # noqa: E402


def read(name):
    with open(os.path.join(FIX, name), encoding="utf-8") as f:
        return f.read()


class Base(unittest.TestCase):
    def failed(self, res):
        return {code for code, _, ok, _ in res.rows if not ok}


class TestMasterLint(Base):
    def lint(self, text, **kw):
        args = type("A", (), dict(kw))()
        res = lint_prompts.Result()
        return lint_prompts.lint_master(text, args, res)

    def good_args(self):
        return dict(
            location="Lauterbrunnen, Switzerland",
            time="6:48 AM right after a light overnight rain",
            palette="湿绿,板岩灰,深褐老木,冷白晨雾",
            imperfections="muddy puddles,uneven fence posts,stray weeds,faint lens haze",
        )

    def test_good_passes(self):
        res = self.lint(read("master-good.txt"), **self.good_args())
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{self.failed(res)}")

    def test_unfilled_placeholder_fails(self):
        text = read("master-good.txt").replace("Lauterbrunnen, Switzerland", "{location}")
        res = self.lint(text, **self.good_args())
        self.assertIn("M05", self.failed(res))

    def test_missing_size_fails(self):
        text = read("master-good.txt").replace("1152x2048", "high resolution")
        res = self.lint(text, **self.good_args())
        self.assertIn("M01", self.failed(res))

    def test_missing_exclude_fails(self):
        text = read("master-good.txt").replace("Exclude HDR glow,", "Keep")
        res = self.lint(text, **self.good_args())
        self.assertIn("M04", self.failed(res))

    def test_missing_palette_term_fails(self):
        text = read("master-good.txt").replace("cool white morning mist (冷白晨雾)", "cool white haze")
        res = self.lint(text, **self.good_args())
        self.assertIn("M09", self.failed(res))

    def test_vague_time_fails(self):
        text = read("master-good.txt").replace("6:48 AM right after a light overnight rain",
                                              "in the morning")
        res = self.lint(text, **self.good_args())
        self.assertIn("M08", self.failed(res))

    def test_missing_imperfection_fails(self):
        text = read("master-good.txt").replace("stray weeds, ", "")
        res = self.lint(text, **self.good_args())
        self.assertIn("M10", self.failed(res))


class TestDupLint(Base):
    def lint(self, text, expect=3):
        args = type("A", (), dict(expect=expect))()
        res = lint_prompts.Result()
        return lint_prompts.lint_dup(text, args, res)

    def test_good_passes(self):
        res = self.lint(read("dup-good.txt"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{self.failed(res)}")

    def test_missing_anchor_fails(self):
        text = read("dup-good.txt").replace(config.DUP_ANCHOR, "Based on the master")
        res = self.lint(text)
        self.assertIn("D02", self.failed(res))

    def test_missing_noborder_fails(self):
        text = read("dup-good.txt").replace(config.DUP_NOBORDER, "cleanly separated")
        res = self.lint(text)
        self.assertIn("D04", self.failed(res))

    def test_wrong_group_count_fails(self):
        text = read("dup-good.txt").split("## DUP 2")[0]
        res = self.lint(text, expect=3)
        self.assertIn("D01", self.failed(res))


class TestShotsLint(Base):
    def lint(self, text, expect=6):
        args = type("A", (), dict(expect=expect))()
        res = lint_prompts.Result()
        return lint_prompts.lint_shots(text, args, res)

    def test_good_passes(self):
        res = self.lint(read("shots-good.txt"))
        self.assertEqual(res.failed, 0, f"正例不该 FAIL：{self.failed(res)}")

    def test_missing_anchor_fails(self):
        text = read("shots-good.txt").replace(
            "starting exactly from Reference Frame 3", "continuing the scene")
        res = self.lint(text)
        self.assertIn("S03a", self.failed(res))

    def test_missing_blacklist_fails(self):
        text = read("shots-good.txt").replace(
            "No music, no voiceover, no captions, no on-screen text.", "")
        res = self.lint(text)
        self.assertIn("S02d", self.failed(res))

    def test_missing_physics_lock_fails(self):
        text = read("shots-good.txt").replace("CAMERA & PHYSICS LOCK", "Camera notes")
        res = self.lint(text)
        self.assertIn("S01b", self.failed(res))

    def test_single_sound_source_fails(self):
        text = read("shots-good.txt").replace(
            "Pure authentic natural ambient sound only: gentle open-air mountain breeze, "
            "faint distant waterfall hush, and two distant morning songbirds.",
            "Pure authentic natural ambient sound only: gentle open-air mountain breeze.")
        res = self.lint(text)
        self.assertIn("S01f", self.failed(res))

    def test_wrong_shot_count_fails(self):
        text = read("shots-good.txt").split("## SHOT 6")[0]
        res = self.lint(text, expect=6)
        self.assertIn("S02", self.failed(res))


class TestPlan(unittest.TestCase):
    def test_duration_sum(self):
        self.assertAlmostEqual(config.total_duration(), 32.0, places=3)

    def test_command_has_all_joins(self):
        cmd, fc = plan_mod.build_filter()
        self.assertEqual(fc.count("acrossfade=d=0.6"), 5)
        self.assertIn("concat=n=6:v=1:a=0", fc)
        self.assertIn("atrim=0:32.0", fc)

    def test_audio_offsets_compensate_crossfade(self):
        """原帖 bug 的正解：后面每段音频要多留 0.6s，否则结尾短 3 秒。"""
        _, fc = plan_mod.build_filter()
        d = config.SHOT_DURATIONS
        self.assertIn(f"[0:a]atrim=0:{d[0]},", fc)              # 首段不补
        self.assertIn(f"[1:a]atrim=0:{round(d[1] + 0.6, 3)},", fc)  # 第二段 +0.6
        self.assertIn(f"[5:a]atrim=0:{round(d[5] + 0.6, 3)},", fc)  # 末段 +0.6

    def test_audio_after_crossfade_equals_video(self):
        src = [config.SHOT_DURATIONS[0]] + [x + config.AUDIO_CROSSFADE
                                            for x in config.SHOT_DURATIONS[1:]]
        n_fades = len(config.SHOT_DURATIONS) - 1
        self.assertAlmostEqual(sum(src) - n_fades * config.AUDIO_CROSSFADE,
                               config.TOTAL_DURATION, places=3)


class TestSeamCut(Base):
    """用 PIL 造一张带白缝的双联图，验切缝逻辑。"""

    def make_dup(self, path, gap=6, half_w=1152, h=2048, border=True):
        from PIL import Image
        img = Image.new("RGB", (half_w * 2 + gap, h), (20, 60, 40))
        for x in range(half_w):
            for y in range(0, h, 40):
                img.putpixel((x, y), (200, 200, 180))
                img.putpixel((half_w + gap + x, y), (180, 190, 210))
        if border:
            for y in range(h):
                for g in range(gap):
                    img.putpixel((half_w + g, y), (255, 255, 255))
        img.save(path)
        return path

    def test_cut_produces_exact_size(self):
        tmp = tempfile.mkdtemp()
        try:
            dup = self.make_dup(os.path.join(tmp, "dup.png"))
            l = os.path.join(tmp, "01.png")
            r = os.path.join(tmp, "02.png")
            code, report = seam_cut.cut(dup, l, r)
            self.assertEqual(code, 0, report)
            from PIL import Image
            for p in (l, r):
                with Image.open(p) as im:
                    self.assertEqual(im.size, config.FRAME_SIZE)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_border_is_detected(self):
        tmp = tempfile.mkdtemp()
        try:
            dup = self.make_dup(os.path.join(tmp, "dup.png"), gap=6)
            _, report = seam_cut.cut(dup,
                                     os.path.join(tmp, "01.png"),
                                     os.path.join(tmp, "02.png"))
            self.assertTrue(any("边框" in line for line in report),
                            f"没探测到白缝：{report}")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_clean_seam_reported(self):
        tmp = tempfile.mkdtemp()
        try:
            dup = self.make_dup(os.path.join(tmp, "dup.png"), gap=0, border=False)
            _, report = seam_cut.cut(dup,
                                     os.path.join(tmp, "01.png"),
                                     os.path.join(tmp, "02.png"))
            self.assertTrue(any("中缝干净" in line for line in report), report)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestEndToEnd(Base):
    """真跑 ffmpeg：合成素材 → 剪辑 → 验收。原帖 bug 版做对照。"""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.clips = os.path.join(cls.tmp, "clips")
        os.makedirs(cls.clips)
        # 6 段 10s 假素材：720x1280 / 30fps / 带音轨
        for i in range(1, 7):
            out = os.path.join(cls.clips, f"{i:02d}.mp4")
            cmd = ["ffmpeg", "-y", "-v", "error",
                   "-f", "lavfi", "-i", f"testsrc=size=720x1280:rate=30:duration=10",
                   "-f", "lavfi", "-i",
                   f"sine=frequency={200 + i * 60}:duration=10:sample_rate=48000",
                   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out]
            subprocess.run(cmd, check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _run_ffmpeg(self, fc, out):
        inputs = " ".join(f"-i {os.path.join(self.clips, f'{i:02d}.mp4')}"
                          for i in range(1, 7))
        cmd = (f"ffmpeg -y -v error {inputs} -filter_complex \"{fc}\" "
               f"-map \"[video]\" -map \"[afinal]\" -c:v libx264 -crf 30 "
               f"-pix_fmt yuv420p -c:a aac -b:a 192k {out}")
        subprocess.run(cmd, shell=True, check=True, capture_output=True)
        return out

    def test_pipeline_produces_valid_final(self):
        _, fc = plan_mod.build_filter()
        out = os.path.join(self.tmp, "final_good.mp4")
        self._run_ffmpeg(fc, out)
        res = verify_final.verify(out)
        self.assertEqual(res.failed, 0,
                         f"正确命令不该 FAIL：{self.failed(res)}")

    def test_original_buggy_command_is_caught(self):
        """原帖 ffmpeg 片段：音频按画面时长裁 → 结尾短 3 秒。必须被抓到。"""
        d = config.SHOT_DURATIONS
        v = ";".join(f"[{i-1}:v]scale=720:1280,fps=30,setsar=1,format=yuv420p,"
                     f"trim=0:{dur},setpts=PTS-STARTPTS[v{i}]"
                     for i, dur in enumerate(d, 1))
        a = ";".join(f"[{i-1}:a]atrim=0:{dur},asetpts=PTS-STARTPTS[a{i}]"
                     for i, dur in enumerate(d, 1))
        chain = [a[0]]
        labels = ["a1"]
        for i in range(2, 7):
            cur = f"x{i}"
            chain.append(f"[{labels[-1]}][a{i}]acrossfade=d=0.6[{cur}]")
            labels.append(cur)
        fc = ";".join([v, a] + chain[1:] +
                      [f"{''.join(f'[v{i}]' for i in range(1, 7))}concat=n=6:v=1:a=0[video]",
                       f"[{labels[-1]}]asetpts=PTS-STARTPTS[afinal]"])
        out = os.path.join(self.tmp, "final_buggy.mp4")
        self._run_ffmpeg(fc, out)

        res = verify_final.verify(out)
        codes = self.failed(res)
        self.assertIn("F09", codes,
                      f"原帖 bug 版应被 F09 抓到（音频流比视频流短 3s）：{codes}")
        # 文件总时长仍被视频撑到 32.0 —— 这正是它藏得住的原因
        self.assertNotIn("F04", codes)

    def test_wrong_resolution_is_caught(self):
        out = os.path.join(self.tmp, "small.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", "testsrc=size=480x854:rate=30:duration=32",
                        "-f", "lavfi", "-i", "sine=frequency=300:duration=32",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out],
                       check=True, capture_output=True)
        res = verify_final.verify(out)
        self.assertIn("F02", self.failed(res))

    def test_subtitle_track_is_caught(self):
        out = os.path.join(self.tmp, "with_subs.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", "testsrc=size=720x1280:rate=30:duration=32",
                        "-f", "lavfi", "-i", "sine=frequency=300:duration=32",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out],
                       check=True, capture_output=True)
        sub = os.path.join(self.tmp, "s.srt")
        with open(sub, "w", encoding="utf-8") as f:
            f.write("1\n00:00:00,000 --> 00:00:05,000\nhello\n")
        with_subs = os.path.join(self.tmp, "subs.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out, "-i", sub,
                        "-c", "copy", "-c:s", "mov_text", with_subs],
                       check=True, capture_output=True)
        res = verify_final.verify(with_subs)
        self.assertIn("F05", self.failed(res))


if __name__ == "__main__":
    unittest.main()
