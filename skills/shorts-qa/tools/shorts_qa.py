#!/usr/bin/env python3
"""Publishable-Short QA: encoded video + optional spec JSON + optional captions.

One CLI with no pip dependencies (Python 3 stdlib only; ffmpeg/ffprobe
required for the video checks, not for spec/caption-only runs). It answers
"is this encoded video safe to publish against my targets?" with a human
report or --json, and exit code 0 (pass) / 1 (fail), so it drops straight
into a render pipeline, a pre-publish hook, or an agent's QA gate.

Usage:
    python3 shorts_qa.py final.mp4
    python3 shorts_qa.py final.mp4 --spec spec.json --captions final.srt
    python3 shorts_qa.py --spec spec.json          # pre-render check only
    python3 shorts_qa.py --captions final.vtt --strict --json
    python3 shorts_qa.py wide.mp4 --profile horizontal
    python3 shorts_qa.py a.mp4 b.mp4 --batch-dir renders/ --json
    python3 shorts_qa.py final.mp4 --compare previous.mp4
    python3 shorts_qa.py final.mp4 --fix --dry-run   # show proposed ops
    python3 shorts_qa.py final.mp4 --fix --yes       # write final_fixed.mp4

Profiles are configurable workflow targets, not platform rules:
vertical (1080x1920, 3-180s), horizontal (1920x1080), square (1080x1080),
or a user-defined JSON file via --profile-file. Explicit flags always
override profile values.

Every finding carries structured diagnostics: a stable code, severity,
explanation, measured value, expected value/range, remediation, and an
auto_fix_supported flag. The JSON report keeps the original keys
(ok/strict/info/errors/warnings/findings, with level/category/message on
each finding) and adds the structured fields, so existing consumers keep
working.

Checks
------
Video (ffprobe + ffmpeg measurement of the *decoded* streams):
    dimensions, aspect ratio, fps, duration range, video/audio codecs
    (allowlist flags; unknown codecs warn by default, an explicit
    allowlist fails), audio stream presence, sample rate, A/V duration
    mismatch, integrated loudness (default -14 LUFS: within +/-1 passes,
    within +/-2 warns, beyond fails), true peak (default warn above
    -1 dBTP, fail above -0.8), frame-count sanity, sustained silence
    (ffmpeg silencedetect), sustained black frames (ffmpeg blackdetect),
    and corrupted/unreadable media (probe failure is always a FAIL).

Spec JSON (the plan, before you spend render time):
    title word count, script word count vs target duration at ~2.9
    words/second, caption font size / top position / safe-zone fields,
    callout label length and timing, hashtag format, SFX cue density
    and timing. Field names are forgiving; see examples/sample-spec.json.

Captions (.srt or .vtt):
    cue character length, per-line length, reading speed (chars/sec),
    minimum/maximum cue duration, gaps and overlaps, empty cues, and -
    when a video is given too - cue timestamps outside the video duration.
    Sidecar caption files only: burned-in caption pixels are not inspected.

Correction mode (--fix) is opt-in and never overwrites the original:
--fix --dry-run (or --fix alone) only shows the proposed operations;
execution requires --fix --yes. Fixable: resolution normalize preserving
aspect with padding, fps normalize, codec conversion to h264/aac,
loudness normalize (two-pass loudnorm with measured values), and
sample-rate conversion. The corrected output is revalidated automatically
and unresolved failures are reported. Missing audio, silence, black
frames, wrong duration, and caption/spec problems are never "fixed" by
inventing narration, captions, or other content.

Batch mode takes multiple positional files and/or --batch-dir, reports
per-file results plus aggregate pass/fail counts, and can write a
--markdown-report file. --compare reports measurable deltas against
another file (resolution/duration/fps/LUFS/peak/codecs/findings) and
makes no perceptual quality claims.

Every threshold is a flag; run with --help for the full list and defaults.
Warnings do not fail the run unless --strict is given.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import sys
from dataclasses import dataclass, field
from pathlib import Path


# --------------------------------------------------------------------------
# Structured findings
# --------------------------------------------------------------------------

_SEVERITY = {"pass": "info", "warn": "warning", "error": "error"}


@dataclass
class Finding:
    level: str  # "pass" | "warn" | "error"
    category: str  # "video" | "spec" | "captions" | "fix" | "compare" | "profile"
    message: str
    code: str = ""
    severity: str = ""
    explanation: str = ""
    measured: object = None
    expected: object = None
    remediation: str = ""
    auto_fix_supported: bool = False

    def __post_init__(self):
        if not self.code:
            self.code = f"{self.category.upper()}_FINDING"
        if not self.severity:
            self.severity = _SEVERITY.get(self.level, self.level)
        if not self.explanation:
            self.explanation = self.message
        if not self.remediation:
            self.remediation = (
                "No action needed." if self.level == "pass" else
                "Review the measured value against the expected range and "
                "adjust the source export or the configured target.")
        self.auto_fix_supported = bool(self.auto_fix_supported)

    def as_dict(self):
        return {
            "level": self.level,
            "category": self.category,
            "message": self.message,
            "code": self.code,
            "severity": self.severity,
            "explanation": self.explanation,
            "measured": self.measured,
            "expected": self.expected,
            "remediation": self.remediation,
            "auto_fix_supported": self.auto_fix_supported,
        }


@dataclass
class Report:
    findings: list = field(default_factory=list)
    info: dict = field(default_factory=dict)

    def add(self, level, category, message, **diagnostics):
        finding = Finding(level, category, message, **diagnostics)
        self.findings.append(finding)
        return finding

    def ok(self, category, message, **diagnostics):
        return self.add("pass", category, message, **diagnostics)

    def warn(self, category, message, **diagnostics):
        return self.add("warn", category, message, **diagnostics)

    def error(self, category, message, **diagnostics):
        return self.add("error", category, message, **diagnostics)

    @property
    def errors(self):
        return [f for f in self.findings if f.level == "error"]

    @property
    def warnings(self):
        return [f for f in self.findings if f.level == "warn"]

    def passed(self, strict=False):
        if self.errors:
            return False
        if strict and self.warnings:
            return False
        return True

    def payload(self, strict=False):
        """Backward-compatible JSON shape plus structured diagnostics."""
        return {
            "ok": self.passed(strict=strict),
            "strict": strict,
            "info": self.info,
            "errors": [f.message for f in self.errors],
            "warnings": [f.message for f in self.warnings],
            "findings": [f.as_dict() for f in self.findings],
        }


# --------------------------------------------------------------------------
# Profiles and option resolution
# --------------------------------------------------------------------------

# Configurable workflow targets, not platform rules. Explicit flags win
# over profile-file values, which win over a named profile, which wins
# over these built-in defaults (the historical vertical defaults).
PROFILES = {
    "vertical": {
        "width": 1080, "height": 1920, "fps": 30,
        "min_duration": 3, "max_duration": 180, "aspect_ratio": "9:16",
    },
    "horizontal": {
        "width": 1920, "height": 1080, "fps": 30,
        "min_duration": 3, "max_duration": 180, "aspect_ratio": "16:9",
    },
    "square": {
        "width": 1080, "height": 1080, "fps": 30,
        "min_duration": 3, "max_duration": 180, "aspect_ratio": "1:1",
    },
}

_PROFILE_DEFAULTS = {
    "width": 1080,
    "height": 1920,
    "fps": 30,
    "min_duration": 3,
    "max_duration": 180,
    "lufs_target": -14,
    "lufs_tolerance": 1.0,
    "lufs_warn_tolerance": 2.0,
    "true_peak_max": -1.0,
    "true_peak_error": -0.8,
    "sample_rate": 48000,
    "silence_threshold_db": -50.0,
    "silence_min_duration": 2.0,
    "black_min_duration": 2.0,
    "black_picture_threshold": 0.98,
    "black_pixel_threshold": 0.10,
    "aspect_tolerance": 0.01,
    "caption_duration_tolerance": 0.5,
}

# Keys accepted in a --profile-file JSON object (snake_case, with a few
# camelCase aliases). Unknown keys are an error so typos cannot silently
# turn a target off.
_PROFILE_FILE_KEYS = {
    "width": "width", "height": "height", "fps": "fps",
    "min_duration": "min_duration", "minDuration": "min_duration",
    "max_duration": "max_duration", "maxDuration": "max_duration",
    "aspect_ratio": "aspect_ratio", "aspectRatio": "aspect_ratio",
    "lufs_target": "lufs_target", "lufsTarget": "lufs_target",
    "lufs_tolerance": "lufs_tolerance", "lufsTolerance": "lufs_tolerance",
    "lufs_warn_tolerance": "lufs_warn_tolerance",
    "lufsWarnTolerance": "lufs_warn_tolerance",
    "true_peak_max": "true_peak_max", "truePeakMax": "true_peak_max",
    "true_peak_error": "true_peak_error", "truePeakError": "true_peak_error",
    "sample_rate": "sample_rate", "sampleRate": "sample_rate",
    "video_codecs": "video_codecs", "videoCodecs": "video_codecs",
    "audio_codecs": "audio_codecs", "audioCodecs": "audio_codecs",
    "silence_threshold_db": "silence_threshold_db",
    "silenceThresholdDb": "silence_threshold_db",
    "silence_min_duration": "silence_min_duration",
    "silenceMinDuration": "silence_min_duration",
    "black_min_duration": "black_min_duration",
    "blackMinDuration": "black_min_duration",
    "aspect_tolerance": "aspect_tolerance",
    "aspectTolerance": "aspect_tolerance",
}

# Default codec allowlists. A codec outside these warns (unknown/unusual
# for this workflow); an explicit --video-codecs/--audio-codecs allowlist
# (or one from a profile file) fails instead.
DEFAULT_VIDEO_CODECS = ["h264", "hevc", "vp9", "av1", "mpeg4"]
DEFAULT_AUDIO_CODECS = ["aac", "mp3", "opus", "vorbis", "flac",
                        "pcm_s16le", "pcm_s24le", "alac"]


def _parse_aspect(value):
    """'9:16' or 0.5625 or '0.5625' -> float ratio width/height, or None."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value) if value > 0 else None
    text = str(value).strip()
    if ":" in text:
        left, _, right = text.partition(":")
        try:
            left, right = float(left), float(right)
        except ValueError:
            return None
        return left / right if right else None
    try:
        number = float(text)
    except ValueError:
        return None
    return number if number > 0 else None


def _aspect_label(ratio):
    if not ratio:
        return None
    for label, value in (("9:16", 9 / 16), ("16:9", 16 / 9),
                         ("1:1", 1.0), ("4:5", 4 / 5), ("3:4", 3 / 4),
                         ("4:3", 4 / 3)):
        if abs(ratio - value) < 0.001:
            return label
    return f"{ratio:.4f}"


def _codec_list(value):
    if value is None:
        return None
    if isinstance(value, str):
        items = [part.strip().lower() for part in value.split(",")]
    elif isinstance(value, list):
        items = [str(part).strip().lower() for part in value]
    else:
        return None
    return [item for item in items if item]


def resolve_opts(opts):
    """Apply profile/profile-file/defaults under explicit flags, in place.

    Idempotent: a resolved namespace is returned unchanged, so batch and
    revalidation runs share one resolution. Profile problems are recorded
    on opts._profile_error and surfaced as a FAIL finding by the checks;
    a bad profile never silently passes.
    """
    if getattr(opts, "_resolved", False):
        return opts
    opts._resolved = True
    opts._profile_error = None
    opts._profile_name = getattr(opts, "profile", None)
    opts._aspect_explicit = None
    opts._profile_aspect = None
    opts._video_codecs_explicit = getattr(opts, "video_codecs", None) is not None
    opts._audio_codecs_explicit = getattr(opts, "audio_codecs", None) is not None
    opts._sample_rate_explicit = getattr(opts, "sample_rate", None) is not None

    explicit = {key: getattr(opts, key, None)
                for key in list(_PROFILE_DEFAULTS) + ["aspect_ratio"]}
    explicit = {k: v for k, v in explicit.items() if v is not None}

    values = dict(_PROFILE_DEFAULTS)
    profile_name = getattr(opts, "profile", None)
    if profile_name:
        profile = PROFILES.get(profile_name)
        if profile is None:
            opts._profile_error = (
                f"unknown profile {profile_name!r}; choose one of "
                f"{', '.join(sorted(PROFILES))}")
        else:
            for key, value in profile.items():
                if key == "aspect_ratio":
                    opts._profile_aspect = _parse_aspect(value)
                else:
                    values[key] = value

    profile_file = getattr(opts, "profile_file", None)
    if profile_file:
        file_values, error = _load_profile_file(profile_file)
        if error:
            opts._profile_error = error
        else:
            for key, value in file_values.items():
                if key == "aspect_ratio":
                    opts._aspect_explicit = _parse_aspect(value)
                    if opts._aspect_explicit is None:
                        opts._profile_error = (
                            f"profile file aspect_ratio {value!r} is not a "
                            "ratio like '9:16' or a positive number")
                elif key in ("video_codecs", "audio_codecs"):
                    if getattr(opts, key, None) is None:
                        setattr(opts, key, value)
                        setattr(opts, f"_{key}_explicit", True)
                else:
                    values[key] = value
                    if key == "sample_rate":
                        opts._sample_rate_explicit = True

    # Explicit flags override everything above.
    for key, value in explicit.items():
        if key == "aspect_ratio":
            opts._aspect_explicit = _parse_aspect(value)
            if opts._aspect_explicit is None:
                opts._profile_error = (
                    f"--aspect-ratio {value!r} is not a ratio like '9:16' "
                    "or a positive number")
        else:
            values[key] = value
    for key, value in values.items():
        setattr(opts, key, value)

    opts.video_codecs = _codec_list(getattr(opts, "video_codecs", None)) \
        or list(DEFAULT_VIDEO_CODECS)
    opts.audio_codecs = _codec_list(getattr(opts, "audio_codecs", None)) \
        or list(DEFAULT_AUDIO_CODECS)
    return opts


