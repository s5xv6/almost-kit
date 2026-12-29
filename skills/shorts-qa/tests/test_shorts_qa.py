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
               volume_db=4.7, audio=True, color="0x224466",
               sample_rate=48000, video_codec="libx264", audio_codec="aac",
               silent_audio=False):
    """Tiny synthetic clip. volume_db=4.7 lands the 440Hz stereo sine near
    -14 LUFS (ffmpeg's sine source peaks around -18 dBFS). All fixtures
    are deterministic ffmpeg lavfi sources; no network or sample files."""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
           "-f", "lavfi",
           "-i", f"color=c={color}:s={width}x{height}:r={fps}:d={duration}"]
    if audio:
        source = (f"anullsrc=channel_layout=stereo:sample_rate={sample_rate}"
                  f":d={duration}" if silent_audio else
                  f"sine=frequency=440:sample_rate={sample_rate}:d={duration}")
        cmd += ["-f", "lavfi", "-i", source]
        if silent_audio:
            cmd += ["-map", "0:v", "-map", "1:a"]
        else:
            cmd += ["-filter_complex",
                    f"[1:a]volume={volume_db}dB,pan=stereo|c0=c0|c1=c0[a]",
                    "-map", "0:v", "-map", "[a]"]
        cmd += ["-c:a", audio_codec]
    cmd += ["-c:v", video_codec]
    if video_codec == "libx264":
        cmd += ["-preset", "ultrafast"]
    cmd += ["-pix_fmt", "yuvj420p" if video_codec == "mjpeg" else "yuv420p",
            "-shortest", str(path)]
    subprocess.run(cmd, check=True, capture_output=True, text=True,
                   timeout=120)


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
                              capture_output=True, text=True, timeout=180)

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



def run_cli(*args, timeout=180):
    return subprocess.run([sys.executable, str(QA_PATH), *args],
                          capture_output=True, text=True, timeout=timeout)


def codes(rep):
    return {f.code for f in rep.findings if f.level != "pass"}


