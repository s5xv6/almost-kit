#!/usr/bin/env python3
"""Publishable-Short QA: encoded video + optional spec JSON + optional captions.

One CLI with no pip dependencies (Python 3 stdlib only; ffmpeg/ffprobe
required for the video checks, not for spec/caption-only runs). It answers "is this vertical short safe to publish?" with a human
report or --json, and exit code 0 (pass) / 1 (fail), so it drops straight
into a render pipeline, a pre-publish hook, or an agent's QA gate.

Usage:
    python3 shorts_qa.py final.mp4
    python3 shorts_qa.py final.mp4 --spec spec.json --captions final.srt
    python3 shorts_qa.py --spec spec.json          # pre-render check only
    python3 shorts_qa.py --captions final.vtt --strict --json

Checks
------
Video (ffprobe + ffmpeg loudnorm measurement of the *decoded* audio):
    dimensions (default 1080x1920), fps (default 30), duration range
    (default 3-180s), audio stream presence, A/V duration mismatch
    (default >0.5s fails), integrated loudness (default -14 LUFS: within
    +/-1 passes, within +/-2 warns, beyond fails), true peak (default
    warn above -1 dBTP, fail above -0.8), frame-count sanity
    (nb_frames vs duration*fps).

Spec JSON (the plan, before you spend render time):
    title word count, script word count vs target duration at ~2.9
    words/second, caption font size / top position / safe-zone fields,
    callout label length and timing, hashtag format, SFX cue density
    and timing. Field names are forgiving; see examples/sample-spec.json.

Captions (.srt or .vtt):
    cue character length, per-line length, reading speed (chars/sec),
    minimum/maximum cue duration, gaps and overlaps, empty cues.

Every threshold is a flag; run with --help for the full list and defaults.
Warnings do not fail the run unless --strict is given.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Finding:
    level: str  # "pass" | "warn" | "error"
    category: str  # "video" | "spec" | "captions"
    message: str

    def as_dict(self):
        return {"level": self.level, "category": self.category,
                "message": self.message}


@dataclass
class Report:
    findings: list = field(default_factory=list)
    info: dict = field(default_factory=dict)

    def add(self, level, category, message):
        self.findings.append(Finding(level, category, message))

    def ok(self, category, message):
        self.add("pass", category, message)

    def warn(self, category, message):
        self.add("warn", category, message)

    def error(self, category, message):
        self.add("error", category, message)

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


def measure_loudness(path):
    """Decoded integrated loudness + true peak via ffmpeg loudnorm.

    Returns (lufs_i, true_peak_dbtp) or None if unmeasurable (e.g. silence
    reports -inf)."""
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
    d = json.loads(m.group(0))
    try:
        return float(d["input_i"]), float(d["input_tp"])
    except (KeyError, TypeError, ValueError):
        return None


def _fps_of(stream):
    rate = stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "0/1"
    try:
        num, den = rate.split("/")
        return float(num) / float(den) if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        return 0.0


def check_video(path, opts, rep):
    p = Path(path)
    if not p.is_file() or p.stat().st_size == 0:
        rep.error("video", f"file missing or empty: {p}")
        return
    for tool in ("ffprobe", "ffmpeg"):
        if shutil.which(tool) is None:
            rep.error("video", f"{tool} not found on PATH; install ffmpeg "
                               "to run the video checks")
            return
    try:
        data = probe(p)
    except Exception as exc:  # ffprobe error / bad JSON
        rep.error("video", str(exc))
        return

    streams = data.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt_dur = float(data.get("format", {}).get("duration") or 0)
    rep.info["file"] = str(p)

    video_dur = None
    if video is None:
        rep.error("video", "no video stream")
    else:
        w, h = video.get("width"), video.get("height")
        rep.info.update(width=w, height=h,
                        video_codec=video.get("codec_name"))
        if opts.width and w != opts.width:
            rep.error("video", f"width {w} != expected {opts.width}")
        if opts.height and h != opts.height:
            rep.error("video", f"height {h} != expected {opts.height}")
        if (not opts.width or w == opts.width) and \
                (not opts.height or h == opts.height):
            rep.ok("video", f"dimensions {w}x{h}")
        if w and h and h <= w:
            rep.warn("video", f"dimensions {w}x{h} are not vertical (9:16)")

        fps = _fps_of(video)
        rep.info["fps"] = round(fps, 3)
        if opts.fps:
            if abs(fps - opts.fps) > opts.fps_tolerance:
                rep.error("video", f"fps {fps:.2f} != expected {opts.fps} "
                                   f"(tolerance {opts.fps_tolerance})")
            else:
                rep.ok("video", f"fps {fps:.2f}")

        video_dur = float(video.get("duration") or fmt_dur or 0)
        rep.info["video_duration"] = round(video_dur, 3)
        if video_dur < opts.min_duration or video_dur > opts.max_duration:
            rep.error("video", f"duration {video_dur:.2f}s outside "
                               f"{opts.min_duration}-{opts.max_duration}s range")
        else:
            rep.ok("video", f"duration {video_dur:.2f}s")
        if opts.expected_duration is not None and \
                abs(video_dur - opts.expected_duration) > opts.duration_tolerance:
            rep.error("video", f"duration {video_dur:.2f}s differs from expected "
                               f"{opts.expected_duration:.2f}s by more than "
                               f"{opts.duration_tolerance}s")

        nb = video.get("nb_frames")
        rep.info["nb_frames"] = nb
        if nb and fps and video_dur:
            expected = video_dur * fps
            drift = abs(int(nb) - expected)
            if drift > max(10, expected * 0.10):
                rep.error("video", f"frame count {nb} vs duration*fps "
                                   f"{expected:.0f} (drift {drift:.0f} frames)")
            elif drift > max(3, expected * 0.02):
                rep.warn("video", f"frame count {nb} vs duration*fps "
                                  f"{expected:.0f}")
            else:
                rep.ok("video", f"frame count {nb} matches duration*fps")

    if opts.require_audio and audio is None:
        rep.error("video", "no audio stream (use --no-audio if intentional)")
    elif audio is not None:
        rep.info["audio_codec"] = audio.get("codec_name")
        audio_dur = float(audio.get("duration") or 0)
        rep.info["audio_duration"] = round(audio_dur, 3)
        if video_dur and audio_dur:
            mismatch = abs(audio_dur - video_dur)
            rep.info["av_mismatch"] = round(mismatch, 3)
            if mismatch > opts.av_tolerance:
                rep.error("video", f"A/V duration mismatch: video "
                                   f"{video_dur:.2f}s vs audio {audio_dur:.2f}s "
                                   f"({mismatch:.2f}s > {opts.av_tolerance}s)")
            else:
                rep.ok("video", f"A/V durations agree within {mismatch:.2f}s")
        if not opts.skip_loudness:
            loud = measure_loudness(p)
            if loud is None or loud[0] == float("-inf"):
                rep.error("video", "could not measure decoded loudness "
                                   "(silent or unreadable audio?)")
            else:
                lufs, peak = loud
                rep.info["lufs_i"] = round(lufs, 2)
                rep.info["true_peak_dbtp"] = round(peak, 2)
                delta = abs(lufs - opts.lufs_target)
                if delta <= opts.lufs_tolerance:
                    rep.ok("video", f"loudness {lufs:.1f} LUFS "
                                    f"(target {opts.lufs_target} "
                                    f"+/-{opts.lufs_tolerance})")
                elif delta <= opts.lufs_warn_tolerance:
                    rep.warn("video", f"loudness {lufs:.1f} LUFS is "
                                      f"{delta:.1f} from target "
                                      f"{opts.lufs_target}")
                else:
                    rep.error("video", f"loudness {lufs:.1f} LUFS outside "
                                       f"{opts.lufs_target}"
                                       f"+/-{opts.lufs_warn_tolerance}")
                if peak > opts.true_peak_error:
                    rep.error("video", f"true peak {peak:.1f} dBTP above "
                                       f"{opts.true_peak_error} (clipping risk)")
                elif peak > opts.true_peak_max:
                    rep.warn("video", f"true peak {peak:.1f} dBTP slightly "
                                      f"above {opts.true_peak_max} target")
                else:
                    rep.ok("video", f"true peak {peak:.1f} dBTP")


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
    if not isinstance(spec, dict):
        rep.error("spec", "spec must be a JSON object")
        return

    # Title
    title = str(spec.get("title") or "").strip()
    if not title:
        rep.warn("spec", "no title in spec")
    else:
        words = len(title.split())
        rep.info["title_words"] = words
        if not (opts.title_min_words <= words <= opts.title_max_words):
            rep.warn("spec", f"title is {words} words; target "
                             f"{opts.title_min_words}-{opts.title_max_words}")
        else:
            rep.ok("spec", f"title {words} words")

    # Target duration
    dur = _first(spec, "duration", "targetDuration", "target_duration",
                 "durationSeconds")
    if dur is not None:
        try:
            dur = float(dur)
            rep.info["spec_duration"] = dur
            if dur < opts.min_duration or dur > opts.max_duration:
                rep.warn("spec", f"target duration {dur}s outside "
                                 f"{opts.min_duration}-{opts.max_duration}s range")
        except (TypeError, ValueError):
            rep.error("spec", f"duration is not a number: {dur!r}")
            dur = None

    # Script length vs duration (~2.9 words/sec of natural narration)
    texts = _script_texts(spec)
    total_words = sum(len(t.split()) for t in texts)
    rep.info["script_words"] = total_words
    if not texts:
        rep.warn("spec", "no lines/beats/script in spec; cannot check "
                         "script length against duration")
    elif dur:
        implied = total_words / opts.words_per_second
        rep.info["implied_duration"] = round(implied, 2)
        deviation = abs(implied - dur) / dur * 100
        msg = (f"script {total_words} words ~= {implied:.1f}s at "
               f"{opts.words_per_second} words/s vs target {dur}s "
               f"({deviation:.0f}% off)")
        if deviation > opts.script_error_pct:
            rep.error("spec", msg)
        elif deviation > opts.script_warn_pct:
            rep.warn("spec", msg)
        else:
            rep.ok("spec", msg)
    else:
        rep.warn("spec", f"script is {total_words} words but spec has no "
                         "target duration to check it against")

    # Canvas, if declared
    for key, expected in (("width", opts.width), ("height", opts.height)):
        if spec.get(key) is not None and expected and spec[key] != expected:
            rep.warn("spec", f"spec {key} {spec[key]} != expected {expected}")

    # Captions block: font size, position, safe zone
    captions = spec.get("captions")
    cap = captions if isinstance(captions, dict) else {}
    if captions is False or cap.get("enabled") is False:
        rep.warn("spec", "captions disabled; most short-form viewers watch muted")
    font = _first(cap, "fontSize", "font_size") or \
        _first(spec, "captionFontSize", "caption_font_size")
    if font is not None:
        try:
            font = float(font)
            if not (opts.caption_font_min <= font <= opts.caption_font_max):
                rep.warn("spec", f"caption font {font:.0f}px outside "
                                 f"{opts.caption_font_min}-"
                                 f"{opts.caption_font_max}px legibility range "
                                 f"for a {opts.width}px-wide canvas")
            else:
                rep.ok("spec", f"caption font {font:.0f}px")
        except (TypeError, ValueError):
            rep.error("spec", f"caption font size is not a number: {font!r}")
    top = _first(cap, "top", "y") or _first(spec, "captionTop", "caption_top")
    if top is not None and opts.height:
        try:
            top = float(top)
            # Keep clear of the top title area and the bottom caption/UI
            # stack (~22% of frame height on the major platforms).
            bottom_limit = opts.height * 0.78
            if top < 80:
                rep.warn("spec", f"caption top y={top:.0f} risks the top "
                                 "title/UI zone")
            elif top > bottom_limit:
                rep.warn("spec", f"caption top y={top:.0f} risks the bottom "
                                 f"UI zone (keep above y={bottom_limit:.0f})")
            else:
                rep.ok("spec", f"caption top y={top:.0f} inside safe zone")
        except (TypeError, ValueError):
            rep.error("spec", f"caption top is not a number: {top!r}")
    if cap.get("safeZone") is False or cap.get("safe_zone") is False:
        rep.warn("spec", "captions.safeZone is false; text may sit under "
                         "platform UI (right rail / bottom caption stack)")
    right = _first(cap, "right", "rightEdge", "maxX")
    if right is not None and opts.width:
        try:
            if float(right) > opts.width * 0.83:
                rep.warn("spec", f"caption right edge x={float(right):.0f} "
                                 "risks the right action rail "
                                 f"(keep left of x={opts.width * 0.83:.0f})")
        except (TypeError, ValueError):
            rep.error("spec", f"caption right edge is not a number: {right!r}")

    # Callouts
    callouts = spec.get("callouts") or []
    if not isinstance(callouts, list):
        rep.error("spec", "callouts must be a list")
        callouts = []
    for i, co in enumerate(callouts):
        if not isinstance(co, dict):
            rep.error("spec", f"callouts[{i}] must be an object")
            continue
        label = str(co.get("label") or "")
        if len(label) > opts.callout_max_chars:
            rep.warn("spec", f"callouts[{i}] label {len(label)} chars "
                             f"(> {opts.callout_max_chars}); may clip or be "
                             "unreadable at phone size")
        start, end = co.get("start"), co.get("end")
        if start is not None and end is not None:
            try:
                if float(end) <= float(start):
                    rep.error("spec", f"callouts[{i}] end <= start")
            except (TypeError, ValueError):
                rep.error("spec", f"callouts[{i}] start/end not numeric")

    # Hashtags
    hashtags = spec.get("hashtags")
    if hashtags is not None:
        if not isinstance(hashtags, list):
            rep.error("spec", "hashtags must be a list")
        else:
            rep.info["hashtag_count"] = len(hashtags)
            if not (opts.hashtags_min <= len(hashtags) <= opts.hashtags_max):
                rep.warn("spec", f"{len(hashtags)} hashtags; target "
                                 f"{opts.hashtags_min}-{opts.hashtags_max}")
            bad = [h for h in hashtags
                   if not re.fullmatch(r"#[A-Za-z0-9_]+", str(h))]
            if bad:
                rep.error("spec", f"malformed hashtags (want #word, no "
                                  f"spaces/punctuation): {bad}")
            lowered = [str(h).lower() for h in hashtags]
            if len(set(lowered)) != len(lowered):
                rep.warn("spec", "duplicate hashtags")
            if not bad and opts.hashtags_min <= len(hashtags) <= opts.hashtags_max:
                rep.ok("spec", f"{len(hashtags)} hashtags, well-formed")

    # SFX cues: density, timing, gain
    cues = _first(spec, "sfx", "sfxCues", "soundEffects") or []
    if not isinstance(cues, list):
        rep.error("spec", "sfx must be a list")
        cues = []
    rep.info["sfx_cues"] = len(cues)
    for i, cue in enumerate(cues):
        if not isinstance(cue, dict):
            rep.error("spec", f"sfx[{i}] must be an object")
            continue
        if not (cue.get("sfx") or cue.get("name") or cue.get("file")):
            rep.error("spec", f"sfx[{i}] missing sfx/name/file")
        t = _first(cue, "t", "time", "at", "start")
        if t is not None:
            try:
                t = float(t)
                if t < 0:
                    rep.error("spec", f"sfx[{i}] time {t} is negative")
                elif dur and t > dur:
                    rep.warn("spec", f"sfx[{i}] at {t}s is past the "
                                     f"{dur}s target duration")
            except (TypeError, ValueError):
                rep.error("spec", f"sfx[{i}] time is not a number: {t!r}")
        gain = cue.get("gain")
        if gain is not None:
            try:
                if not (0 <= float(gain) <= 1):
                    rep.warn("spec", f"sfx[{i}] gain {gain} outside 0-1")
            except (TypeError, ValueError):
                rep.error("spec", f"sfx[{i}] gain is not a number")
    if cues and dur:
        density = len(cues) / dur
        rep.info["sfx_per_second"] = round(density, 3)
        if density > opts.sfx_max_per_second:
            rep.warn("spec", f"SFX density {len(cues)} cues / {dur}s = "
                             f"{density:.2f}/s (> {opts.sfx_max_per_second}/s); "
                             "sparse key beats read better than constant foley")
        else:
            rep.ok("spec", f"SFX density {density:.2f}/s")


# --------------------------------------------------------------------------
# Caption file checks (SRT / VTT)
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


def check_captions(path, opts, rep):
    p = Path(path)
    if not p.is_file():
        rep.error("captions", f"caption file not found: {p}")
        return
    cues = parse_captions(p.read_text(encoding="utf-8", errors="replace"))
    rep.info["caption_cues"] = len(cues)
    if not cues:
        rep.error("captions", f"no cues parsed from {p.name} "
                              "(expected .srt or .vtt)")
        return

    prev_end = None
    for i, cue in enumerate(cues, 1):
        if cue["start"] is None:
            rep.error("captions", f"cue {i}: unparseable timing line "
                                  f"{cue.get('raw')!r}")
            continue
        start, end, text = cue["start"], cue["end"], cue["text"]
        duration = end - start
        if duration <= 0:
            rep.error("captions", f"cue {i}: end <= start "
                                  f"({start:.2f} --> {end:.2f})")
            prev_end = end
            continue
        if not text:
            rep.error("captions", f"cue {i}: empty text")
        if prev_end is not None:
            gap = start - prev_end
            if gap < 0:
                rep.error("captions", f"cue {i} overlaps previous cue by "
                                      f"{-gap:.2f}s")
            elif gap < opts.caption_min_gap:
                rep.warn("captions", f"cue {i} gap {gap:.2f}s < "
                                     f"{opts.caption_min_gap}s minimum")
        prev_end = end

        if duration < opts.caption_min_duration:
            rep.warn("captions", f"cue {i} duration {duration:.2f}s < "
                                 f"{opts.caption_min_duration}s minimum")
        if duration > opts.caption_max_duration:
            rep.warn("captions", f"cue {i} duration {duration:.2f}s > "
                                 f"{opts.caption_max_duration}s; split it")
        if len(text) > opts.caption_max_chars:
            rep.warn("captions", f"cue {i} is {len(text)} chars "
                                 f"(> {opts.caption_max_chars})")
        for line in cue["lines"]:
            if len(line) > opts.caption_max_line_chars:
                rep.warn("captions", f"cue {i} line is {len(line)} chars "
                                     f"(> {opts.caption_max_line_chars}); "
                                     "may overflow the frame width")
        cps = len(text) / duration if duration else 0
        if cps > opts.caption_error_cps:
            rep.error("captions", f"cue {i} reading speed {cps:.0f} chars/s "
                                  f"(> {opts.caption_error_cps}); unreadable")
        elif cps > opts.caption_warn_cps:
            rep.warn("captions", f"cue {i} reading speed {cps:.0f} chars/s "
                                 f"(> {opts.caption_warn_cps})")

    if not [f for f in rep.findings
            if f.category == "captions" and f.level != "pass"]:
        rep.ok("captions", f"{len(cues)} cues: lengths, reading speed, "
                           "durations and gaps all within limits")


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def build_parser():
    ap = argparse.ArgumentParser(
        prog="shorts_qa.py",
        description="QA gate for publishable vertical shorts: encoded video "
                    "(dimensions/fps/duration/loudness/true peak), spec JSON, "
                    "and SRT/VTT captions. Exit 0 = pass, 1 = fail.")
    ap.add_argument("video", nargs="?",
                    help="encoded video file (mp4/mov/webm) to check")
    ap.add_argument("--spec", help="spec JSON to check (pre-render plan)")
    ap.add_argument("--captions", help="caption file (.srt or .vtt) to check")
    ap.add_argument("--json", action="store_true",
                    help="machine-readable JSON report instead of text")
    ap.add_argument("--strict", action="store_true",
                    help="treat warnings as failures")

    v = ap.add_argument_group("video thresholds")
    v.add_argument("--width", type=int, default=1080,
                   help="expected width px (0 = any) [1080]")
    v.add_argument("--height", type=int, default=1920,
                   help="expected height px (0 = any) [1920]")
    v.add_argument("--fps", type=float, default=30,
                   help="expected fps (0 = any) [30]")
    v.add_argument("--fps-tolerance", type=float, default=0.6)
    v.add_argument("--min-duration", type=float, default=3,
                   help="minimum duration seconds [3]")
    v.add_argument("--max-duration", type=float, default=180,
                   help="maximum duration seconds [180]")
    v.add_argument("--expected-duration", type=float, default=None,
                   help="exact expected duration seconds (optional)")
    v.add_argument("--duration-tolerance", type=float, default=1.0)
    v.add_argument("--av-tolerance", type=float, default=0.5,
                   help="max A/V duration mismatch seconds [0.5]")
    v.add_argument("--no-audio", dest="require_audio", action="store_false",
                   help="do not require an audio stream")
    v.add_argument("--skip-loudness", action="store_true",
                   help="skip the decoded loudness/true-peak measurement")
    v.add_argument("--lufs-target", type=float, default=-14,
                   help="integrated loudness target LUFS [-14]")
    v.add_argument("--lufs-tolerance", type=float, default=1.0,
                   help="pass band around target [+/-1]")
    v.add_argument("--lufs-warn-tolerance", type=float, default=2.0,
                   help="warn band around target; beyond fails [+/-2]")
    v.add_argument("--true-peak-max", type=float, default=-1.0,
                   help="warn above this true peak dBTP [-1]")
    v.add_argument("--true-peak-error", type=float, default=-0.8,
                   help="fail above this true peak dBTP [-0.8]")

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
    return ap


def run(opts):
    rep = Report()
    if opts.video:
        check_video(opts.video, opts, rep)
    if opts.spec:
        p = Path(opts.spec)
        if not p.is_file():
            rep.error("spec", f"spec file not found: {p}")
        else:
            try:
                check_spec(json.loads(p.read_text(encoding="utf-8")), opts, rep)
            except json.JSONDecodeError as exc:
                rep.error("spec", f"invalid JSON in {p}: {exc}")
    if opts.captions:
        check_captions(opts.captions, opts, rep)
    return rep


def main(argv=None):
    opts = build_parser().parse_args(argv)
    if not (opts.video or opts.spec or opts.captions):
        build_parser().print_usage(sys.stderr)
        print("error: give a video file, --spec, and/or --captions",
              file=sys.stderr)
        return 1

    rep = run(opts)
    passed = rep.passed(strict=opts.strict)

    if opts.json:
        print(json.dumps({
            "ok": passed,
            "strict": opts.strict,
            "info": rep.info,
            "errors": [f.message for f in rep.errors],
            "warnings": [f.message for f in rep.warnings],
            "findings": [f.as_dict() for f in rep.findings],
        }, indent=2))
    else:
        icons = {"pass": "PASS", "warn": "WARN", "error": "FAIL"}
        for category in ("video", "spec", "captions"):
            rows = [f for f in rep.findings if f.category == category]
            if not rows:
                continue
            print(f"[{category}]")
            for f in rows:
                print(f"  {icons[f.level]:4} {f.message}")
        if rep.info:
            print("[info] " + "  ".join(f"{k}={v}"
                                         for k, v in rep.info.items()))
        verdict = "PASS" if passed else "FAIL"
        print(f"{verdict} - {len(rep.errors)} error(s), "
              f"{len(rep.warnings)} warning(s)"
              + (" (strict: warnings fail)" if opts.strict else ""))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