def _load_profile_file(path):
    p = Path(path)
    if not p.is_file():
        return None, f"profile file not found: {p}"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"invalid profile file {p}: {exc}"
    if not isinstance(data, dict):
        return None, f"profile file {p} must contain a JSON object"
    values = {}
    for key, value in data.items():
        target = _PROFILE_FILE_KEYS.get(key)
        if target is None:
            return None, (f"unknown key {key!r} in profile file {p}; "
                          f"allowed keys: {', '.join(sorted(set(_PROFILE_FILE_KEYS)))}")
        if target in ("video_codecs", "audio_codecs"):
            codecs = _codec_list(value)
            if not codecs:
                return None, f"profile file {key} must be a non-empty list or comma string"
            values[target] = codecs
        elif target == "aspect_ratio":
            values[target] = value
        else:
            try:
                number = float(value)
            except (TypeError, ValueError):
                return None, f"profile file {key} is not a number: {value!r}"
            if target in ("width", "height", "sample_rate"):
                number = int(number)
            values[target] = number
    return values, None


def _expected_aspect(opts):
    """Explicit aspect, else derived from target dimensions, else profile."""
    if getattr(opts, "_aspect_explicit", None):
        return opts._aspect_explicit
    width, height = getattr(opts, "width", 0), getattr(opts, "height", 0)
    if width and height:
        return width / height
    return getattr(opts, "_profile_aspect", None)


def _profile_finding(opts, rep):
    """Record a profile error as a FAIL. Returns True if one was added."""
    resolve_opts(opts)
    if getattr(opts, "_profile_error", None):
        rep.error("profile", opts._profile_error,
                  code="PROFILE_INVALID",
                  explanation="The configured profile could not be applied, "
                              "so no target from it can be trusted.",
                  measured=getattr(opts, "profile_file", None)
                  or getattr(opts, "profile", None),
                  expected="a valid profile name or profile-file JSON object",
                  remediation="Fix the profile name or profile file, then re-run. "
                              "The run fails closed instead of guessing targets.")
        return True
    return False


# --------------------------------------------------------------------------
# Video checks
# --------------------------------------------------------------------------

def probe(path):
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        raise RuntimeError("ffprobe timed out after 60s")
    if r.returncode:
        raise RuntimeError(f"ffprobe failed: {r.stderr.strip()[-400:]}")
    return json.loads(r.stdout)


def measure_loudness_full(path):
    """Decoded loudnorm measurement dict, or None if unmeasurable.

    Keys mirror ffmpeg loudnorm print_format=json: input_i, input_tp,
    input_lra, input_thresh, target_offset (floats; -inf for silence).
    """
    try:
        r = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(path), "-vn",
             "-af", "loudnorm=I=-14:TP=-1:LRA=7:print_format=json",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return None
    if r.returncode:
        return None
    m = re.search(r'\{\s*"input_i".*?\}', r.stderr, re.S)
    if not m:
        return None
    try:
        raw = json.loads(m.group(0))
        return {key: float(raw[key]) for key in
                ("input_i", "input_tp", "input_lra", "input_thresh",
                 "target_offset") if key in raw}
    except (TypeError, ValueError, json.JSONDecodeError):
        return None


def measure_loudness(path):
    """(lufs_i, true_peak_dbtp) or None if unmeasurable (e.g. silence)."""
    full = measure_loudness_full(path)
    if not full or "input_i" not in full or "input_tp" not in full:
        return None
    return full["input_i"], full["input_tp"]


def detect_silence(path, threshold_db, min_duration, total_duration=None):
    """Sustained-silence segments via ffmpeg silencedetect.

    Returns (segments, error) where segments are dicts with
    start/end/duration seconds and error is None on success.
    """
    try:
        r = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(path), "-vn",
             "-af", f"silencedetect=noise={threshold_db}dB:d={min_duration}",
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return [], "ffmpeg silencedetect timed out after 300s"
    if r.returncode:
        return [], f"ffmpeg silencedetect failed: {r.stderr.strip()[-300:]}"
    segments = []
    start = None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m:
            start = float(m.group(1))
            continue
        m = re.search(r"silence_end:\s*([0-9.]+)\s*\|\s*"
                      r"silence_duration:\s*([0-9.]+)", line)
        if m:
            end, duration = float(m.group(1)), float(m.group(2))
            segments.append({
                "start": round(start if start is not None else end - duration, 3),
                "end": round(end, 3),
                "duration": round(duration, 3),
            })
            start = None
    if start is not None and total_duration:
        segments.append({
            "start": round(start, 3),
            "end": round(total_duration, 3),
            "duration": round(total_duration - start, 3),
        })
    return segments, None


def detect_black(path, min_duration, picture_threshold, pixel_threshold):
    """Sustained black-frame segments via ffmpeg blackdetect.

    Returns (segments, error). A frame counts as black when at least
    picture_threshold of its pixels are below pixel_threshold luma.
    """
    try:
        r = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(path), "-an",
             "-vf", (f"blackdetect=d={min_duration}"
                     f":pic_th={picture_threshold}"
                     f":pix_th={pixel_threshold}"),
             "-f", "null", "-"],
            capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return [], "ffmpeg blackdetect timed out after 300s"
    if r.returncode:
        return [], f"ffmpeg blackdetect failed: {r.stderr.strip()[-300:]}"
    segments = []
    for m in re.finditer(r"black_start:([0-9.]+)\s+black_end:([0-9.]+)\s+"
                         r"black_duration:([0-9.]+)", r.stderr):
        segments.append({
            "start": round(float(m.group(1)), 3),
            "end": round(float(m.group(2)), 3),
            "duration": round(float(m.group(3)), 3),
        })
    return segments, None


def _fps_of(stream):
    rate = stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "0/1"
    try:
        num, den = rate.split("/")
        return float(num) / float(den) if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        return 0.0


def _codec_finding(rep, kind, codec, allowlist, explicit):
    code = f"VIDEO_{kind.upper()}_CODEC"
    expected = ", ".join(allowlist)
    if codec and codec.lower() in allowlist:
        rep.ok("video", f"{kind} codec {codec}", code=code,
               measured=codec, expected=expected,
               explanation=f"The {kind} codec is in the configured allowlist.")
    elif explicit:
        rep.error("video",
                  f"{kind} codec {codec} not in allowlist ({expected})",
                  code=code, measured=codec, expected=expected,
                  explanation=f"An explicit {kind} codec allowlist was "
                              "configured and this file does not meet it.",
                  remediation=f"Re-export with one of: {expected}, or run "
                              "--fix --yes to convert to "
                              f"{'h264' if kind == 'video' else 'aac'}.",
                  auto_fix_supported=True)
    else:
        rep.warn("video",
                 f"{kind} codec {codec} is not a known/common codec for "
                 f"this workflow (default allowlist: {expected})",
                 code=code, measured=codec, expected=expected,
                 explanation="No explicit allowlist was configured, so an "
                             "unknown codec warns instead of failing; some "
                             "players/platforms may not decode it.",
                 remediation="Re-export with a common codec, set an explicit "
                             f"--{kind}-codecs allowlist, or run --fix --yes "
                             "to convert.",
                 auto_fix_supported=True)