class StructuredDiagnosticsTests(unittest.TestCase):
    def test_every_finding_has_structured_diagnostics(self):
        rep = qa.Report()
        qa.check_spec(good_spec(), opts(), rep)
        bad = good_spec()
        bad["hashtags"] = ["no-hash"]
        qa.check_spec(bad, opts(), rep)
        self.assertTrue(rep.findings)
        for finding in rep.findings:
            payload = finding.as_dict()
            # Backward-compatible fields first.
            for key in ("level", "category", "message"):
                self.assertIn(key, payload)
            for key in ("code", "severity", "explanation", "measured",
                        "expected", "remediation", "auto_fix_supported"):
                self.assertIn(key, payload)
            self.assertTrue(payload["code"])
            self.assertEqual(payload["code"], payload["code"].upper())
            self.assertIn(payload["severity"],
                          ("info", "warning", "error"))
            self.assertTrue(payload["explanation"])
            self.assertTrue(payload["remediation"])
            self.assertIsInstance(payload["auto_fix_supported"], bool)

    def test_json_payload_keeps_backward_compatible_keys(self):
        result = run_cli("--spec", str(SKILL / "examples" / "sample-spec.json"),
                         "--captions", str(SKILL / "examples" / "sample.srt"),
                         "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        for key in ("ok", "strict", "info", "errors", "warnings", "findings"):
            self.assertIn(key, payload)
        self.assertIsInstance(payload["errors"], list)
        self.assertIsInstance(payload["warnings"], list)
        for finding in payload["findings"]:
            self.assertIn("level", finding)
            self.assertIn("category", finding)
            self.assertIn("message", finding)
            self.assertIn("code", finding)


class ProfileTests(unittest.TestCase):
    def resolved(self, *args):
        parsed = qa.build_parser().parse_args(list(args))
        return qa.resolve_opts(parsed)

    def test_named_profiles_set_targets(self):
        vertical = self.resolved("--profile", "vertical")
        self.assertEqual((1080, 1920, 3, 180),
                         (vertical.width, vertical.height,
                          vertical.min_duration, vertical.max_duration))
        horizontal = self.resolved("--profile", "horizontal")
        self.assertEqual((1920, 1080), (horizontal.width, horizontal.height))
        square = self.resolved("--profile", "square")
        self.assertEqual((1080, 1080), (square.width, square.height))

    def test_explicit_flags_override_profile(self):
        parsed = self.resolved("--profile", "horizontal", "--width", "1280",
                               "--min-duration", "5")
        self.assertEqual(1280, parsed.width)
        self.assertEqual(1080, parsed.height)  # from profile
        self.assertEqual(5, parsed.min_duration)
        self.assertEqual(180, parsed.max_duration)  # from profile

    def test_default_without_profile_matches_historical_defaults(self):
        parsed = self.resolved()
        self.assertEqual((1080, 1920, 30, 3, 180),
                         (parsed.width, parsed.height, parsed.fps,
                          parsed.min_duration, parsed.max_duration))

    def test_custom_profile_file_and_flag_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp) / "profile.json"
            profile.write_text(json.dumps({
                "width": 720, "height": 1280, "fps": 24,
                "minDuration": 5, "maxDuration": 60,
                "aspectRatio": "9:16", "videoCodecs": ["h264"],
                "sampleRate": 44100,
            }))
            parsed = self.resolved("--profile-file", str(profile),
                                   "--width", "1080")
            self.assertIsNone(parsed._profile_error)
            self.assertEqual(1080, parsed.width)   # explicit flag wins
            self.assertEqual(1280, parsed.height)  # profile file
            self.assertEqual(24, parsed.fps)
            self.assertEqual((5, 60),
                             (parsed.min_duration, parsed.max_duration))
            self.assertEqual(["h264"], parsed.video_codecs)
            self.assertTrue(parsed._video_codecs_explicit)
            self.assertEqual(44100, parsed.sample_rate)
            self.assertTrue(parsed._sample_rate_explicit)

    def test_invalid_profile_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            profile = Path(tmp) / "profile.json"
            profile.write_text(json.dumps({"widht": 720}))  # typo key
            result = run_cli("--spec",
                             str(SKILL / "examples" / "sample-spec.json"),
                             "--profile-file", str(profile), "--json")
            self.assertEqual(1, result.returncode)
            payload = json.loads(result.stdout)
            self.assertFalse(payload["ok"])
            self.assertIn("PROFILE_INVALID",
                          {f["code"] for f in payload["findings"]})
            missing = run_cli("--spec",
                              str(SKILL / "examples" / "sample-spec.json"),
                              "--profile-file", str(Path(tmp) / "nope.json"),
                              "--json")
            self.assertEqual(1, missing.returncode)
            self.assertFalse(json.loads(missing.stdout)["ok"])


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
class NewVideoCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.good = cls.dir / "good.mp4"
        make_video(cls.good)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def check(self, path, **overrides):
        base = dict(width=180, height=320, fps=15)
        base.update(overrides)
        rep = qa.Report()
        qa.check_video(path, opts(**base), rep)
        return rep

    def test_aspect_ratio_mismatch_fails_with_code(self):
        square = self.dir / "square.mp4"
        make_video(square, width=320, height=320)
        rep = self.check(square)
        self.assertIn("VIDEO_ASPECT_RATIO", codes(rep))
        finding = next(f for f in rep.findings
                       if f.code == "VIDEO_ASPECT_RATIO")
        self.assertEqual(1.0, finding.measured)
        self.assertEqual("9:16", finding.expected)
        self.assertTrue(finding.auto_fix_supported)
        # Correct aspect at wrong resolution: aspect passes, size fails.
        rep = self.check(self.good, width=1080, height=1920)
        self.assertNotIn("VIDEO_ASPECT_RATIO", codes(rep))
        self.assertIn("VIDEO_WIDTH", codes(rep))

    def test_explicit_codec_allowlist_fails_default_warns_unknown(self):
        rep = self.check(self.good, video_codecs="hevc", audio_codecs="opus")
        self.assertIn("VIDEO_VIDEO_CODEC", codes(rep))
        self.assertIn("VIDEO_AUDIO_CODEC", codes(rep))
        self.assertTrue(rep.errors)
        # mjpeg is outside the default allowlist: warn, do not fail.
        unknown = self.dir / "unknown.mov"
        make_video(unknown, video_codec="mjpeg")
        rep = self.check(unknown)
        codec = [f for f in rep.findings if f.code == "VIDEO_VIDEO_CODEC"]
        self.assertEqual("warn", codec[0].level)
        self.assertNotIn("VIDEO_VIDEO_CODEC",
                         {f.code for f in rep.errors})

    def test_sustained_silence_fails(self):
        silent = self.dir / "silent_track.mp4"
        make_video(silent, silent_audio=True)
        rep = self.check(silent)
        self.assertIn("VIDEO_SILENCE", codes(rep))
        self.assertTrue(rep.info["silence_segments"])
        self.assertGreaterEqual(rep.info["silence_segments"][0]["duration"], 2)
        # Configurable: a longer minimum than the clip disables the error.
        rep = self.check(silent, silence_min_duration=10)
        self.assertNotIn("VIDEO_SILENCE", codes(rep))
        rep = self.check(silent, skip_silence=True)
        self.assertNotIn("VIDEO_SILENCE", codes(rep))

    def test_sustained_black_frames_fail(self):
        black = self.dir / "black.mp4"
        make_video(black, color="black")
        rep = self.check(black)
        self.assertIn("VIDEO_BLACK_FRAMES", codes(rep))
        self.assertTrue(rep.info["black_segments"])
        rep = self.check(black, black_min_duration=10)
        self.assertNotIn("VIDEO_BLACK_FRAMES", codes(rep))
        rep = self.check(black, skip_black=True)
        self.assertNotIn("VIDEO_BLACK_FRAMES", codes(rep))
        # The good (dark blue) fixture is not black.
        self.assertNotIn("VIDEO_BLACK_FRAMES", codes(self.check(self.good)))

    def test_loud_video_fails_loudness_and_peak(self):
        loud = self.dir / "loud.mp4"
        make_video(loud, volume_db=20)
        rep = self.check(loud)
        self.assertIn("VIDEO_LOUDNESS", codes(rep))
        self.assertGreater(rep.info["lufs_i"], -12)

    def test_corrupted_media_fails_never_passes(self):
        corrupt = self.dir / "corrupt.mp4"
        corrupt.write_bytes(b"this is not media at all, just text bytes")
        rep = self.check(corrupt)
        self.assertFalse(rep.passed())
        self.assertIn("VIDEO_PROBE_FAILED", codes(rep))
        result = run_cli(str(corrupt), "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ok"])
        self.assertIn("VIDEO_PROBE_FAILED",
                      {f["code"] for f in payload["findings"]})

    def test_multi_failure_reports_all_codes(self):
        broken = self.dir / "multi.mp4"
        make_video(broken, width=320, height=320, color="black", audio=False)
        rep = self.check(broken)
        found = codes(rep)
        for expected in ("VIDEO_WIDTH", "VIDEO_ASPECT_RATIO",
                         "VIDEO_BLACK_FRAMES", "VIDEO_AUDIO_MISSING"):
            self.assertIn(expected, found)
        missing_audio = next(f for f in rep.findings
                             if f.code == "VIDEO_AUDIO_MISSING")
        self.assertFalse(missing_audio.auto_fix_supported)

    def test_sample_rate_warns_by_default_fails_when_explicit(self):
        low = self.dir / "low_rate.mp4"
        make_video(low, sample_rate=22050)
        rep = self.check(low)
        finding = next(f for f in rep.findings
                       if f.code == "VIDEO_SAMPLE_RATE")
        self.assertEqual("warn", finding.level)
        self.assertEqual(22050, finding.measured)
        rep = self.check(low, sample_rate=48000)
        finding = next(f for f in rep.findings
                       if f.code == "VIDEO_SAMPLE_RATE")
        self.assertEqual("error", finding.level)

    def test_subtitle_timestamps_outside_video_duration_fail(self):
        srt = self.dir / "late.srt"
        srt.write_text(
            "1\n00:00:00,000 --> 00:00:02,000\nInside the video\n\n"
            "2\n00:00:04,000 --> 00:00:06,000\nPast the end\n")
        rep = qa.Report()
        qa.check_video(self.good, opts(width=180, height=320, fps=15), rep)
        qa.check_captions(srt, opts(width=180, height=320, fps=15), rep)
        self.assertIn("CAPTIONS_OUTSIDE_VIDEO_DURATION", codes(rep))
        # Same captions without a video: no duration to compare against.
        rep = qa.Report()
        qa.check_captions(srt, opts(), rep)
        self.assertNotIn("CAPTIONS_OUTSIDE_VIDEO_DURATION", codes(rep))
        # CLI end to end.
        result = run_cli(str(self.good), "--width", "180", "--height", "320",
                         "--fps", "15", "--captions", str(srt), "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertIn("CAPTIONS_OUTSIDE_VIDEO_DURATION",
                      {f["code"] for f in payload["findings"]})

    def test_horizontal_and_square_profiles_via_cli(self):
        wide = self.dir / "wide.mp4"
        make_video(wide, width=320, height=180)
        result = run_cli(str(wide), "--profile", "horizontal",
                         "--width", "320", "--height", "180", "--fps", "15",
                         "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual("horizontal", payload["profile"])
        # Same file under the vertical profile fails dimensions/aspect.
        result = run_cli(str(wide), "--profile", "vertical",
                         "--width", "180", "--height", "320", "--fps", "15",
                         "--json")
        self.assertEqual(1, result.returncode)


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
class CorrectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        # Wrong size/aspect/fps/codecs/sample-rate and far too quiet:
        # every fixable operation in one fixture.
        cls.broken = cls.dir / "broken.mp4"
        make_video(cls.broken, width=320, height=320, fps=15,
                   volume_db=-20, sample_rate=22050,
                   video_codec="mpeg4", audio_codec="libmp3lame")
        cls.target_args = ["--width", "360", "--height", "640",
                           "--fps", "30", "--video-codecs", "h264",
                           "--audio-codecs", "aac",
                           "--sample-rate", "48000"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_fix_dry_run_proposes_ops_and_executes_nothing(self):
        output = self.dir / "dry_fixed.mp4"
        result = run_cli(str(self.broken), *self.target_args,
                         "--fix", "--dry-run",
                         "--fix-output", str(output), "--json")
        self.assertEqual(1, result.returncode)  # original still fails
        payload = json.loads(result.stdout)
        fix = payload["fix"]
        self.assertTrue(fix["dry_run"])
        self.assertFalse(fix["executed"])
        self.assertEqual(
            {"resolution", "fps", "video_codec", "audio_codec",
             "sample_rate", "loudness"},
            {op["op"] for op in fix["proposed_ops"]})
        self.assertTrue(fix["command"])
        self.assertFalse(output.exists())

    def test_fix_without_yes_executes_nothing(self):
        output = self.dir / "no_yes_fixed.mp4"
        result = run_cli(str(self.broken), *self.target_args,
                         "--fix", "--fix-output", str(output), "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["fix"]["executed"])
        self.assertTrue(payload["fix"]["confirmation_required"])
        self.assertIn("FIX_CONFIRMATION_REQUIRED",
                      {f["code"] for f in payload["findings"]})
        self.assertFalse(output.exists())

    def test_fix_yes_corrects_and_revalidates(self):
        output = self.dir / "corrected.mp4"
        original_bytes = self.broken.read_bytes()
        result = run_cli(str(self.broken), *self.target_args,
                         "--fix", "--yes", "--fix-output", str(output),
                         "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        fix = payload["fix"]
        self.assertTrue(fix["executed"])
        self.assertEqual([], fix["unresolved"])
        self.assertTrue(fix["revalidation"]["ok"])
        info = fix["revalidation"]["info"]
        self.assertEqual((360, 640), (info["width"], info["height"]))
        self.assertEqual("h264", info["video_codec"])
        self.assertEqual("aac", info["audio_codec"])
        self.assertEqual(48000, info["sample_rate"])
        self.assertAlmostEqual(30, info["fps"], delta=0.6)
        self.assertAlmostEqual(-14, info["lufs_i"], delta=1.0)
        self.assertTrue(output.is_file())
        # Original untouched, and the corrected file passes on its own.
        self.assertEqual(original_bytes, self.broken.read_bytes())
        result = run_cli(str(output), *self.target_args, "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_fix_refuses_to_overwrite_original(self):
        result = run_cli(str(self.broken), *self.target_args,
                         "--fix", "--yes", "--fix-output", str(self.broken),
                         "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["fix"]["executed"])
        self.assertIn("FIX_REFUSED",
                      {f["code"] for f in payload["findings"]})

    def test_fix_refuses_existing_output_without_overwrite_flag(self):
        output = self.dir / "already_there.mp4"
        output.write_bytes(b"placeholder")
        result = run_cli(str(self.broken), *self.target_args,
                         "--fix", "--yes", "--fix-output", str(output),
                         "--json")
        self.assertEqual(1, result.returncode)
        self.assertEqual(b"placeholder", output.read_bytes())

    def test_missing_audio_is_unfixable_and_never_invented(self):
        no_audio = self.dir / "no_audio.mp4"
        make_video(no_audio, audio=False)
        output = self.dir / "no_audio_fixed.mp4"
        result = run_cli(str(no_audio), "--width", "180", "--height", "320",
                         "--fps", "15", "--fix", "--yes",
                         "--fix-output", str(output), "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ok"])
        self.assertFalse(payload["fix"]["executed"])
        self.assertIn("VIDEO_AUDIO_MISSING",
                      {u["code"] for u in payload["fix"]["unfixable"]})
        self.assertIn("VIDEO_AUDIO_MISSING",
                      {u["code"] for u in payload["fix"]["unresolved"]})
        self.assertFalse(output.exists())

    def test_fix_suffix_default_output_name(self):
        source = self.dir / "quiet.mp4"
        make_video(source, volume_db=-30)
        result = run_cli(str(source), "--width", "180", "--height", "320",
                         "--fps", "15", "--fix", "--yes", "--json")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["fix"]["output"].endswith("quiet_fixed.mp4"))
        self.assertTrue(Path(payload["fix"]["output"]).is_file())
        self.assertTrue(payload["fix"]["revalidation"]["ok"])


@unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
class BatchAndCompareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.good = cls.dir / "good.mp4"
        make_video(cls.good)
        cls.quiet = cls.dir / "quiet.mp4"
        make_video(cls.quiet, volume_db=-30)
        cls.args = ["--width", "180", "--height", "320", "--fps", "15"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_batch_multiple_files_aggregate_counts(self):
        result = run_cli(str(self.good), str(self.quiet), *self.args,
                         "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ok"])
        self.assertEqual({"total": 2, "passed": 1, "failed": 1},
                         {k: payload["summary"][k]
                          for k in ("total", "passed", "failed")})
        self.assertEqual([True, False], [r["ok"] for r in payload["results"]])
        self.assertTrue(all("findings" in r for r in payload["results"]))
        self.assertTrue(payload["errors"])  # aggregated, file-prefixed
        self.assertIn("quiet.mp4", payload["errors"][0])

    def test_batch_dir_and_markdown_report(self):
        batch = self.dir / "renders"
        batch.mkdir()
        make_video(batch / "a.mp4")
        make_video(batch / "b.mp4", volume_db=-30)
        (batch / "notes.txt").write_text("not a video")
        report = self.dir / "report.md"
        result = run_cli("--batch-dir", str(batch), *self.args,
                         "--markdown-report", str(report), "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertEqual(2, payload["summary"]["total"])
        self.assertEqual(str(report), payload["markdown_report"])
        text = report.read_text()
        self.assertIn("# Shorts QA report", text)
        self.assertIn("a.mp4", text)
        self.assertIn("VIDEO_LOUDNESS", text)
        self.assertIn("Remediation:", text)

    def test_batch_dir_missing_fails(self):
        result = run_cli("--batch-dir", str(self.dir / "nope"), "--json")
        self.assertEqual(1, result.returncode)
        self.assertFalse(json.loads(result.stdout)["ok"])

    def test_compare_reports_measurable_deltas(self):
        result = run_cli(str(self.good), *self.args,
                         "--compare", str(self.quiet), "--json")
        # Exit code reflects the base file gate; compare is delta reporting.
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        compare = payload["compare"]
        self.assertIn("no perceptual", compare["note"])
        deltas = compare["deltas"]
        self.assertEqual(0, deltas["width"]["delta"])
        self.assertLess(deltas["lufs_i"]["delta"], -10)
        self.assertFalse(deltas["video_codec"]["changed"])
        self.assertIn("VIDEO_LOUDNESS",
                      compare["findings"]["codes_only_in_other"])
        self.assertGreater(compare["findings"]["delta_errors"], 0)

    def test_compare_unreadable_target_fails(self):
        corrupt = self.dir / "corrupt.mp4"
        corrupt.write_bytes(b"nope")
        result = run_cli(str(self.good), *self.args,
                         "--compare", str(corrupt), "--json")
        self.assertEqual(1, result.returncode)
        payload = json.loads(result.stdout)
        self.assertIn("COMPARE_TARGET_UNREADABLE",
                      {f["code"] for f in payload["findings"]})

    def test_compare_rejects_batch_and_fix_combinations(self):
        result = run_cli(str(self.good), str(self.quiet),
                         "--compare", str(self.quiet), "--json")
        self.assertEqual(1, result.returncode)
        self.assertIn("COMPARE_INVALID_USAGE",
                      {f["code"] for f in json.loads(result.stdout)["findings"]})



class DataPreservationTests(unittest.TestCase):
    """Adversarial-review regressions: never delete user data."""

    def test_json_safe_replaces_nonfinite(self):
        payload = {"lufs": float("-inf"), "peak": float("inf"),
                   "nested": [float("nan"), 1.5]}
        text = json.dumps(qa._json_safe(payload), allow_nan=False)
        parsed = json.loads(text)
        self.assertIsNone(parsed["lufs"])
        self.assertIsNone(parsed["peak"])
        self.assertIsNone(parsed["nested"][0])
        self.assertEqual(1.5, parsed["nested"][1])

    @unittest.skipUnless(shutil.which("bash"), "bash not on PATH")
    def test_make_demo_refuses_foreign_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "demo"
            out.mkdir()
            sentinel = out / "keep-me.txt"
            sentinel.write_text("precious")
            result = subprocess.run(
                ["bash", str(SKILL / "examples" / "make_demo.sh"),
                 str(out)], capture_output=True, text=True, timeout=60)
            self.assertNotEqual(0, result.returncode)
            self.assertTrue(sentinel.exists())
            self.assertEqual("precious", sentinel.read_text())

    @unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
    def test_markdown_report_refuses_input_alias_and_existing(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "clip.mp4"
            make_video(video)
            args = ["--width", "180", "--height", "320", "--fps", "15"]
            before = video.read_bytes()
            result = run_cli(str(video), *args, "--markdown-report",
                             str(video), "--json")
            self.assertEqual(1, result.returncode)
            self.assertEqual(before, video.read_bytes())
            report = Path(tmp) / "report.md"
            report.write_text("old report")
            result = run_cli(str(video), *args, "--markdown-report",
                             str(report), "--json")
            self.assertEqual(1, result.returncode)
            self.assertEqual("old report", report.read_text())
            result = run_cli(str(video), *args, "--markdown-report",
                             str(report), "--overwrite-markdown-report",
                             "--json")
            self.assertIn("# Shorts QA report", report.read_text())

    @unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
    def test_failed_fix_preserves_prior_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "broken.mp4"
            make_video(video, volume_db=-30)
            output = Path(tmp) / "broken_fixed.mp4"
            output.write_text("prior corrected output")
            o = opts(fix=True, yes=True, overwrite_fixed=True,
                     fix_output=str(output), width=180, height=320,
                     fps=15)
            rep = qa.Report()
            qa.check_video(video, o, rep)
            plan = qa.plan_fix(video, o, rep)
            self.assertTrue(plan["proposed_ops"], plan)
            # Force ffmpeg to fail after planning.
            plan["command"] = ["ffmpeg", "-hide_banner", "-y", "-i",
                               str(Path(tmp) / "missing.mp4"),
                               str(output)]
            qa.execute_fix(video, o, rep, plan)
            self.assertEqual("prior corrected output",
                             output.read_text())
            self.assertEqual("FIX_EXECUTION_FAILED",
                             plan["unresolved"][0]["code"])



    @unittest.skipUnless(shutil.which("bash"), "bash not on PATH")
    def test_make_demo_refuses_artifact_named_sentinel(self):
        # Filenames are not ownership: a precious file that happens to
        # be named good.mp4 must survive and the demo must refuse.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "demo"
            out.mkdir()
            sentinel = out / "good.mp4"
            sentinel.write_text("precious, not a demo artifact")
            result = subprocess.run(
                ["bash", str(SKILL / "examples" / "make_demo.sh"),
                 str(out)], capture_output=True, text=True, timeout=60)
            self.assertNotEqual(0, result.returncode)
            self.assertEqual("precious, not a demo artifact",
                             sentinel.read_text())

    @unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
    def test_rejected_correction_preserves_prior_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "broken.mp4"
            make_video(video, volume_db=-30)
            output = Path(tmp) / "broken_fixed.mp4"
            output.write_text("prior corrected output")
            o = opts(fix=True, yes=True, overwrite_fixed=True,
                     fix_output=str(output), width=180, height=320,
                     fps=15)
            rep = qa.Report()
            qa.check_video(video, o, rep)
            plan = qa.plan_fix(video, o, rep)
            # Correction that produces a still-failing file (plain copy
            # of the quiet input): revalidation must reject it.
            plan["command"] = ["ffmpeg", "-hide_banner", "-loglevel",
                               "error", "-y", "-i", str(video),
                               "-c", "copy", str(output)]
            qa.execute_fix(video, o, rep, plan)
            self.assertEqual("prior corrected output",
                             output.read_text())
            self.assertFalse(plan["published"])
            self.assertTrue(Path(plan["rejected_output"]).exists())

    @unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
    def test_hardlink_aliases_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "clip.mp4"
            make_video(video)
            before = video.read_bytes()
            args = ["--width", "180", "--height", "320", "--fps", "15"]
            report = Path(tmp) / "report.md"
            os.link(video, report)
            result = run_cli(str(video), *args, "--markdown-report",
                             str(report), "--overwrite-markdown-report",
                             "--json")
            self.assertEqual(1, result.returncode)
            self.assertEqual(before, video.read_bytes())
            fixed = Path(tmp) / "clip_fixed.mp4"
            os.link(video, fixed)
            result = run_cli(str(video), *args, "--fix", "--yes",
                             "--overwrite-fixed", "--fix-output",
                             str(fixed), "--json")
            self.assertEqual(1, result.returncode)
            self.assertEqual(before, video.read_bytes())

    @unittest.skipUnless(HAS_FFMPEG, "ffmpeg/ffprobe not on PATH")
    def test_batch_planned_output_collision_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = []
            for name in ("a", "b"):
                d = Path(tmp) / name
                d.mkdir()
                make_video(d / "clip.mp4", volume_db=-30)
                dirs.append(d)
            fix_dir = Path(tmp) / "fixed"
            result = run_cli(str(dirs[0] / "clip.mp4"),
                             str(dirs[1] / "clip.mp4"),
                             "--width", "180", "--height", "320",
                             "--fps", "15", "--fix", "--dry-run",
                             "--fix-dir", str(fix_dir), "--json")
            self.assertEqual(1, result.returncode)
            self.assertFalse(fix_dir.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
