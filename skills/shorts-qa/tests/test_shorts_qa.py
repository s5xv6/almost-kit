#!/usr/bin/env python3
"""Tests for tools/shorts_qa.py.

Pure spec/caption tests always run. Video tests generate tiny synthetic
clips with ffmpeg lavfi (color + sine tone) in a temp dir. They are
skipped when ffmpeg/ffprobe are missing - a green run then proves nothing
about the video checks, so CI sets SHORTS_QA_REQUIRE_FFMPEG=1 to turn a
missing ffmpeg into a loud failure instead of silent skips.

Run:  python3 -m unittest discover -s tests -v
  or: python3 tests/test_shorts_qa.py
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
QA_PATH = SKILL / "tools" / "shorts_qa.py"

spec_loader = importlib.util.spec_from_file_location("shorts_qa", QA_PATH)
qa = importlib.util.module_from_spec(spec_loader)
spec_loader.loader.exec_module(qa)

HAS_FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")

if os.environ.get("SHORTS_QA_REQUIRE_FFMPEG") == "1" and not HAS_FFMPEG:
    raise RuntimeError(
        "SHORTS_QA_REQUIRE_FFMPEG=1 but ffmpeg/ffprobe not on PATH; "
        "refusing to report green with the video tests skipped")


def opts(**overrides):
    """Default CLI options with test overrides applied."""
    parsed = qa.build_parser().parse_args([])
    for key, value in overrides.items():
        setattr(parsed, key, value)
    return parsed


def good_spec():
    return {
        "title": "Why Bridges Hum in High Winds",
        "duration": 6,
        "width": 1080,
        "height": 1920,
        "lines": [
            {"text": "This tiny demo proves the checker works"},
            {"text": "before you publish a real short"},
            {"text": "to any platform today"},
        ],
        "captions": {"enabled": True, "fontSize": 64, "top": 1300,
                     "safeZone": True},
        "callouts": [{"label": "440 Hz tone", "start": 0.5, "end": 2.5}],
        "hashtags": ["#engineering", "#shorts"],
        "sfx": [{"sfx": "soft_whoosh", "t": 1.0, "gain": 0.4}],
    }


class SpecTests(unittest.TestCase):
    def check(self, spec, **overrides):
        rep = qa.Report()
        qa.check_spec(spec, opts(**overrides), rep)
        return rep

    def test_good_spec_passes_clean(self):
        rep = self.check(good_spec())
        self.assertEqual([], [f.message for f in rep.errors])
        self.assertEqual([], [f.message for f in rep.warnings])

    def test_sample_spec_file_passes_clean(self):
        sample = json.loads(
            (SKILL / "examples" / "sample-spec.json").read_text())
        rep = self.check(sample)
        self.assertEqual([], [f.message for f in rep.errors])
        self.assertEqual([], [f.message for f in rep.warnings])

    def test_malformed_hashtag_fails(self):
        spec = good_spec()
        spec["hashtags"] = ["#two words", "no-hash"]
        rep = self.check(spec)
        self.assertTrue(any("hashtag" in f.message for f in rep.errors))

    def test_script_far_too_long_for_duration_fails(self):
        spec = good_spec()
        spec["lines"] = [{"text": "word " * 120}]  # ~41s of speech, 6s slot
        rep = self.check(spec)
        self.assertTrue(any("script" in f.message for f in rep.errors))

    def test_long_callout_label_warns_not_fails(self):
        spec = good_spec()
        spec["callouts"] = [{"label": "x" * 40, "start": 0, "end": 1}]
        rep = self.check(spec)
        self.assertEqual([], rep.errors)
        self.assertTrue(any("callouts[0]" in f.message
                            for f in rep.warnings))
        self.assertTrue(rep.passed())
        self.assertFalse(rep.passed(strict=True))

    def test_dense_sfx_warns(self):
        spec = good_spec()
        spec["sfx"] = [{"sfx": f"cue{i}", "t": i * 0.5} for i in range(12)]
        rep = self.check(spec)
        self.assertTrue(any("SFX density" in f.message
                            for f in rep.warnings))

    def test_caption_font_and_safe_zone_warn(self):
        spec = good_spec()
        spec["captions"] = {"fontSize": 24, "top": 1750, "safeZone": False}
        rep = self.check(spec)
        messages = " ".join(f.message for f in rep.warnings)
        self.assertIn("caption font", messages)
        self.assertIn("bottom UI zone", messages)
        self.assertIn("safeZone", messages)

    def test_non_object_spec_fails(self):
        rep = self.check(["not", "a", "dict"])
        self.assertTrue(rep.errors)


class CaptionTests(unittest.TestCase):
    def check_text(self, text, suffix=".srt", **overrides):
        with tempfile.NamedTemporaryFile(
                "w", suffix=suffix, delete=False) as fh:
            fh.write(text)
            name = fh.name
        rep = qa.Report()
        qa.check_captions(name, opts(**overrides), rep)
        Path(name).unlink()
        return rep

    def test_sample_srt_passes_clean(self):
        rep = qa.Report()
        qa.check_captions(SKILL / "examples" / "sample.srt", opts(), rep)
        self.assertEqual([], [f.message for f in rep.errors])
        self.assertEqual([], [f.message for f in rep.warnings])

    def test_vtt_parses_and_passes(self):
        rep = self.check_text(
            "WEBVTT\n\n"
            "00:00:00.000 --> 00:00:02.000\nHello there viewer\n\n"
            "00:00:02.200 --> 00:00:04.200\nthis reads just fine\n",
            suffix=".vtt")
        self.assertEqual([], [f.message for f in rep.errors])
        self.assertEqual(2, rep.info["caption_cues"])

    def test_overlap_fails(self):
        rep = self.check_text(
            "1\n00:00:00,000 --> 00:00:03,000\nFirst cue here\n\n"
            "2\n00:00:02,000 --> 00:00:04,000\nOverlapping cue\n")
        self.assertTrue(any("overlaps" in f.message for f in rep.errors))

    def test_unreadable_reading_speed_fails(self):
        rep = self.check_text(
            "1\n00:00:00,000 --> 00:00:01,000\n"
            "This cue crams far too many characters into one second\n")
        self.assertTrue(any("reading speed" in f.message
                            for f in rep.errors))

    def test_long_line_and_short_duration_warn(self):
        rep = self.check_text(
            "1\n00:00:00,000 --> 00:00:00,400\n"
            "A very long caption line that keeps going on\n")
        messages = " ".join(f.message for f in rep.warnings)
        self.assertIn("line is", messages)
        self.assertIn("duration", messages)

    def test_empty_file_fails(self):
        rep = self.check_text("")
        self.assertTrue(rep.errors)


def make_video(path, width=180, height=320, fps=15, duration=3,
               volume_db=4.7, audio=True):
    """Tiny synthetic clip. volume_db=4.7 lands the 440Hz stereo sine near
    -14 LUFS (ffmpeg's sine source peaks around -18 dBFS)."""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
           "-f", "lavfi",
           "-i", f"color=c=0x224466:s={width}x{height}:r={fps}:d={duration}"]
    if audio:
        cmd += ["-f", "lavfi",
                "-i", f"sine=frequency=440:sample_rate=48000:d={duration}",
                "-filter_complex",
                f"[1:a]volume={volume_db}dB,pan=stereo|c0=c0|c1=c0[a]",
                "-map", "0:v", "-map", "[a]", "-c:a", "aac"]
    cmd += ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            str(path)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
class VideoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.good = cls.dir / "good.mp4"
        make_video(cls.good)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def small_opts(self, **overrides):
        base = dict(width=180, height=320, fps=15)
        base.update(overrides)
        return opts(**base)

    def check(self, path, **overrides):
        rep = qa.Report()
        qa.check_video(path, self.small_opts(**overrides), rep)
        return rep

    def test_good_video_passes_including_loudness(self):
        rep = self.check(self.good)
        self.assertEqual([], [f.message for f in rep.errors])
        self.assertIn("lufs_i", rep.info)
        self.assertAlmostEqual(-14, rep.info["lufs_i"], delta=1.0)

    def test_wrong_dimensions_fail(self):
        rep = self.check(self.good, width=1080, height=1920)
        messages = " ".join(f.message for f in rep.errors)
        self.assertIn("width 180", messages)
        self.assertIn("height 320", messages)

    def test_quiet_video_fails_loudness(self):
        quiet = self.dir / "quiet.mp4"
        make_video(quiet, volume_db=-30)
        rep = self.check(quiet)
        self.assertTrue(any("loudness" in f.message for f in rep.errors))

    def test_missing_audio_fails_unless_allowed(self):
        silent = self.dir / "silent.mp4"
        make_video(silent, audio=False)
        rep = self.check(silent)
        self.assertTrue(any("no audio" in f.message for f in rep.errors))
        rep = self.check(silent, require_audio=False)
        self.assertEqual([], [f.message for f in rep.errors])

    def test_duration_out_of_range_fails(self):
        rep = self.check(self.good, min_duration=10)
        self.assertTrue(any("duration" in f.message for f in rep.errors))

    def test_missing_file_fails(self):
        rep = self.check(self.dir / "nope.mp4")
        self.assertTrue(rep.errors)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(QA_PATH), *args],
                              capture_output=True, text=True)

    def test_no_input_fails_with_usage(self):
        result = self.run_cli()
        self.assertEqual(1, result.returncode)

    def test_spec_and_captions_json_pass(self):
        result = self.run_cli(
            "--spec", str(SKILL / "examples" / "sample-spec.json"),
            "--captions", str(SKILL / "examples" / "sample.srt"),
            "--strict", "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual([], payload["errors"])
        self.assertEqual(3, payload["info"]["caption_cues"])

    def test_strict_turns_warning_into_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = good_spec()
            spec["callouts"] = [{"label": "x" * 40, "start": 0, "end": 1}]
            path = Path(tmp) / "spec.json"
            path.write_text(json.dumps(spec))
            self.assertEqual(0, self.run_cli("--spec", str(path)).returncode)
            self.assertEqual(
                1, self.run_cli("--spec", str(path), "--strict").returncode)


if __name__ == "__main__":
    unittest.main(verbosity=2)