def check_video(path, opts, rep):
    resolve_opts(opts)
    if _profile_finding(opts, rep):
        return
    p = Path(path)
    rep.info["file"] = str(p)
    if getattr(opts, "_profile_name", None):
        rep.info["profile"] = opts._profile_name
    if not p.is_file() or p.stat().st_size == 0:
        rep.error("video", f"file missing or empty: {p}",
                  code="VIDEO_FILE_MISSING",
                  explanation="There is no readable media file to check; "
                              "this is a failure, never a pass.",
                  measured=str(p), expected="an existing, non-empty media file",
                  remediation="Check the path and that the render/export "
                              "actually produced the file.")
        return
    for tool in ("ffprobe", "ffmpeg"):
        if shutil.which(tool) is None:
            rep.error("video", f"{tool} not found on PATH; install ffmpeg "
                               "to run the video checks",
                      code="VIDEO_TOOL_MISSING",
                      explanation="Without ffprobe/ffmpeg the encoded file "
                                  "cannot be measured, so the video checks "
                                  "fail closed instead of passing silently.",
                      measured=tool, expected="ffmpeg and ffprobe on PATH",
                      remediation="Install ffmpeg, then re-run the check.")
            return
    try:
        data = probe(p)
    except Exception as exc:  # ffprobe error / bad JSON / timeout
        rep.error("video", f"corrupted or unreadable media: {exc}",
                  code="VIDEO_PROBE_FAILED",
                  explanation="ffprobe could not read this file, so it is "
                              "corrupted, truncated, or not media at all. "
                              "A probe failure is always a FAIL, never a PASS.",
                  measured=str(p),
                  expected="media ffprobe can parse with at least one stream",
                  remediation="Re-export/re-render the file; do not publish "
                              "a file the prober cannot read.")
        return

    streams = data.get("streams") or []
    if not streams:
        rep.error("video", "corrupted or unreadable media: no streams found",
                  code="VIDEO_PROBE_FAILED",
                  explanation="ffprobe parsed the container but found no "
                              "streams, so there is nothing publishable here.",
                  measured=0, expected="at least one video stream",
                  remediation="Re-export/re-render the file.")
        return
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt_dur = float(data.get("format", {}).get("duration") or 0)
    rep.info["format"] = data.get("format", {}).get("format_name")

    video_dur = None
    if video is None:
        rep.error("video", "no video stream",
                  code="VIDEO_STREAM_MISSING",
                  explanation="The file has no video stream to publish.",
                  measured=[s.get("codec_type") for s in streams],
                  expected="one video stream",
                  remediation="Re-export with a video track; correction mode "
                              "cannot invent picture content.")
    else:
        w, h = video.get("width"), video.get("height")
        rep.info.update(width=w, height=h,
                        video_codec=video.get("codec_name"))
        dims_ok = True
        if opts.width and w != opts.width:
            dims_ok = False
            rep.error("video", f"width {w} != expected {opts.width}",
                      code="VIDEO_WIDTH", measured=w, expected=opts.width,
                      explanation="Encoded width does not match the "
                                  "configured target.",
                      remediation="Fix the export preset, or run --fix --yes "
                                  "to scale/pad to the target resolution.",
                      auto_fix_supported=True)
        if opts.height and h != opts.height:
            dims_ok = False
            rep.error("video", f"height {h} != expected {opts.height}",
                      code="VIDEO_HEIGHT", measured=h, expected=opts.height,
                      explanation="Encoded height does not match the "
                                  "configured target.",
                      remediation="Fix the export preset, or run --fix --yes "
                                  "to scale/pad to the target resolution.",
                      auto_fix_supported=True)
        if dims_ok:
            rep.ok("video", f"dimensions {w}x{h}", code="VIDEO_DIMENSIONS",
                   measured=f"{w}x{h}",
                   expected=f"{opts.width or 'any'}x{opts.height or 'any'}",
                   explanation="Encoded dimensions match the configured target.")
        if w and h:
            ratio = w / h
            rep.info["aspect_ratio"] = round(ratio, 4)
            expected_ratio = _expected_aspect(opts)
            if expected_ratio:
                rel = abs(ratio - expected_ratio) / expected_ratio
                label = _aspect_label(expected_ratio)
                if rel > opts.aspect_tolerance:
                    rep.error("video",
                              f"aspect ratio {ratio:.4f} ({w}x{h}) != "
                              f"expected {label} ({expected_ratio:.4f})",
                              code="VIDEO_ASPECT_RATIO",
                              measured=round(ratio, 4),
                              expected=label,
                              explanation="The frame shape does not match "
                                          "the configured profile/target "
                                          "aspect ratio.",
                              remediation="Re-export at the target aspect, or "
                                          "run --fix --yes to scale preserving "
                                          "aspect and pad to the target frame.",
                              auto_fix_supported=True)
                else:
                    rep.ok("video",
                           f"aspect ratio {_aspect_label(ratio)} ({ratio:.4f})",
                           code="VIDEO_ASPECT_RATIO",
                           measured=round(ratio, 4), expected=label,
                           explanation="Frame shape matches the configured "
                                       "aspect ratio target.")
        _codec_finding(rep, "video", video.get("codec_name"),
                       opts.video_codecs, opts._video_codecs_explicit)

        fps = _fps_of(video)
        rep.info["fps"] = round(fps, 3)
        if opts.fps:
            if abs(fps - opts.fps) > opts.fps_tolerance:
                rep.error("video", f"fps {fps:.2f} != expected {opts.fps} "
                                   f"(tolerance {opts.fps_tolerance})",
                          code="VIDEO_FPS", measured=round(fps, 3),
                          expected=f"{opts.fps} +/-{opts.fps_tolerance}",
                          explanation="Average frame rate does not match the "
                                      "configured target.",
                          remediation="Fix the export preset, or run "
                                      "--fix --yes to normalize fps.",
                          auto_fix_supported=True)
            else:
                rep.ok("video", f"fps {fps:.2f}", code="VIDEO_FPS",
                       measured=round(fps, 3), expected=opts.fps,
                       explanation="Average frame rate matches the target.")

        video_dur = float(video.get("duration") or fmt_dur or 0)
        rep.info["video_duration"] = round(video_dur, 3)
        rep.info["duration"] = round(video_dur, 3)
        if video_dur < opts.min_duration or video_dur > opts.max_duration:
            rep.error("video", f"duration {video_dur:.2f}s outside "
                               f"{opts.min_duration}-{opts.max_duration}s range",
                      code="VIDEO_DURATION", measured=round(video_dur, 3),
                      expected=f"{opts.min_duration}-{opts.max_duration}s",
                      explanation="Duration is outside the configured "
                                  "profile/target range (a workflow target, "
                                  "not a platform rule).",
                      remediation="Trim/extend the edit or adjust the "
                                  "configured range; correction mode does "
                                  "not invent or cut content.")
        else:
            rep.ok("video", f"duration {video_dur:.2f}s",
                   code="VIDEO_DURATION", measured=round(video_dur, 3),
                   expected=f"{opts.min_duration}-{opts.max_duration}s",
                   explanation="Duration is inside the configured range.")
        if opts.expected_duration is not None and \
                abs(video_dur - opts.expected_duration) > opts.duration_tolerance:
            rep.error("video", f"duration {video_dur:.2f}s differs from expected "
                               f"{opts.expected_duration:.2f}s by more than "
                               f"{opts.duration_tolerance}s",
                      code="VIDEO_DURATION_EXPECTED",
                      measured=round(video_dur, 3),
                      expected=f"{opts.expected_duration} "
                               f"+/-{opts.duration_tolerance}s",
                      explanation="Duration does not match the exact "
                                  "expected duration that was configured.",
                      remediation="Check for a truncated/extended render or "
                                  "a wrong file.")

        nb = video.get("nb_frames")
        rep.info["nb_frames"] = nb
        if nb and fps and video_dur:
            expected = video_dur * fps
            drift = abs(int(nb) - expected)
            if drift > max(10, expected * 0.10):
                rep.error("video", f"frame count {nb} vs duration*fps "
                                   f"{expected:.0f} (drift {drift:.0f} frames)",
                          code="VIDEO_FRAME_COUNT", measured=int(nb),
                          expected=round(expected),
                          explanation="Container frame count disagrees with "
                                      "duration*fps, suggesting dropped "
                                      "frames or broken timestamps.",
                          remediation="Re-export; check the render for "
                                      "dropped frames.")
            elif drift > max(3, expected * 0.02):
                rep.warn("video", f"frame count {nb} vs duration*fps "
                                  f"{expected:.0f}",
                         code="VIDEO_FRAME_COUNT", measured=int(nb),
                         expected=round(expected),
                         explanation="Container frame count is slightly off "
                                     "duration*fps.",
                         remediation="Watch for stutter; re-export if frames "
                                     "were dropped.")
            else:
                rep.ok("video", f"frame count {nb} matches duration*fps",
                       code="VIDEO_FRAME_COUNT", measured=int(nb),
                       expected=round(expected),
                       explanation="Frame count agrees with duration*fps.")

        if getattr(opts, "skip_black", False):
            rep.ok("video", "black-frame check skipped (--skip-black)",
                   code="VIDEO_BLACK_FRAMES_SKIPPED",
                   explanation="The sustained black-frame check was "
                               "explicitly skipped by flag; this is not "
                               "evidence the video has no black frames.",
                   expected="not checked")
        else:
            segments, error = detect_black(
                p, opts.black_min_duration, opts.black_picture_threshold,
                opts.black_pixel_threshold)
            rep.info["black_segments"] = segments
            if error:
                rep.error("video", error, code="VIDEO_BLACK_CHECK_FAILED",
                          explanation="The black-frame check could not run, "
                                      "so it fails closed instead of passing.",
                          measured=str(p), expected="ffmpeg blackdetect runs",
                          remediation="Check the file decodes; re-export if "
                                      "it does not.")
            elif segments:
                longest = max(s["duration"] for s in segments)
                rep.error("video",
                          f"sustained black frames: {len(segments)} segment(s), "
                          f"longest {longest:.2f}s "
                          f"(first at {segments[0]['start']:.2f}s)",
                          code="VIDEO_BLACK_FRAMES",
                          measured=segments,
                          expected=f"no black segment >= "
                                   f"{opts.black_min_duration}s",
                          explanation="A sustained near-black segment usually "
                                      "means a missing clip, a failed render "
                                      "layer, or dead air viewers swipe past.",
                          remediation="Find the black segment in the edit and "
                                      "fix the missing/failing layer; if it is "
                                      "intentional, raise "
                                      "--black-min-duration or pass "
                                      "--skip-black. Correction mode cannot "
                                      "invent picture content.")
            else:
                rep.ok("video",
                       f"no sustained black frames >= "
                       f"{opts.black_min_duration}s",
                       code="VIDEO_BLACK_FRAMES", measured=[],
                       expected=f"no black segment >= "
                                f"{opts.black_min_duration}s",
                       explanation="ffmpeg blackdetect found no sustained "
                                   "near-black segment.")

    if opts.require_audio and audio is None:
        rep.error("video", "no audio stream (use --no-audio if intentional)",
                  code="VIDEO_AUDIO_MISSING",
                  explanation="The file has no audio track. Correction mode "
                              "never invents narration or other audio.",
                  measured=None, expected="one audio stream",
                  remediation="Add the narration/audio track in the edit "
                              "and re-export, or pass --no-audio if silence "
                              "is intentional.",
                  auto_fix_supported=False)
    elif audio is not None:
        rep.info["audio_codec"] = audio.get("codec_name")
        rep.info["audio_channels"] = audio.get("channels")
        try:
            sample_rate = int(audio.get("sample_rate") or 0) or None
        except (TypeError, ValueError):
            sample_rate = None
        rep.info["sample_rate"] = sample_rate
        audio_dur = float(audio.get("duration") or 0)
        rep.info["audio_duration"] = round(audio_dur, 3)
        _codec_finding(rep, "audio", audio.get("codec_name"),
                       opts.audio_codecs, opts._audio_codecs_explicit)
        if sample_rate:
            if sample_rate == opts.sample_rate:
                rep.ok("video", f"sample rate {sample_rate} Hz",
                       code="VIDEO_SAMPLE_RATE", measured=sample_rate,
                       expected=opts.sample_rate,
                       explanation="Audio sample rate matches the target.")
            elif opts._sample_rate_explicit:
                rep.error("video",
                          f"sample rate {sample_rate} Hz != expected "
                          f"{opts.sample_rate} Hz",
                          code="VIDEO_SAMPLE_RATE", measured=sample_rate,
                          expected=opts.sample_rate,
                          explanation="An explicit sample-rate target was "
                                      "configured and this file misses it.",
                          remediation="Re-export at the target sample rate, "
                                      "or run --fix --yes to convert.",
                          auto_fix_supported=True)
            else:
                rep.warn("video",
                         f"sample rate {sample_rate} Hz (target "
                         f"{opts.sample_rate} Hz)",
                         code="VIDEO_SAMPLE_RATE", measured=sample_rate,
                         expected=opts.sample_rate,
                         explanation="No explicit sample-rate target was "
                                     "configured, so a non-target rate warns "
                                     "instead of failing.",
                         remediation="Re-export at the target rate, set "
                                     "--sample-rate explicitly to gate on "
                                     "it, or run --fix --yes to convert.",
                         auto_fix_supported=True)
        if video_dur and audio_dur:
            mismatch = abs(audio_dur - video_dur)
            rep.info["av_mismatch"] = round(mismatch, 3)
            if mismatch > opts.av_tolerance:
                rep.error("video", f"A/V duration mismatch: video "
                                   f"{video_dur:.2f}s vs audio {audio_dur:.2f}s "
                                   f"({mismatch:.2f}s > {opts.av_tolerance}s)",
                          code="VIDEO_AV_MISMATCH",
                          measured=round(mismatch, 3),
                          expected=f"<= {opts.av_tolerance}s",
                          explanation="Audio and video lengths disagree, so "
                                      "one track ends early or runs long.",
                          remediation="Check the export for a truncated "
                                      "track; re-export both tracks together.")
            else:
                rep.ok("video", f"A/V durations agree within {mismatch:.2f}s",
                       code="VIDEO_AV_MISMATCH", measured=round(mismatch, 3),
                       expected=f"<= {opts.av_tolerance}s",
                       explanation="Audio and video lengths agree.")
        if getattr(opts, "skip_silence", False):
            rep.ok("video", "silence check skipped (--skip-silence)",
                   code="VIDEO_SILENCE_SKIPPED",
                   explanation="The sustained-silence check was explicitly "
                               "skipped by flag; this is not evidence the "
                               "audio has no silent segments.",
                   expected="not checked")
        else:
            segments, error = detect_silence(
                p, opts.silence_threshold_db, opts.silence_min_duration,
                total_duration=video_dur or audio_dur or fmt_dur)
            rep.info["silence_segments"] = segments
            if error:
                rep.error("video", error, code="VIDEO_SILENCE_CHECK_FAILED",
                          explanation="The silence check could not run, so "
                                      "it fails closed instead of passing.",
                          measured=str(p),
                          expected="ffmpeg silencedetect runs",
                          remediation="Check the audio decodes; re-export if "
                                      "it does not.")
            elif segments:
                longest = max(s["duration"] for s in segments)
                rep.error("video",
                          f"sustained silence: {len(segments)} segment(s) "
                          f"below {opts.silence_threshold_db:g} dB, longest "
                          f"{longest:.2f}s (first at {segments[0]['start']:.2f}s)",
                          code="VIDEO_SILENCE", measured=segments,
                          expected=f"no silence >= "
                                   f"{opts.silence_min_duration}s below "
                                   f"{opts.silence_threshold_db:g} dB",
                          explanation="A sustained silent segment usually "
                                      "means missing narration/audio or a "
                                      "muted layer. Integrated loudness alone "
                                      "cannot see a silent hole in the middle.",
                          remediation="Restore the missing audio in the edit; "
                                      "if the pause is intentional, raise "
                                      "--silence-min-duration, lower "
                                      "--silence-threshold-db, or pass "
                                      "--skip-silence. Correction mode never "
                                      "invents narration.")
            else:
                rep.ok("video",
                       f"no sustained silence >= {opts.silence_min_duration}s "
                       f"below {opts.silence_threshold_db:g} dB",
                       code="VIDEO_SILENCE", measured=[],
                       expected=f"no silence >= {opts.silence_min_duration}s",
                       explanation="ffmpeg silencedetect found no sustained "
                                   "silent segment.")
        if not opts.skip_loudness:
            loud = measure_loudness(p)
            if loud is None or loud[0] == float("-inf"):
                rep.error("video", "could not measure decoded loudness "
                                   "(silent or unreadable audio?)",
                          code="VIDEO_LOUDNESS_UNMEASURABLE",
                          explanation="The decoded audio has no measurable "
                                      "integrated loudness, which means it is "
                                      "silent or unreadable.",
                          measured=None,
                          expected=f"{opts.lufs_target} LUFS "
                                   f"+/-{opts.lufs_warn_tolerance}",
                          remediation="Restore real audio in the edit; "
                                      "loudness normalization cannot create "
                                      "sound from silence.")
            else:
                lufs, peak = loud
                rep.info["lufs_i"] = round(lufs, 2)
                rep.info["true_peak_dbtp"] = round(peak, 2)
                delta = abs(lufs - opts.lufs_target)
                if delta <= opts.lufs_tolerance:
                    rep.ok("video", f"loudness {lufs:.1f} LUFS "
                                    f"(target {opts.lufs_target} "
                                    f"+/-{opts.lufs_tolerance})",
                           code="VIDEO_LOUDNESS", measured=round(lufs, 2),
                           expected=f"{opts.lufs_target} "
                                    f"+/-{opts.lufs_tolerance} LUFS",
                           explanation="Decoded integrated loudness is on "
                                       "target.")
                elif delta <= opts.lufs_warn_tolerance:
                    rep.warn("video", f"loudness {lufs:.1f} LUFS is "
                                      f"{delta:.1f} from target "
                                      f"{opts.lufs_target}",
                             code="VIDEO_LOUDNESS", measured=round(lufs, 2),
                             expected=f"{opts.lufs_target} "
                                      f"+/-{opts.lufs_tolerance} LUFS",
                             explanation="Decoded integrated loudness is "
                                         "close to but not on target; "
                                         "platforms will turn it up or down.",
                             remediation="Re-normalize with loudnorm, or run "
                                         "--fix --yes (two-pass loudnorm).",
                             auto_fix_supported=True)
                else:
                    rep.error("video", f"loudness {lufs:.1f} LUFS outside "
                                       f"{opts.lufs_target}"
                                       f"+/-{opts.lufs_warn_tolerance}",
                              code="VIDEO_LOUDNESS", measured=round(lufs, 2),
                              expected=f"{opts.lufs_target} "
                                       f"+/-{opts.lufs_warn_tolerance} LUFS",
                              explanation="Decoded integrated loudness is far "
                                          "from target; viewers hear it as "
                                          "too quiet or too loud.",
                              remediation="Re-normalize with loudnorm, or run "
                                          "--fix --yes (two-pass loudnorm "
                                          "with measured values).",
                              auto_fix_supported=True)
                if peak > opts.true_peak_error:
                    rep.error("video", f"true peak {peak:.1f} dBTP above "
                                       f"{opts.true_peak_error} (clipping risk)",
                              code="VIDEO_TRUE_PEAK", measured=round(peak, 2),
                              expected=f"<= {opts.true_peak_max} dBTP",
                              explanation="True peak is high enough to clip "
                                          "on decode/platform re-encode.",
                              remediation="Lower the ceiling with loudnorm "
                                          f"TP={opts.true_peak_max}, or run "
                                          "--fix --yes.",
                              auto_fix_supported=True)
                elif peak > opts.true_peak_max:
                    rep.warn("video", f"true peak {peak:.1f} dBTP slightly "
                                      f"above {opts.true_peak_max} target",
                             code="VIDEO_TRUE_PEAK", measured=round(peak, 2),
                             expected=f"<= {opts.true_peak_max} dBTP",
                             explanation="True peak is slightly above the "
                                         "configured ceiling.",
                             remediation="Re-normalize with a lower true-peak "
                                         "ceiling, or run --fix --yes.",
                             auto_fix_supported=True)
                else:
                    rep.ok("video", f"true peak {peak:.1f} dBTP",
                           code="VIDEO_TRUE_PEAK", measured=round(peak, 2),
                           expected=f"<= {opts.true_peak_max} dBTP",
                           explanation="True peak is under the configured "
                                       "ceiling.")


# --------------------------------------------------------------------------
# Spec checks
# --------------------------------------------------------------------------

def _first(spec, *keys):
    for key in keys:
        if isinstance(spec, dict) and spec.get(key) is not None:
            return spec[key]
    return None


def _script_texts(spec):
    raw = _first(spec, "lines", "beats", "script", "narration")
    if raw is None:
        return []
    if isinstance(raw, str):
        return [raw] if raw.strip() else []
    texts = []
    for item in raw if isinstance(raw, list) else []:
        text = item
        if isinstance(item, dict):
            text = _first(item, "text", "line", "narration")
        if text and str(text).strip():
            texts.append(str(text).strip())
    return texts


def check_spec(spec, opts, rep):
    resolve_opts(opts)
    if _profile_finding(opts, rep):
        return
    if not isinstance(spec, dict):
        rep.error("spec", "spec must be a JSON object", code="SPEC_NOT_OBJECT",
                  measured=type(spec).__name__, expected="JSON object",
                  explanation="The spec plan must be a JSON object of fields.",
                  remediation="Wrap the spec fields in a JSON object; see "
                              "examples/sample-spec.json.")
        return

    # Title
    title = str(spec.get("title") or "").strip()
    if not title:
        rep.warn("spec", "no title in spec", code="SPEC_TITLE_MISSING",
                 measured=None,
                 expected=f"{opts.title_min_words}-{opts.title_max_words} words",
                 explanation="No title was planned in the spec.",
                 remediation="Add a title to the spec before rendering.")
    else:
        words = len(title.split())
        rep.info["title_words"] = words
        if not (opts.title_min_words <= words <= opts.title_max_words):
            rep.warn("spec", f"title is {words} words; target "
                             f"{opts.title_min_words}-{opts.title_max_words}",
                     code="SPEC_TITLE_LENGTH", measured=words,
                     expected=f"{opts.title_min_words}-{opts.title_max_words} words",
                     explanation="Title length is outside the configured "
                                 "word range.",
                     remediation="Shorten or expand the title to fit the range.")
        else:
            rep.ok("spec", f"title {words} words", code="SPEC_TITLE_LENGTH",
                   measured=words,
                   expected=f"{opts.title_min_words}-{opts.title_max_words} words",
                   explanation="Title length is inside the configured range.")

    # Target duration
    dur = _first(spec, "duration", "targetDuration", "target_duration",
                 "durationSeconds")
    if dur is not None:
        try:
            dur = float(dur)
            rep.info["spec_duration"] = dur
            if dur < opts.min_duration or dur > opts.max_duration:
                rep.warn("spec", f"target duration {dur}s outside "
                                 f"{opts.min_duration}-{opts.max_duration}s range",
                         code="SPEC_DURATION", measured=dur,
                         expected=f"{opts.min_duration}-{opts.max_duration}s",
                         explanation="Planned duration is outside the "
                                     "configured range.",
                         remediation="Adjust the planned duration or the "
                                     "configured range.")
        except (TypeError, ValueError):
            rep.error("spec", f"duration is not a number: {dur!r}",
                      code="SPEC_DURATION", measured=repr(dur),
                      expected="number of seconds",
                      explanation="The spec duration field is not numeric.",
                      remediation="Set duration to a number of seconds.")
            dur = None

    # Script length vs duration (~2.9 words/sec of natural narration)
    texts = _script_texts(spec)
    total_words = sum(len(t.split()) for t in texts)
    rep.info["script_words"] = total_words
    if not texts:
        rep.warn("spec", "no lines/beats/script in spec; cannot check "
                         "script length against duration",
                 code="SPEC_SCRIPT_MISSING", measured=0,
                 expected="lines/beats/script text",
                 explanation="Without script text the narration length "
                             "cannot be checked against the target duration.",
                 remediation="Add lines/beats/script to the spec.")
    elif dur:
        implied = total_words / opts.words_per_second
        rep.info["implied_duration"] = round(implied, 2)
        deviation = abs(implied - dur) / dur * 100
        msg = (f"script {total_words} words ~= {implied:.1f}s at "
               f"{opts.words_per_second} words/s vs target {dur}s "
               f"({deviation:.0f}% off)")
        diag = dict(code="SPEC_SCRIPT_LENGTH",
                    measured={"words": total_words,
                              "implied_seconds": round(implied, 2),
                              "deviation_pct": round(deviation, 1)},
                    expected=f"{dur}s +/-{opts.script_warn_pct}% at "
                             f"{opts.words_per_second} words/s",
                    explanation="Narration word count implies a duration "
                                "that may not fit the planned slot.",
                    remediation="Cut or add words to fit the slot; do not "
                                "fix it with playback speed.")
        if deviation > opts.script_error_pct:
            rep.error("spec", msg, **diag)
        elif deviation > opts.script_warn_pct:
            rep.warn("spec", msg, **diag)
        else:
            rep.ok("spec", msg, **{**diag,
                                   "explanation": "Script length fits the "
                                                  "target duration at the "
                                                  "configured narration pace.",
                                   "remediation": "No action needed."})
    else:
        rep.warn("spec", f"script is {total_words} words but spec has no "
                         "target duration to check it against",
                 code="SPEC_SCRIPT_LENGTH", measured=total_words,
                 expected="target duration in spec",
                 explanation="Script length cannot be checked without a "
                             "target duration.",
                 remediation="Add a duration/targetDuration to the spec.")

    # Canvas, if declared
    for key, expected in (("width", opts.width), ("height", opts.height)):
        if spec.get(key) is not None and expected and spec[key] != expected:
            rep.warn("spec", f"spec {key} {spec[key]} != expected {expected}",
                     code="SPEC_CANVAS", measured=spec[key], expected=expected,
                     explanation="Declared canvas size disagrees with the "
                                 "configured target.",
                     remediation="Align the spec canvas with the export "
                                 "target/profile.")

    # Captions block: font size, position, safe zone
    captions = spec.get("captions")
    cap = captions if isinstance(captions, dict) else {}
    if captions is False or cap.get("enabled") is False:
        rep.warn("spec", "captions disabled; most short-form viewers watch muted",
                 code="SPEC_CAPTIONS_DISABLED", measured=False,
                 expected="captions enabled",
                 explanation="The spec disables captions.",
                 remediation="Enable captions in the spec/render.")
    font = _first(cap, "fontSize", "font_size") or \
        _first(spec, "captionFontSize", "caption_font_size")
    if font is not None:
        try:
            font = float(font)
            if not (opts.caption_font_min <= font <= opts.caption_font_max):
                rep.warn("spec", f"caption font {font:.0f}px outside "
                                 f"{opts.caption_font_min}-"
                                 f"{opts.caption_font_max}px legibility range "
                                 f"for a {opts.width}px-wide canvas",
                         code="SPEC_CAPTION_FONT", measured=font,
                         expected=f"{opts.caption_font_min}-"
                                  f"{opts.caption_font_max}px",
                         explanation="Declared caption font size is outside "
                                     "the legibility range. This checks the "
                                     "spec fields only, not burned-in pixels.",
                         remediation="Set the caption font size inside the "
                                     "range for the canvas width.")
            else:
                rep.ok("spec", f"caption font {font:.0f}px",
                       code="SPEC_CAPTION_FONT", measured=font,
                       expected=f"{opts.caption_font_min}-"
                                f"{opts.caption_font_max}px",
                       explanation="Declared caption font size is inside "
                                   "the legibility range (spec fields only; "
                                   "burned-in pixels are not inspected).")
        except (TypeError, ValueError):
            rep.error("spec", f"caption font size is not a number: {font!r}",
                      code="SPEC_CAPTION_FONT", measured=repr(font),
                      expected="number (px)",
                      explanation="Caption font size is not numeric.",
                      remediation="Set fontSize to a number of pixels.")
    top = _first(cap, "top", "y") or _first(spec, "captionTop", "caption_top")
    if top is not None and opts.height:
        try:
            top = float(top)
            # Keep clear of the top title area and the bottom caption/UI
            # stack (~22% of frame height on the major platforms).
            bottom_limit = opts.height * 0.78
            if top < 80:
                rep.warn("spec", f"caption top y={top:.0f} risks the top "
                                 "title/UI zone",
                         code="SPEC_CAPTION_POSITION", measured=top,
                         expected=f"80-{bottom_limit:.0f}px from top",
                         explanation="Declared caption position risks the "
                                     "top title/UI zone (spec fields only).",
                         remediation="Move captions down into the safe zone.")
            elif top > bottom_limit:
                rep.warn("spec", f"caption top y={top:.0f} risks the bottom "
                                 f"UI zone (keep above y={bottom_limit:.0f})",
                         code="SPEC_CAPTION_POSITION", measured=top,
                         expected=f"80-{bottom_limit:.0f}px from top",
                         explanation="Declared caption position risks the "
                                     "bottom caption/UI stack (spec fields "
                                     "only; burned-in pixels are not "
                                     "inspected).",
                         remediation="Move captions up above the bottom UI zone.")
            else:
                rep.ok("spec", f"caption top y={top:.0f} inside safe zone",
                       code="SPEC_CAPTION_POSITION", measured=top,
                       expected=f"80-{bottom_limit:.0f}px from top",
                       explanation="Declared caption position is inside the "
                                   "safe zone (spec fields only).")
        except (TypeError, ValueError):
            rep.error("spec", f"caption top is not a number: {top!r}",
                      code="SPEC_CAPTION_POSITION", measured=repr(top),
                      expected="number (px from top)",
                      explanation="Caption top position is not numeric.",
                      remediation="Set captions.top to a number of pixels.")
    if cap.get("safeZone") is False or cap.get("safe_zone") is False:
        rep.warn("spec", "captions.safeZone is false; text may sit under "
                         "platform UI (right rail / bottom caption stack)",
                 code="SPEC_CAPTION_SAFE_ZONE", measured=False,
                 expected="safeZone true",
                 explanation="The spec declares captions outside the safe zone.",
                 remediation="Enable the caption safe zone in the render.")
    right = _first(cap, "right", "rightEdge", "maxX")
    if right is not None and opts.width:
        try:
            if float(right) > opts.width * 0.83:
                rep.warn("spec", f"caption right edge x={float(right):.0f} "
                                 "risks the right action rail "
                                 f"(keep left of x={opts.width * 0.83:.0f})",
                         code="SPEC_CAPTION_POSITION", measured=float(right),
                         expected=f"<= {opts.width * 0.83:.0f}px",
                         explanation="Declared caption right edge risks the "
                                     "right action rail (spec fields only).",
                         remediation="Keep caption text left of the right rail.")
        except (TypeError, ValueError):
            rep.error("spec", f"caption right edge is not a number: {right!r}",
                      code="SPEC_CAPTION_POSITION", measured=repr(right),
                      expected="number (px)",
                      explanation="Caption right edge is not numeric.",
                      remediation="Set captions.rightEdge to a number of pixels.")

    # Callouts
    callouts = spec.get("callouts") or []
    if not isinstance(callouts, list):
        rep.error("spec", "callouts must be a list", code="SPEC_CALLOUTS",
                  measured=type(callouts).__name__, expected="list",
                  explanation="Callouts must be a list of objects.",
                  remediation="Make callouts a list; see the sample spec.")
        callouts = []
    for i, co in enumerate(callouts):
        if not isinstance(co, dict):
            rep.error("spec", f"callouts[{i}] must be an object",
                      code="SPEC_CALLOUTS", measured=type(co).__name__,
                      expected="object with label/start/end",
                      explanation="Each callout must be an object.",
                      remediation="Wrap the callout in an object.")
            continue
        label = str(co.get("label") or "")
        if len(label) > opts.callout_max_chars:
            rep.warn("spec", f"callouts[{i}] label {len(label)} chars "
                             f"(> {opts.callout_max_chars}); may clip or be "
                             "unreadable at phone size",
                     code="SPEC_CALLOUT_LABEL", measured=len(label),
                     expected=f"<= {opts.callout_max_chars} chars",
                     explanation="Callout label is longer than the "
                                 "configured readable length.",
                     remediation="Shorten the callout label.")
        start, end = co.get("start"), co.get("end")
        if start is not None and end is not None:
            try:
                if float(end) <= float(start):
                    rep.error("spec", f"callouts[{i}] end <= start",
                              code="SPEC_CALLOUT_TIMING",
                              measured={"start": start, "end": end},
                              expected="end > start",
                              explanation="Callout timing is empty or reversed.",
                              remediation="Set callout end after its start.")
            except (TypeError, ValueError):
                rep.error("spec", f"callouts[{i}] start/end not numeric",
                          code="SPEC_CALLOUT_TIMING",
                          measured={"start": start, "end": end},
                          expected="numeric seconds",
                          explanation="Callout timing is not numeric.",
                          remediation="Set callout start/end to seconds.")

    # Hashtags
    hashtags = spec.get("hashtags")
    if hashtags is not None:
        if not isinstance(hashtags, list):
            rep.error("spec", "hashtags must be a list", code="SPEC_HASHTAGS",
                      measured=type(hashtags).__name__, expected="list",
                      explanation="Hashtags must be a list of strings.",
                      remediation="Make hashtags a list like "
                                  '["#engineering", "#shorts"].')
        else:
            rep.info["hashtag_count"] = len(hashtags)
            if not (opts.hashtags_min <= len(hashtags) <= opts.hashtags_max):
                rep.warn("spec", f"{len(hashtags)} hashtags; target "
                                 f"{opts.hashtags_min}-{opts.hashtags_max}",
                         code="SPEC_HASHTAG_COUNT", measured=len(hashtags),
                         expected=f"{opts.hashtags_min}-{opts.hashtags_max}",
                         explanation="Hashtag count is outside the "
                                     "configured range.",
                         remediation="Adjust the hashtag list to the range.")
            bad = [h for h in hashtags
                   if not re.fullmatch(r"#[A-Za-z0-9_]+", str(h))]
            if bad:
                rep.error("spec", f"malformed hashtags (want #word, no "
                                  f"spaces/punctuation): {bad}",
                          code="SPEC_HASHTAG_FORMAT", measured=bad,
                          expected="#word with no spaces/punctuation",
                          explanation="Some hashtags are malformed.",
                          remediation="Rewrite each hashtag as #word.")
            lowered = [str(h).lower() for h in hashtags]
            if len(set(lowered)) != len(lowered):
                rep.warn("spec", "duplicate hashtags",
                         code="SPEC_HASHTAG_DUPLICATE", measured=hashtags,
                         expected="unique hashtags",
                         explanation="The hashtag list contains duplicates.",
                         remediation="Remove duplicate hashtags.")
            if not bad and opts.hashtags_min <= len(hashtags) <= opts.hashtags_max:
                rep.ok("spec", f"{len(hashtags)} hashtags, well-formed",
                       code="SPEC_HASHTAGS", measured=len(hashtags),
                       expected=f"{opts.hashtags_min}-{opts.hashtags_max} "
                                "well-formed hashtags",
                       explanation="Hashtags are well-formed and in range.")

    # SFX cues: density, timing, gain
    cues = _first(spec, "sfx", "sfxCues", "soundEffects") or []
    if not isinstance(cues, list):
        rep.error("spec", "sfx must be a list", code="SPEC_SFX",
                  measured=type(cues).__name__, expected="list",
                  explanation="SFX cues must be a list of objects.",
                  remediation="Make sfx a list; see the sample spec.")
        cues = []
    rep.info["sfx_cues"] = len(cues)
    for i, cue in enumerate(cues):
        if not isinstance(cue, dict):
            rep.error("spec", f"sfx[{i}] must be an object", code="SPEC_SFX",
                      measured=type(cue).__name__, expected="object",
                      explanation="Each SFX cue must be an object.",
                      remediation="Wrap the cue in an object.")
            continue
        if not (cue.get("sfx") or cue.get("name") or cue.get("file")):
            rep.error("spec", f"sfx[{i}] missing sfx/name/file",
                      code="SPEC_SFX_CUE", measured=sorted(cue.keys()),
                      expected="sfx, name, or file field",
                      explanation="An SFX cue does not name a sound.",
                      remediation="Add sfx/name/file to the cue.")
        t = _first(cue, "t", "time", "at", "start")
        if t is not None:
            try:
                t = float(t)
                if t < 0:
                    rep.error("spec", f"sfx[{i}] time {t} is negative",
                              code="SPEC_SFX_TIMING", measured=t,
                              expected=">= 0s",
                              explanation="SFX cue time is negative.",
                              remediation="Move the cue to a non-negative time.")
                elif dur and t > dur:
                    rep.warn("spec", f"sfx[{i}] at {t}s is past the "
                                     f"{dur}s target duration",
                             code="SPEC_SFX_TIMING", measured=t,
                             expected=f"<= {dur}s",
                             explanation="SFX cue is timed past the target "
                                         "duration.",
                             remediation="Move the cue inside the duration "
                                         "or drop it.")
            except (TypeError, ValueError):
                rep.error("spec", f"sfx[{i}] time is not a number: {t!r}",
                          code="SPEC_SFX_TIMING", measured=repr(t),
                          expected="numeric seconds",
                          explanation="SFX cue time is not numeric.",
                          remediation="Set the cue time to seconds.")
        gain = cue.get("gain")
        if gain is not None:
            try:
                if not (0 <= float(gain) <= 1):
                    rep.warn("spec", f"sfx[{i}] gain {gain} outside 0-1",
                             code="SPEC_SFX_GAIN", measured=gain,
                             expected="0-1",
                             explanation="SFX gain is outside the 0-1 range.",
                             remediation="Set gain between 0 and 1.")
            except (TypeError, ValueError):
                rep.error("spec", f"sfx[{i}] gain is not a number",
                          code="SPEC_SFX_GAIN", measured=repr(gain),
                          expected="number 0-1",
                          explanation="SFX gain is not numeric.",
                          remediation="Set gain to a number between 0 and 1.")
    if cues and dur:
        density = len(cues) / dur
        rep.info["sfx_per_second"] = round(density, 3)
        if density > opts.sfx_max_per_second:
            rep.warn("spec", f"SFX density {len(cues)} cues / {dur}s = "
                             f"{density:.2f}/s (> {opts.sfx_max_per_second}/s); "
                             "sparse key beats read better than constant foley",
                     code="SPEC_SFX_DENSITY", measured=round(density, 3),
                     expected=f"<= {opts.sfx_max_per_second}/s",
                     explanation="SFX cues are denser than the configured "
                                 "maximum.",
                     remediation="Cut cues to sparse key beats.")
        else:
            rep.ok("spec", f"SFX density {density:.2f}/s",
                   code="SPEC_SFX_DENSITY", measured=round(density, 3),
                   expected=f"<= {opts.sfx_max_per_second}/s",
                   explanation="SFX density is within the configured maximum.")


# --------------------------------------------------------------------------
# Caption file checks (SRT / VTT sidecar files only)
# --------------------------------------------------------------------------

_TIME_RE = re.compile(
    r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})\s*-->\s*"
    r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})")


def _to_seconds(h, m, s, ms):
    return (int(h or 0) * 3600 + int(m) * 60 + int(s)
            + int(ms.ljust(3, "0")) / 1000.0)


def parse_captions(text):
    """Parse SRT or WebVTT into [{start, end, text, lines}]."""
    cues = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip())
    for block in blocks:
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines or lines[0].startswith(("WEBVTT", "NOTE", "STYLE")):
            # A WEBVTT header may share its block with metadata only.
            if lines and lines[0].startswith("WEBVTT") and \
                    not any("-->" in ln for ln in lines):
                continue
            if lines and lines[0].startswith(("NOTE", "STYLE")):
                continue
        timing_idx = next((i for i, ln in enumerate(lines) if "-->" in ln),
                          None)
        if timing_idx is None:
            continue
        m = _TIME_RE.search(lines[timing_idx])
        if not m:
            cues.append({"start": None, "end": None, "text": "",
                         "lines": [], "raw": lines[timing_idx]})
            continue
        g = m.groups()
        body = lines[timing_idx + 1:]
        clean = [re.sub(r"<[^>]+>", "", ln).strip() for ln in body]
        cues.append({
            "start": _to_seconds(*g[0:4]),
            "end": _to_seconds(*g[4:8]),
            "text": " ".join(c for c in clean if c),
            "lines": [c for c in clean if c],
        })
    return cues


def check_captions(path, opts, rep, video_duration=None):
    """Check a sidecar .srt/.vtt file.

    When video_duration is known (passed in, or already measured into
    rep.info by check_video), cue timestamps outside the video duration
    are errors. Burned-in caption pixels are never inspected here.
    """
    resolve_opts(opts)
    if _profile_finding(opts, rep):
        return
    p = Path(path)
    if not p.is_file():
        rep.error("captions", f"caption file not found: {p}",
                  code="CAPTIONS_FILE_MISSING", measured=str(p),
                  expected="an existing .srt or .vtt file",
                  explanation="The caption file to check does not exist.",
                  remediation="Check the captions path.")
        return
    cues = parse_captions(p.read_text(encoding="utf-8", errors="replace"))
    rep.info["caption_cues"] = len(cues)
    if not cues:
        rep.error("captions", f"no cues parsed from {p.name} "
                              "(expected .srt or .vtt)",
                  code="CAPTIONS_NO_CUES", measured=0,
                  expected="at least one timed cue",
                  explanation="No SRT/VTT cues could be parsed from the file.",
                  remediation="Export captions as .srt or .vtt with "
                              "HH:MM:SS,mmm --> HH:MM:SS,mmm timing lines.")
        return
    if video_duration is None:
        video_duration = rep.info.get("video_duration") or rep.info.get("duration")
    tolerance = getattr(opts, "caption_duration_tolerance", 0.5)

    prev_end = None
    for i, cue in enumerate(cues, 1):
        if cue["start"] is None:
            rep.error("captions", f"cue {i}: unparseable timing line "
                                  f"{cue.get('raw')!r}",
                      code="CAPTIONS_TIMING_UNPARSEABLE",
                      measured=cue.get("raw"),
                      expected="HH:MM:SS,mmm --> HH:MM:SS,mmm",
                      explanation="A cue timing line could not be parsed.",
                      remediation="Fix the timing line format.")
            continue
        start, end, text = cue["start"], cue["end"], cue["text"]
        duration = end - start
        if video_duration is not None and (
                start > video_duration + tolerance
                or end > video_duration + tolerance):
            rep.error("captions",
                      f"cue {i} timestamps {start:.2f} --> {end:.2f}s are "
                      f"outside the video duration {video_duration:.2f}s",
                      code="CAPTIONS_OUTSIDE_VIDEO_DURATION",
                      measured={"start": round(start, 3),
                                "end": round(end, 3)},
                      expected=f"cue end <= {video_duration:.2f}s "
                               f"(+{tolerance}s tolerance)",
                      explanation="Caption cues run past the end of the "
                                  "video, so they can never be shown; the "
                                  "caption file and video probably come "
                                  "from different cuts.",
                      remediation="Re-export captions against this cut, or "
                                  "trim/retime the cues to the video "
                                  "duration. Correction mode does not "
                                  "invent or retime caption content.")
        if duration <= 0:
            rep.error("captions", f"cue {i}: end <= start "
                                  f"({start:.2f} --> {end:.2f})",
                      code="CAPTIONS_CUE_TIMING",
                      measured={"start": round(start, 3),
                                "end": round(end, 3)},
                      expected="end > start",
                      explanation="Cue timing is empty or reversed.",
                      remediation="Set the cue end after its start.")
            prev_end = end
            continue
        if not text:
            rep.error("captions", f"cue {i}: empty text",
                      code="CAPTIONS_CUE_EMPTY", measured=i,
                      expected="non-empty cue text",
                      explanation="A timed cue has no text.",
                      remediation="Add text or remove the empty cue.")
        if prev_end is not None:
            gap = start - prev_end
            if gap < 0:
                rep.error("captions", f"cue {i} overlaps previous cue by "
                                      f"{-gap:.2f}s",
                          code="CAPTIONS_CUE_OVERLAP",
                          measured=round(-gap, 3), expected="no overlap",
                          explanation="Cues overlap, so one replaces the "
                                      "other before it can be read.",
                          remediation="Retime the cues so each ends before "
                                      "the next starts.")
            elif gap < opts.caption_min_gap:
                rep.warn("captions", f"cue {i} gap {gap:.2f}s < "
                                     f"{opts.caption_min_gap}s minimum",
                         code="CAPTIONS_CUE_GAP", measured=round(gap, 3),
                         expected=f">= {opts.caption_min_gap}s",
                         explanation="The gap between cues is very small.",
                         remediation="Add a small gap between cues.")
        prev_end = end

        if duration < opts.caption_min_duration:
            rep.warn("captions", f"cue {i} duration {duration:.2f}s < "
                                 f"{opts.caption_min_duration}s minimum",
                     code="CAPTIONS_CUE_DURATION",
                     measured=round(duration, 3),
                     expected=f"{opts.caption_min_duration}-"
                              f"{opts.caption_max_duration}s",
                     explanation="Cue is shown too briefly to read.",
                     remediation="Extend the cue or merge it with a neighbor.")
        if duration > opts.caption_max_duration:
            rep.warn("captions", f"cue {i} duration {duration:.2f}s > "
                                 f"{opts.caption_max_duration}s; split it",
                     code="CAPTIONS_CUE_DURATION",
                     measured=round(duration, 3),
                     expected=f"{opts.caption_min_duration}-"
                              f"{opts.caption_max_duration}s",
                     explanation="Cue stays on screen longer than the "
                                 "configured maximum.",
                     remediation="Split the cue into shorter cues.")
        if len(text) > opts.caption_max_chars:
            rep.warn("captions", f"cue {i} is {len(text)} chars "
                                 f"(> {opts.caption_max_chars})",
                     code="CAPTIONS_CUE_LENGTH", measured=len(text),
                     expected=f"<= {opts.caption_max_chars} chars",
                     explanation="Cue text is longer than the configured "
                                 "maximum.",
                     remediation="Split or trim the cue text.")
        for line in cue["lines"]:
            if len(line) > opts.caption_max_line_chars:
                rep.warn("captions", f"cue {i} line is {len(line)} chars "
                                     f"(> {opts.caption_max_line_chars}); "
                                     "may overflow the frame width",
                         code="CAPTIONS_LINE_LENGTH", measured=len(line),
                         expected=f"<= {opts.caption_max_line_chars} chars",
                         explanation="A caption line is longer than the "
                                     "configured maximum for the frame width.",
                         remediation="Break the cue into shorter lines.")
        cps = len(text) / duration if duration else 0
        if cps > opts.caption_error_cps:
            rep.error("captions", f"cue {i} reading speed {cps:.0f} chars/s "
                                  f"(> {opts.caption_error_cps}); unreadable",
                      code="CAPTIONS_READING_SPEED", measured=round(cps, 1),
                      expected=f"<= {opts.caption_warn_cps} chars/s",
                      explanation="Reading speed is far above what viewers "
                                  "can read in the cue duration.",
                      remediation="Split the cue or trim words; never shrink "
                                  "the font below legibility.")
        elif cps > opts.caption_warn_cps:
            rep.warn("captions", f"cue {i} reading speed {cps:.0f} chars/s "
                                 f"(> {opts.caption_warn_cps})",
                     code="CAPTIONS_READING_SPEED", measured=round(cps, 1),
                     expected=f"<= {opts.caption_warn_cps} chars/s",
                     explanation="Reading speed is above the comfortable "
                                 "configured maximum.",
                     remediation="Split the cue or trim words.")

    if not [f for f in rep.findings
            if f.category == "captions" and f.level != "pass"]:
        rep.ok("captions", f"{len(cues)} cues: lengths, reading speed, "
                           "durations and gaps all within limits",
               code="CAPTIONS_OK", measured=len(cues),
               expected="all cue checks within configured limits",
               explanation="Sidecar caption cues pass the configured "
                           "limits. Burned-in caption pixels are not "
                           "inspected by this check.")


# --------------------------------------------------------------------------
# Correction mode (--fix): opt-in, dry-run first, never overwrites original
# --------------------------------------------------------------------------

# Finding codes correction mode can address, mapped to the operation name.
_FIXABLE_CODES = {
    "VIDEO_WIDTH": "resolution",
    "VIDEO_HEIGHT": "resolution",
    "VIDEO_ASPECT_RATIO": "resolution",
    "VIDEO_FPS": "fps",
    "VIDEO_VIDEO_CODEC": "video_codec",
    "VIDEO_AUDIO_CODEC": "audio_codec",
    "VIDEO_SAMPLE_RATE": "sample_rate",
    "VIDEO_LOUDNESS": "loudness",
    "VIDEO_TRUE_PEAK": "loudness",
}


def _even(value):
    value = int(value)
    return value if value % 2 == 0 else value - 1


def _same_path(a, b):
    """True if two paths name the same file, hard links included."""
    pa, pb = Path(a), Path(b)
    if pa.resolve() == pb.resolve():
        return True
    try:
        return pa.exists() and pb.exists() and os.path.samefile(pa, pb)
    except OSError:
        return False


def _fix_output_path(path, opts):
    p = Path(path)
    if getattr(opts, "fix_output", None):
        return Path(opts.fix_output)
    suffix = getattr(opts, "fix_suffix", "_fixed") or "_fixed"
    directory = Path(opts.fix_dir) if getattr(opts, "fix_dir", None) else p.parent
    return directory / f"{p.stem}{suffix}.mp4"


def plan_fix(path, opts, rep):
    """Propose correction operations for one file. Executes nothing.

    Returns a dict with proposed_ops, unfixable findings, the exact ffmpeg
    command that would run, and any refusal (same-as-input output, output
    already exists, unreadable input). Missing audio / silence / black
    frames / duration / caption / spec problems are listed as unfixable:
    correction never invents narration, captions, or other content.
    """
    resolve_opts(opts)
    p = Path(path)
    info = rep.info
    output = _fix_output_path(p, opts)
    plan = {
        "input": str(p),
        "output": str(output),
        "dry_run": True,
        "executed": False,
        "confirmation_required": True,
        "proposed_ops": [],
        "unfixable": [],
        "command": None,
        "refusal": None,
        "revalidation": None,
        "unresolved": [],
    }
    codes = {f.code for f in rep.findings if f.level != "pass"}
    blocking = codes & {"VIDEO_FILE_MISSING", "VIDEO_PROBE_FAILED",
                        "VIDEO_TOOL_MISSING", "VIDEO_STREAM_MISSING",
                        "PROFILE_INVALID"}
    suffix = getattr(opts, "fix_suffix", "_fixed") or ""
    if not getattr(opts, "fix_output", None) and (
            not suffix or "/" in suffix or "\\" in suffix):
        plan["refusal"] = (f"invalid --fix-suffix {suffix!r}: use a plain "
                           "suffix like _fixed with no path separators")
    elif _same_path(output, p):
        plan["refusal"] = ("refusing to overwrite the original file: "
                           f"--fix-output {output} is the input file")
    elif output.exists() and not getattr(opts, "overwrite_fixed", False):
        plan["refusal"] = (f"refusing to overwrite existing output {output}; "
                           "choose another --fix-output/--fix-suffix or pass "
                           "--overwrite-fixed (the original is never "
                           "overwritten either way)")

    has_audio = "audio_codec" in info and info.get("audio_codec") is not None
    target_w = _even(opts.width) if opts.width else None
    target_h = _even(opts.height) if opts.height else None
    need_resolution = bool(codes & {"VIDEO_WIDTH", "VIDEO_HEIGHT",
                                    "VIDEO_ASPECT_RATIO"}) and \
        bool(target_w and target_h)
    need_fps = "VIDEO_FPS" in codes and bool(opts.fps)
    need_vcodec = "VIDEO_VIDEO_CODEC" in codes
    need_acodec = "VIDEO_AUDIO_CODEC" in codes and has_audio
    need_sample_rate = "VIDEO_SAMPLE_RATE" in codes and has_audio
    need_loudness = bool(codes & {"VIDEO_LOUDNESS", "VIDEO_TRUE_PEAK"}) \
        and has_audio and "lufs_i" in info

    ops = []
    if need_resolution:
        ops.append({
            "op": "resolution",
            "description": f"scale preserving aspect and pad to "
                           f"{target_w}x{target_h}",
            "auto_fix_supported": True,
        })
    if need_fps:
        ops.append({
            "op": "fps",
            "description": f"normalize frame rate to {opts.fps:g} fps",
            "auto_fix_supported": True,
        })
    if need_vcodec:
        ops.append({
            "op": "video_codec",
            "description": f"convert video codec {info.get('video_codec')} "
                           "to h264 (libx264, yuv420p)",
            "auto_fix_supported": True,
        })
    if need_acodec:
        ops.append({
            "op": "audio_codec",
            "description": f"convert audio codec {info.get('audio_codec')} "
                           "to aac",
            "auto_fix_supported": True,
        })
    if need_sample_rate:
        ops.append({
            "op": "sample_rate",
            "description": f"convert sample rate {info.get('sample_rate')} Hz "
                           f"to {opts.sample_rate} Hz",
            "auto_fix_supported": True,
        })
    loudnorm_filter = None
    if need_loudness:
        measured = measure_loudness_full(p)
        if measured and measured.get("input_i", float("-inf")) != float("-inf"):
            gain = opts.lufs_target - measured["input_i"]
            linear = measured.get("input_tp", 0) + gain <= opts.true_peak_max
            loudnorm_filter = (
                f"loudnorm=I={opts.lufs_target}:TP={opts.true_peak_max}:LRA=7"
                f":measured_I={measured['input_i']}"
                f":measured_TP={measured['input_tp']}"
                f":measured_LRA={measured.get('input_lra', 0)}"
                f":measured_thresh={measured.get('input_thresh', -70)}"
                f":offset={measured.get('target_offset', 0)}"
                f":linear={'true' if linear else 'false'}")
            ops.append({
                "op": "loudness",
                "description": f"two-pass loudnorm to {opts.lufs_target} LUFS "
                               f"/ TP {opts.true_peak_max} dBTP using measured "
                               f"I={measured['input_i']} TP={measured['input_tp']}",
                "auto_fix_supported": True,
            })
        else:
            need_loudness = False
            plan["unfixable"].append({
                "code": "VIDEO_LOUDNESS_UNMEASURABLE",
                "message": "loudness could not be measured for two-pass "
                           "loudnorm (silent or unreadable audio)",
                "auto_fix_supported": False,
                "remediation": "Restore real audio in the edit; "
                               "normalization cannot create sound.",
            })
    plan["proposed_ops"] = ops

    targeted = {op["op"] for op in ops}
    for finding in rep.findings:
        if finding.level == "pass":
            continue
        if _FIXABLE_CODES.get(finding.code) in targeted:
            continue
        if finding.code == "VIDEO_LOUDNESS_UNMEASURABLE" and \
                any(u["code"] == finding.code for u in plan["unfixable"]):
            continue
        plan["unfixable"].append({
            "code": finding.code,
            "message": finding.message,
            "auto_fix_supported": False,
            "remediation": finding.remediation,
        })
    if blocking:
        plan["proposed_ops"] = []
        plan["command"] = None
        if not plan["refusal"]:
            plan["refusal"] = ("input is missing, unreadable, or has no video "
                               "stream; correction cannot invent content")
        return plan
    if not ops:
        return plan

    video_filters = []
    if need_resolution:
        video_filters.append(
            f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease")
        video_filters.append(
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2")
        video_filters.append("setsar=1")
    if need_fps:
        video_filters.append(f"fps={opts.fps:g}")
    reencode_video = bool(video_filters or need_vcodec)
    if reencode_video:
        video_filters.append("format=yuv420p")

    audio_filters = []
    if loudnorm_filter:
        audio_filters.append(loudnorm_filter)
        audio_filters.append(f"aresample={opts.sample_rate}")
    reencode_audio = bool(audio_filters or need_acodec or need_sample_rate)

    command = ["ffmpeg", "-hide_banner", "-loglevel", "error",
               "-y" if getattr(opts, "overwrite_fixed", False) else "-n",
               "-i", str(p), "-map", "0:v:0"]
    if has_audio:
        command += ["-map", "0:a:0"]
    if video_filters:
        command += ["-vf", ",".join(video_filters)]
    if reencode_video:
        command += ["-c:v", "libx264", "-preset",
                    getattr(opts, "fix_preset", "veryfast") or "veryfast",
                    "-crf", str(getattr(opts, "fix_crf", 18))]
    else:
        command += ["-c:v", "copy"]
    if has_audio:
        if audio_filters:
            command += ["-af", ",".join(audio_filters)]
        if reencode_audio:
            command += ["-c:a", "aac", "-b:a", "192k",
                        "-ar", str(opts.sample_rate)]
        else:
            command += ["-c:a", "copy"]
    command += ["-movflags", "+faststart", str(output)]
    plan["command"] = command
    return plan


def execute_fix(path, opts, rep, plan):
    """Run a planned correction, then revalidate the output automatically.

    Only called when the user passed --fix --yes. The original file is
    never overwritten (plan_fix refuses same-path output, and ffmpeg runs
    with -n unless --overwrite-fixed was given for a different output).
    """
    plan["dry_run"] = False
    plan["confirmation_required"] = False
    if plan["refusal"]:
        plan["unresolved"] = [{"code": "FIX_REFUSED",
                               "message": plan["refusal"]}]
        return plan
    if not plan["proposed_ops"] or not plan["command"]:
        plan["unresolved"] = [
            {"code": u["code"], "message": u["message"]}
            for u in plan["unfixable"]]
        return plan
    output = Path(plan["output"])
    output.parent.mkdir(parents=True, exist_ok=True)
    # Write to a temporary sibling first and publish with os.replace only
    # after ffmpeg succeeds and the result revalidates as a readable
    # file. A failed correction therefore never deletes or truncates a
    # prior output, even with --overwrite-fixed.
    fd, tmp_name = tempfile.mkstemp(prefix=output.stem + ".",
                                    suffix=".tmp.mp4",
                                    dir=str(output.parent))
    os.close(fd)
    tmp_output = Path(tmp_name)
    command = list(plan["command"])
    command[-1] = str(tmp_output)
    if "-n" in command:
        command[command.index("-n")] = "-y"
    try:
        result = subprocess.run(command, capture_output=True,
                                text=True, timeout=600)
    except subprocess.TimeoutExpired:
        tmp_output.unlink(missing_ok=True)
        plan["unresolved"] = [{"code": "FIX_EXECUTION_FAILED",
                               "message": "ffmpeg correction timed out "
                                          "after 600s"}]
        return plan
    if result.returncode or not tmp_output.is_file() \
            or tmp_output.stat().st_size == 0:
        # Remove only our temporary file; any prior output is untouched.
        tmp_output.unlink(missing_ok=True)
        detail = (result.stderr or "").strip()[-400:]
        plan["unresolved"] = [{
            "code": "FIX_EXECUTION_FAILED",
            "message": f"ffmpeg correction failed (exit "
                       f"{result.returncode}): {detail}",
        }]
        return plan
    plan["executed"] = True
    revalidation = Report()
    check_video(tmp_output, opts, revalidation)
    if getattr(opts, "spec", None):
        _check_spec_file(opts.spec, opts, revalidation)
    if getattr(opts, "captions", None):
        check_captions(opts.captions, opts, revalidation)
    plan["revalidation"] = revalidation.payload(strict=opts.strict)
    if revalidation.passed(strict=opts.strict):
        os.replace(tmp_output, output)
        plan["published"] = True
    else:
        # Revalidation failed: any prior output stays exactly as it
        # was. Keep the rejected correction under a separate name for
        # inspection instead of replacing the prior output with it.
        rejected = output.with_name(output.stem + ".rejected.mp4")
        counter = 1
        while rejected.exists():
            counter += 1
            rejected = output.with_name(
                f"{output.stem}.rejected{counter}.mp4")
        os.replace(tmp_output, rejected)
        plan["published"] = False
        plan["rejected_output"] = str(rejected)
    plan["unresolved"] = [
        {"code": f.code, "message": f.message}
        for f in revalidation.findings
        if f.level == "error" or (opts.strict and f.level == "warn")]
    plan["_revalidation_report"] = revalidation
    return plan


# --------------------------------------------------------------------------
# Compare mode: measurable deltas only, no perceptual claims
# --------------------------------------------------------------------------

def build_compare(base_path, base_rep, other_path, other_rep):
    def numeric(key):
        base = base_rep.info.get(key)
        other = other_rep.info.get(key)
        delta = None
        if isinstance(base, (int, float)) and isinstance(other, (int, float)):
            delta = round(other - base, 3)
        return {"base": base, "other": other, "delta": delta}

    def codec(key):
        base, other = base_rep.info.get(key), other_rep.info.get(key)
        return {"base": base, "other": other, "changed": base != other}

    def codes(rep):
        return sorted({f.code for f in rep.findings if f.level != "pass"})

    base_codes, other_codes = set(codes(base_rep)), set(codes(other_rep))
    return {
        "base": str(base_path),
        "other": str(other_path),
        "note": "Measurable deltas only (other minus base); no perceptual "
                "quality claim is made.",
        "deltas": {
            "width": numeric("width"),
            "height": numeric("height"),
            "duration": numeric("duration"),
            "fps": numeric("fps"),
            "lufs_i": numeric("lufs_i"),
            "true_peak_dbtp": numeric("true_peak_dbtp"),
            "sample_rate": numeric("sample_rate"),
            "aspect_ratio": numeric("aspect_ratio"),
            "video_codec": codec("video_codec"),
            "audio_codec": codec("audio_codec"),
        },
        "findings": {
            "base_errors": len(base_rep.errors),
            "other_errors": len(other_rep.errors),
            "delta_errors": len(other_rep.errors) - len(base_rep.errors),
            "base_warnings": len(base_rep.warnings),
            "other_warnings": len(other_rep.warnings),
            "delta_warnings": len(other_rep.warnings) - len(base_rep.warnings),
            "codes_only_in_base": sorted(base_codes - other_codes),
            "codes_only_in_other": sorted(other_codes - base_codes),
        },
    }


# --------------------------------------------------------------------------
# Batch inputs and markdown report
# --------------------------------------------------------------------------

_BATCH_EXTENSIONS = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}


def collect_videos(opts):
    """Positional files plus --batch-dir contents, deduplicated in order.

    Returns (paths, error_message_or_None).
    """
    paths = []
    seen = set()

    def add(candidate):
        key = str(Path(candidate).resolve()) \
            if Path(candidate).exists() else str(candidate)
        if key not in seen:
            seen.add(key)
            paths.append(str(candidate))

    for video in getattr(opts, "videos", None) or []:
        add(video)
    legacy = getattr(opts, "video", None)
    if legacy:
        for video in [legacy] if isinstance(legacy, str) else list(legacy):
            add(video)
    batch_dir = getattr(opts, "batch_dir", None)
    if batch_dir:
        directory = Path(batch_dir)
        if not directory.is_dir():
            return paths, f"batch directory not found: {directory}"
        found = [p for p in
                 (directory.rglob("*") if getattr(opts, "batch_recursive", False)
                  else directory.glob("*"))
                 if p.is_file() and p.suffix.lower() in _BATCH_EXTENSIONS]
        if not found:
            return paths, (f"no video files ({', '.join(sorted(_BATCH_EXTENSIONS))}) "
                           f"found in batch directory: {directory}")
        for candidate in sorted(found):
            add(candidate)
    return paths, None


def _md_escape(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_markdown(payload):
    lines = ["# Shorts QA report", ""]
    summary = payload.get("summary") or {}
    if summary:
        lines += [
            f"- Result: **{'PASS' if payload.get('ok') else 'FAIL'}**"
            + (" (strict: warnings fail)" if payload.get("strict") else ""),
            f"- Files: {summary.get('total', 0)} "
            f"({summary.get('passed', 0)} passed, "
            f"{summary.get('failed', 0)} failed)",
            f"- Errors: {summary.get('errors', 0)}; "
            f"warnings: {summary.get('warnings', 0)}",
            "",
        ]
    results = payload.get("results") or [payload]
    lines += ["| File | Result | Errors | Warnings |",
              "| --- | --- | --- | --- |"]
    for result in results:
        name = (result.get("info") or {}).get("file") or result.get("file") \
            or "(spec/captions only)"
        lines.append(
            f"| {_md_escape(name)} | "
            f"{'PASS' if result.get('ok') else 'FAIL'} | "
            f"{len(result.get('errors') or [])} | "
            f"{len(result.get('warnings') or [])} |")
    lines.append("")
    for result in results:
        name = (result.get("info") or {}).get("file") or result.get("file") \
            or "(spec/captions only)"
        lines += [f"## {_md_escape(name)}", ""]
        for finding in result.get("findings") or []:
            lines.append(
                f"- {finding['level'].upper()} [{finding['code']}] "
                f"{_md_escape(finding['message'])}")
            if finding["level"] != "pass":
                lines.append(f"  - Remediation: "
                             f"{_md_escape(finding['remediation'])}")
        fix = result.get("fix")
        if fix:
            lines += ["", "### Correction", "",
                      f"- Output: `{fix['output']}`",
                      f"- Executed: {fix['executed']}; "
                      f"dry run: {fix['dry_run']}"]
            for op in fix.get("proposed_ops") or []:
                lines.append(f"- Proposed op [{op['op']}]: {op['description']}")
            for item in fix.get("unresolved") or []:
                lines.append(f"- Unresolved [{item['code']}]: "
                             f"{_md_escape(item['message'])}")
        lines.append("")
    compare = payload.get("compare")
    if compare:
        lines += ["## Compare", "",
                  f"Base `{compare['base']}` vs other `{compare['other']}`. "
                  f"{compare['note']}", "",
                  "| Metric | Base | Other | Delta |",
                  "| --- | --- | --- | --- |"]
        for metric, values in compare["deltas"].items():
            delta = values.get("delta", values.get("changed"))
            lines.append(f"| {metric} | {values.get('base')} | "
                         f"{values.get('other')} | {delta} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def build_parser():
    ap = argparse.ArgumentParser(
        prog="shorts_qa.py",
        description="QA gate for publishable shorts: encoded video "
                    "(dimensions/aspect/fps/duration/codecs/loudness/true "
                    "peak/silence/black frames), spec JSON, and SRT/VTT "
                    "captions. Profiles are configurable targets, not "
                    "platform rules; explicit flags override profiles. "
                    "Exit 0 = pass, 1 = fail.")
    ap.add_argument("videos", nargs="*", metavar="video",
                    help="encoded video file(s) to check (multiple files "
                         "run in batch mode)")
    ap.add_argument("--spec", help="spec JSON to check (pre-render plan)")
    ap.add_argument("--captions", help="caption file (.srt or .vtt) to check")
    ap.add_argument("--json", action="store_true",
                    help="machine-readable JSON report instead of text")
    ap.add_argument("--strict", action="store_true",
                    help="treat warnings as failures")
    ap.add_argument("--profile", choices=sorted(PROFILES), default=None,
                    help="target profile: vertical 1080x1920 3-180s, "
                         "horizontal 1920x1080, square 1080x1080 "
                         "(configurable targets, not platform rules)")
    ap.add_argument("--profile-file",
                    help="user-defined profile JSON (width/height/fps/"
                         "min_duration/max_duration/aspect_ratio/"
                         "lufs_target/true_peak_max/sample_rate/"
                         "video_codecs/audio_codecs and more); explicit "
                         "flags override it")
    ap.add_argument("--batch-dir",
                    help="also check every video file in this directory "
                         "(.mp4/.mov/.webm/.mkv/.m4v)")
    ap.add_argument("--batch-recursive", action="store_true",
                    help="search --batch-dir recursively")
    ap.add_argument("--markdown-report",
                    help="also write a markdown report to this file "
                         "(refused if it is an input file or already "
                         "exists; see --overwrite-markdown-report)")
    ap.add_argument("--overwrite-markdown-report", action="store_true",
                    help="allow --markdown-report to overwrite an "
                         "existing file (never an input file)")
    ap.add_argument("--compare", metavar="OTHER",
                    help="report measurable deltas against OTHER video "
                         "(resolution/duration/fps/LUFS/peak/codecs/"
                         "findings); no perceptual quality claims")

    f = ap.add_argument_group(
        "correction mode (opt-in; never overwrites the original)")
    f.add_argument("--fix", action="store_true",
                   help="propose corrections for fixable failures "
                        "(resolution scale/pad, fps, h264/aac codec "
                        "conversion, two-pass loudnorm, sample rate). "
                        "Without --yes nothing is executed.")
    f.add_argument("--dry-run", action="store_true",
                   help="with --fix: show proposed operations and the exact "
                        "ffmpeg command, execute nothing")
    f.add_argument("--yes", action="store_true",
                   help="with --fix: actually execute the correction to a "
                        "new output file and revalidate it")
    f.add_argument("--fix-output",
                   help="corrected output path (single file only; refused "
                        "if it is the input file)")
    f.add_argument("--fix-suffix", default="_fixed",
                   help="suffix for corrected output name [_fixed]")
    f.add_argument("--fix-dir",
                   help="directory for corrected outputs (batch mode)")
    f.add_argument("--overwrite-fixed", action="store_true",
                   help="allow overwriting an existing corrected output "
                        "(never the original input)")
    f.add_argument("--fix-crf", type=int, default=18,
                   help="libx264 CRF when re-encoding video [18]")
    f.add_argument("--fix-preset", default="veryfast",
                   help="libx264 preset when re-encoding video [veryfast]")

    v = ap.add_argument_group(
        "video thresholds (explicit flags override profile values)")
    v.add_argument("--width", type=int, default=None,
                   help="expected width px (0 = any) [profile/default 1080]")
    v.add_argument("--height", type=int, default=None,
                   help="expected height px (0 = any) [profile/default 1920]")
    v.add_argument("--aspect-ratio", default=None,
                   help="expected aspect ratio like 9:16, 16:9, 1:1 "
                        "[derived from target dimensions/profile]")
    v.add_argument("--aspect-tolerance", type=float, default=None,
                   help="relative aspect-ratio tolerance [0.01]")
    v.add_argument("--fps", type=float, default=None,
                   help="expected fps (0 = any) [profile/default 30]")
    v.add_argument("--fps-tolerance", type=float, default=0.6)
    v.add_argument("--min-duration", type=float, default=None,
                   help="minimum duration seconds [profile/default 3]")
    v.add_argument("--max-duration", type=float, default=None,
                   help="maximum duration seconds [profile/default 180]")
    v.add_argument("--expected-duration", type=float, default=None,
                   help="exact expected duration seconds (optional)")
    v.add_argument("--duration-tolerance", type=float, default=1.0)
    v.add_argument("--av-tolerance", type=float, default=0.5,
                   help="max A/V duration mismatch seconds [0.5]")
    v.add_argument("--video-codecs", default=None,
                   help="comma-separated video codec allowlist, e.g. "
                        "h264,hevc (explicit allowlist fails; default "
                        "warns on unknown codecs)")
    v.add_argument("--audio-codecs", default=None,
                   help="comma-separated audio codec allowlist, e.g. "
                        "aac,mp3 (explicit allowlist fails; default "
                        "warns on unknown codecs)")
    v.add_argument("--sample-rate", type=int, default=None,
                   help="expected audio sample rate Hz (explicit value "
                        "fails on mismatch; default 48000 warns)")
    v.add_argument("--no-audio", dest="require_audio", action="store_false",
                   help="do not require an audio stream")
    v.add_argument("--skip-loudness", action="store_true",
                   help="skip the decoded loudness/true-peak measurement")
    v.add_argument("--lufs-target", type=float, default=None,
                   help="integrated loudness target LUFS [-14]")
    v.add_argument("--lufs-tolerance", type=float, default=None,
                   help="pass band around target [+/-1]")
    v.add_argument("--lufs-warn-tolerance", type=float, default=None,
                   help="warn band around target; beyond fails [+/-2]")
    v.add_argument("--true-peak-max", type=float, default=None,
                   help="warn above this true peak dBTP [-1]")
    v.add_argument("--true-peak-error", type=float, default=None,
                   help="fail above this true peak dBTP [-0.8]")
    v.add_argument("--silence-threshold-db", type=float, default=None,
                   help="silencedetect noise threshold dB [-50]")
    v.add_argument("--silence-min-duration", type=float, default=None,
                   help="minimum sustained-silence segment seconds [2]")
    v.add_argument("--skip-silence", action="store_true",
                   help="skip the sustained-silence check")
    v.add_argument("--black-min-duration", type=float, default=None,
                   help="minimum sustained black-frame segment seconds [2]")
    v.add_argument("--black-picture-threshold", type=float, default=None,
                   help="fraction of a frame that must be black to count "
                        "as a black frame [0.98]")
    v.add_argument("--black-pixel-threshold", type=float, default=None,
                   help="luma threshold for a black pixel [0.10]")
    v.add_argument("--skip-black", action="store_true",
                   help="skip the sustained black-frame check")

    s = ap.add_argument_group("spec thresholds")
    s.add_argument("--title-min-words", type=int, default=3)
    s.add_argument("--title-max-words", type=int, default=12)
    s.add_argument("--words-per-second", type=float, default=2.9,
                   help="narration pace for script/duration check [2.9]")
    s.add_argument("--script-warn-pct", type=float, default=20,
                   help="warn if implied duration is this %% off target [20]")
    s.add_argument("--script-error-pct", type=float, default=40,
                   help="fail if implied duration is this %% off target [40]")
    s.add_argument("--caption-font-min", type=float, default=48)
    s.add_argument("--caption-font-max", type=float, default=96)
    s.add_argument("--callout-max-chars", type=int, default=28)
    s.add_argument("--hashtags-min", type=int, default=1)
    s.add_argument("--hashtags-max", type=int, default=10)
    s.add_argument("--sfx-max-per-second", type=float, default=0.5)

    c = ap.add_argument_group("caption thresholds")
    c.add_argument("--caption-max-chars", type=int, default=84,
                   help="max characters per cue [84]")
    c.add_argument("--caption-max-line-chars", type=int, default=42,
                   help="max characters per line [42]")
    c.add_argument("--caption-warn-cps", type=float, default=20,
                   help="warn above this reading speed chars/s [20]")
    c.add_argument("--caption-error-cps", type=float, default=28,
                   help="fail above this reading speed chars/s [28]")
    c.add_argument("--caption-min-duration", type=float, default=0.8)
    c.add_argument("--caption-max-duration", type=float, default=7.0)
    c.add_argument("--caption-min-gap", type=float, default=0.08)
    c.add_argument("--caption-duration-tolerance", type=float, default=None,
                   help="seconds a cue may run past the video duration "
                        "before it fails [0.5]")
    return ap


def _check_spec_file(path, opts, rep):
    p = Path(path)
    if not p.is_file():
        rep.error("spec", f"spec file not found: {p}",
                  code="SPEC_FILE_MISSING", measured=str(p),
                  expected="an existing spec JSON file",
                  explanation="The spec file to check does not exist.",
                  remediation="Check the --spec path.")
        return
    try:
        check_spec(json.loads(p.read_text(encoding="utf-8")), opts, rep)
    except json.JSONDecodeError as exc:
        rep.error("spec", f"invalid JSON in {p}: {exc}",
                  code="SPEC_INVALID_JSON", measured=str(p),
                  expected="valid JSON object",
                  explanation="The spec file is not valid JSON.",
                  remediation="Fix the JSON syntax in the spec file.")


def run(opts):
    """Check the first input and return its Report (original API)."""
    resolve_opts(opts)
    videos, _ = collect_videos(opts)
    rep = Report()
    if videos:
        check_video(videos[0], opts, rep)
    if getattr(opts, "spec", None):
        _check_spec_file(opts.spec, opts, rep)
    if getattr(opts, "captions", None):
        check_captions(opts.captions, opts, rep)
    return rep


def _usage_error_payload(opts, code, message, remediation):
    rep = Report()
    rep.error("profile", message, code=code,
              explanation="The requested mode combination cannot run as "
                          "given, so the run fails instead of guessing.",
              measured=message, expected="a valid mode combination",
              remediation=remediation)
    payload = rep.payload(strict=getattr(opts, "strict", False))
    payload["profile"] = getattr(opts, "profile", None)
    payload["summary"] = {"total": 0, "passed": 0, "failed": 1,
                          "errors": 1, "warnings": 0}
    payload["results"] = [dict(payload)]
    return payload, False


def evaluate(opts):
    """Run the full gate. Returns (payload_dict, passed_bool)."""
    resolve_opts(opts)
    if getattr(opts, "dry_run", False):
        opts.fix = True
    videos, batch_error = collect_videos(opts)
    if batch_error:
        return _usage_error_payload(
            opts, "BATCH_INVALID", batch_error,
            "Point --batch-dir at a directory containing video files.")
    if getattr(opts, "yes", False) and not getattr(opts, "fix", False):
        return _usage_error_payload(
            opts, "FIX_INVALID_USAGE",
            "--yes requires --fix; nothing was executed",
            "Pass --fix --yes to execute corrections, or --fix --dry-run "
            "to only show proposed operations.")
    if getattr(opts, "compare", None):
        if len(videos) != 1 or getattr(opts, "batch_dir", None) \
                or getattr(opts, "fix", False):
            return _usage_error_payload(
                opts, "COMPARE_INVALID_USAGE",
                "--compare needs exactly one video file and cannot be "
                "combined with --batch-dir or --fix",
                "Run compare as: shorts_qa.py base.mp4 --compare other.mp4")
    if getattr(opts, "fix", False) and not videos:
        return _usage_error_payload(
            opts, "FIX_INVALID_USAGE",
            "--fix needs at least one video file",
            "Pass a video file with --fix.")
    if getattr(opts, "fix_output", None) and len(videos) != 1:
        return _usage_error_payload(
            opts, "FIX_INVALID_USAGE",
            "--fix-output is single-file only; use --fix-dir/--fix-suffix "
            "for batch correction",
            "Pass one video with --fix-output, or use --fix-dir for batch.")

    targets = videos if videos else [None]
    results = []
    compare_payload = None
    for target in targets:
        rep = Report()
        if target:
            check_video(target, opts, rep)
        if getattr(opts, "spec", None):
            _check_spec_file(opts.spec, opts, rep)
        if getattr(opts, "captions", None):
            check_captions(opts.captions, opts, rep)

        fix_payload = None
        final_ok = rep.passed(strict=opts.strict)
        if getattr(opts, "fix", False) and target:
            plan = plan_fix(target, opts, rep)
            if plan["refusal"]:
                rep.error("fix", plan["refusal"], code="FIX_REFUSED",
                          explanation="Correction was refused before any "
                                      "execution; the original file is "
                                      "untouched.",
                          measured=plan["output"],
                          expected="a new output path that is not the "
                                   "input and does not already exist",
                          remediation="Choose a different --fix-output/"
                                      "--fix-suffix, or pass "
                                      "--overwrite-fixed for an existing "
                                      "corrected output.")
                final_ok = False
            if getattr(opts, "yes", False):
                plan = execute_fix(target, opts, rep, plan)
                revalidation = plan.pop("_revalidation_report", None)
                if plan["executed"] and revalidation is not None:
                    final_ok = revalidation.passed(strict=opts.strict)
                elif plan["proposed_ops"] or plan["refusal"] \
                        or plan["unfixable"]:
                    # Nothing executed and problems remain (or execution
                    # failed): the verdict stays with the original, and a
                    # refusal/execution failure always fails.
                    final_ok = rep.passed(strict=opts.strict) \
                        and not plan["refusal"] \
                        and not any(u["code"] == "FIX_EXECUTION_FAILED"
                                    for u in plan["unresolved"])
            else:
                plan["dry_run"] = True
                plan["confirmation_required"] = \
                    not getattr(opts, "dry_run", False)
                if plan["confirmation_required"] and plan["proposed_ops"]:
                    rep.warn("fix",
                             "correction not executed: pass --fix --yes to "
                             f"write {plan['output']} (or --fix --dry-run "
                             "to only inspect the proposed operations)",
                             code="FIX_CONFIRMATION_REQUIRED",
                             explanation="--fix alone only proposes "
                                         "operations; execution requires "
                                         "explicit --yes and never "
                                         "overwrites the original.",
                             measured=plan["output"],
                             expected="--fix --yes to execute",
                             remediation="Re-run with --fix --yes if the "
                                         "proposed operations look right.")
                final_ok = rep.passed(strict=opts.strict) \
                    and not plan["refusal"]
            fix_payload = plan

        if getattr(opts, "compare", None) and target:
            other_rep = Report()
            check_video(opts.compare, opts, other_rep)
            blocking = [f for f in other_rep.findings
                        if f.code in ("VIDEO_FILE_MISSING",
                                      "VIDEO_PROBE_FAILED",
                                      "VIDEO_TOOL_MISSING",
                                      "VIDEO_STREAM_MISSING")]
            compare_payload = build_compare(target, rep, opts.compare,
                                            other_rep)
            if blocking:
                rep.error("compare",
                          f"compare target unreadable: {blocking[0].message}",
                          code="COMPARE_TARGET_UNREADABLE",
                          explanation="Measurable deltas cannot be reported "
                                      "against a file that cannot be probed.",
                          measured=str(opts.compare),
                          expected="a readable media file to compare against",
                          remediation="Check the --compare path/file.")
                final_ok = False

        result = rep.payload(strict=opts.strict)
        result["ok"] = final_ok
        result["file"] = target
        if fix_payload is not None:
            result["fix"] = fix_payload
        results.append(result)

    summary = {
        "total": len(results),
        "passed": sum(1 for r in results if r["ok"]),
        "failed": sum(1 for r in results if not r["ok"]),
        "errors": sum(len(r["errors"]) for r in results),
        "warnings": sum(len(r["warnings"]) for r in results),
    }
    passed = summary["failed"] == 0
    batch_mode = len(videos) > 1 or bool(getattr(opts, "batch_dir", None))
    if batch_mode:
        payload = {
            "ok": passed,
            "strict": opts.strict,
            "profile": getattr(opts, "profile", None),
            "info": dict(summary),
            "summary": summary,
            "results": results,
            "errors": [f"{r['file']}: {message}"
                       for r in results for message in r["errors"]],
            "warnings": [f"{r['file']}: {message}"
                         for r in results for message in r["warnings"]],
            "findings": [{**finding, "file": r["file"]}
                         for r in results for finding in r["findings"]],
        }
    else:
        payload = dict(results[0])
        payload["profile"] = getattr(opts, "profile", None)
        payload["summary"] = summary
        payload["results"] = results
    if compare_payload is not None:
        payload["compare"] = compare_payload
    if results and results[0].get("fix") is not None and not batch_mode:
        payload["fix"] = results[0]["fix"]
    return payload, passed


def _print_text(payload, opts):
    icons = {"pass": "PASS", "warn": "WARN", "error": "FAIL"}
    results = payload.get("results") or [payload]
    batch_mode = len(results) > 1 or bool(getattr(opts, "batch_dir", None))
    for result in results:
        if batch_mode:
            print(f"== {result.get('file')} ==")
        for category in ("video", "spec", "captions", "fix", "compare",
                         "profile"):
            rows = [f for f in result["findings"]
                    if f["category"] == category]
            if not rows:
                continue
            print(f"[{category}]")
            for finding in rows:
                print(f"  {icons[finding['level']]:4} "
                      f"[{finding['code']}] {finding['message']}")
                if finding["level"] != "pass":
                    print(f"       measured={finding['measured']} "
                          f"expected={finding['expected']}")
                    print(f"       fix: {finding['remediation']}")
        info = result.get("info") or {}
        if info:
            print("[info] " + "  ".join(f"{k}={v}" for k, v in info.items()))
        fix = result.get("fix")
        if fix:
            print("[fix]")
            if fix["proposed_ops"]:
                for op in fix["proposed_ops"]:
                    print(f"  proposed [{op['op']}] {op['description']}")
            else:
                print("  no fixable operations proposed")
            for item in fix["unfixable"]:
                print(f"  unfixable [{item['code']}] {item['message']}")
            if fix["command"]:
                print("  command: " + " ".join(fix["command"]))
            if fix["dry_run"]:
                print(f"  dry run: nothing executed; output would be "
                      f"{fix['output']}")
            elif fix["executed"]:
                print(f"  executed: wrote {fix['output']} and revalidated it")
                revalidation = fix.get("revalidation") or {}
                for finding in revalidation.get("findings", []):
                    if finding["level"] != "pass":
                        print(f"  revalidation {icons[finding['level']]:4} "
                              f"[{finding['code']}] {finding['message']}")
            for item in fix["unresolved"]:
                print(f"  unresolved [{item['code']}] {item['message']}")
        verdict = "PASS" if result["ok"] else "FAIL"
        print(f"{verdict} - {len(result['errors'])} error(s), "
              f"{len(result['warnings'])} warning(s)"
              + (" (strict: warnings fail)" if opts.strict else ""))
    compare = payload.get("compare")
    if compare:
        print("[compare] measurable deltas only (other minus base); "
              "no perceptual quality claim")
        for metric, values in compare["deltas"].items():
            if "delta" in values:
                print(f"  {metric}: base={values['base']} "
                      f"other={values['other']} delta={values['delta']}")
            else:
                print(f"  {metric}: base={values['base']} "
                      f"other={values['other']} changed={values['changed']}")
        findings = compare["findings"]
        print(f"  findings: errors base={findings['base_errors']} "
              f"other={findings['other_errors']} "
              f"delta={findings['delta_errors']}; warnings "
              f"base={findings['base_warnings']} "
              f"other={findings['other_warnings']} "
              f"delta={findings['delta_warnings']}")
        print(f"  codes only in base: {findings['codes_only_in_base']}")
        print(f"  codes only in other: {findings['codes_only_in_other']}")
    summary = payload.get("summary") or {}
    if batch_mode and summary:
        print(f"BATCH {'PASS' if payload['ok'] else 'FAIL'} - "
              f"{summary['passed']}/{summary['total']} file(s) passed, "
              f"{summary['failed']} failed, {summary['errors']} error(s), "
              f"{summary['warnings']} warning(s)")


def _json_safe(value):
    """Replace non-finite floats with None so --json is strict JSON.

    Silent or unmeasurable audio can yield -inf LUFS/peak values;
    json.dumps would emit bare Infinity, which strict parsers reject.
    """
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def main(argv=None):
    opts = build_parser().parse_args(argv)
    videos, _ = collect_videos(opts)
    if not (videos or opts.spec or opts.captions or opts.batch_dir):
        build_parser().print_usage(sys.stderr)
        print("error: give a video file, --batch-dir, --spec, and/or "
              "--captions", file=sys.stderr)
        return 1

    # Collision preflight: every planned output (correction outputs and
    # the markdown report) against every input path and every other
    # planned output, hard links included. Nothing runs if any collide.
    input_paths = [Path(v) for v in videos]
    for extra in (opts.spec, opts.captions, opts.compare,
                  getattr(opts, "profile_file", None)):
        if extra:
            input_paths.append(Path(extra))
    planned_outputs = []
    if getattr(opts, "fix", False):
        planned_outputs += [_fix_output_path(v, opts) for v in videos]
    if getattr(opts, "markdown_report", None):
        planned_outputs.append(Path(opts.markdown_report))
    collisions = []
    for out in planned_outputs:
        for inp in input_paths:
            if _same_path(out, inp):
                collisions.append(f"planned output {out} is input {inp}")
    for i, out in enumerate(planned_outputs):
        for other in planned_outputs[i + 1:]:
            if _same_path(out, other):
                collisions.append(
                    f"planned outputs collide: {out} and {other}")
    if collisions:
        for message in collisions:
            print(f"error: refusing: {message}", file=sys.stderr)
        if opts.json:
            print(json.dumps({
                "ok": False,
                "errors": collisions,
                "findings": [{"category": "fix", "level": "error",
                              "code": "FIX_REFUSED", "message": m}
                             for m in collisions],
                "fix": {"executed": False,
                        "refusal": "; ".join(collisions)},
            }, indent=2))
        return 1

    payload, passed = evaluate(opts)
    if getattr(opts, "markdown_report", None):
        report_path = Path(opts.markdown_report)
        refusal = None
        if any(_same_path(report_path, ip) for ip in input_paths):
            refusal = (f"refusing to write markdown report over input "
                       f"file {report_path}")
        elif report_path.exists() and not getattr(
                opts, "overwrite_markdown_report", False):
            refusal = (f"refusing to overwrite existing markdown "
                       f"report {report_path}; choose another path or "
                       f"pass --overwrite-markdown-report")
        if refusal:
            payload["markdown_report_error"] = refusal
            payload["ok"] = False
            passed = False
            print(f"error: {refusal}", file=sys.stderr)
        else:
            try:
                if report_path.parent != Path(""):
                    report_path.parent.mkdir(parents=True, exist_ok=True)
                # Exclusive create by default: never truncate a file
                # that appeared (or was hard-linked) after the checks.
                mode = "w" if getattr(
                    opts, "overwrite_markdown_report", False) else "x"
                with open(report_path, mode, encoding="utf-8") as fh:
                    fh.write(render_markdown(payload))
                payload["markdown_report"] = str(report_path)
            except OSError as exc:
                payload["markdown_report_error"] = str(exc)
                payload["ok"] = False
                passed = False
                print(f"error: could not write markdown report: {exc}",
                      file=sys.stderr)
    if opts.json:
        print(json.dumps(_json_safe(payload), indent=2, allow_nan=False))
    else:
        _print_text(payload, opts)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
