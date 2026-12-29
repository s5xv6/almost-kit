#!/usr/bin/env python3
"""Validate an educational-explainer storyboard (JSON spec or Markdown table).

Checks:
  - beat count within [--min-beats, --max-beats]          (default 4..12)
  - total duration within [--min-duration, --max-duration] (default 15..90s),
    and within --tolerance of target_duration_s when the spec declares one
  - narration pace: overall and per-beat words/second within sane bounds
    (default overall 1.6..3.2 wps, per-beat 1.0..3.6 wps) — too fast is
    unintelligible, too slow usually means dead air or missing narration
  - the first beat is a hook (role "hook", a question, or an interrogative /
    curiosity opener) — the explanation must earn attention before teaching
  - every beat has positive duration, narration, and a visual description
  - declared start times (if present) match the cumulative durations

Input formats:
  JSON: {"title": ..., "target_duration_s": 45, "beats": [
           {"role": "hook", "start_s": 0, "duration_s": 4,
            "narration": "...", "visual": "...", "audio": "..."}, ...]}
  Markdown: a table with columns
           | Beat | Role | Start | Duration | Narration | Visual | Audio |
           (Role/Start/Audio columns optional; header names are matched
           case-insensitively, "words"/"script" also count as narration)

Usage:
  python3 storyboard_check.py storyboard.json
  python3 storyboard_check.py storyboard.md --max-duration 60
  python3 storyboard_check.py --self-test

Exit codes: 0 = pass, 1 = checks failed, 2 = could not read/parse input.
Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HOOK_OPENERS = {
    "why", "how", "what", "when", "where", "who", "which", "if", "imagine",
    "ever", "can", "could", "would", "is", "are", "do", "does", "did",
    "watch", "look", "this", "that", "nobody", "everyone", "most",
}
WORD_RE = re.compile(r"[A-Za-z0-9']+")


def word_count(text):
    return len(WORD_RE.findall(text or ""))


def is_hook(beat):
    """A first beat counts as a hook if it is labelled one, asks a question,
    or opens with an interrogative / curiosity word."""
    if str(beat.get("role", "")).strip().lower() == "hook":
        return True
    narration = (beat.get("narration") or "").strip()
    if "?" in narration:
        return True
    words = WORD_RE.findall(narration.lower())
    return bool(words) and words[0] in HOOK_OPENERS


def check(spec, opts):
    """Return (errors, warnings, stats) for a parsed storyboard spec."""
    errors, warnings = [], []
    beats = spec.get("beats") or []
    if not isinstance(beats, list) or not beats:
        return ["no beats found (expected a non-empty 'beats' list / table)"], [], {}

    if not opts.min_beats <= len(beats) <= opts.max_beats:
        errors.append(
            f"beat count {len(beats)} outside {opts.min_beats}..{opts.max_beats}")

    total_duration = 0.0
    total_words = 0
    cursor = 0.0
    for i, beat in enumerate(beats, start=1):
        label = f"beat {i}"
        try:
            duration = float(beat.get("duration_s"))
        except (TypeError, ValueError):
            errors.append(f"{label}: missing/invalid duration_s")
            continue
        if duration <= 0:
            errors.append(f"{label}: duration_s must be > 0 (got {duration})")
            continue
        narration = (beat.get("narration") or "").strip()
        visual = (beat.get("visual") or "").strip()
        if not narration:
            errors.append(f"{label}: narration is empty")
        if not visual:
            errors.append(f"{label}: visual description is empty")
        if not (beat.get("audio") or "").strip():
            warnings.append(f"{label}: no audio note (music/SFX/silence?)")
        start = beat.get("start_s")
        if start is not None:
            try:
                if abs(float(start) - cursor) > 0.51:
                    errors.append(
                        f"{label}: start_s {start} != cumulative {cursor:.1f}s "
                        "(gap or overlap with previous beat)")
            except (TypeError, ValueError):
                errors.append(f"{label}: invalid start_s {start!r}")
        words = word_count(narration)
        if words:
            wps = words / duration
            if not opts.min_beat_wps <= wps <= opts.max_beat_wps:
                errors.append(
                    f"{label}: narration pace {wps:.2f} words/s "
                    f"({words} words / {duration:.1f}s) outside "
                    f"{opts.min_beat_wps}..{opts.max_beat_wps}")
        total_duration += duration
        total_words += words
        cursor += duration

    if not opts.min_duration <= total_duration <= opts.max_duration:
        errors.append(
            f"total duration {total_duration:.1f}s outside "
            f"{opts.min_duration}..{opts.max_duration}s")
    target = spec.get("target_duration_s")
    if target is not None:
        try:
            if abs(total_duration - float(target)) > opts.tolerance:
                errors.append(
                    f"total duration {total_duration:.1f}s is more than "
                    f"{opts.tolerance}s from target {target}s")
        except (TypeError, ValueError):
            errors.append(f"invalid target_duration_s {target!r}")

    overall_wps = total_words / total_duration if total_duration else 0.0
    if total_words and not opts.min_wps <= overall_wps <= opts.max_wps:
        errors.append(
            f"overall narration pace {overall_wps:.2f} words/s "
            f"({total_words} words / {total_duration:.1f}s) outside "
            f"{opts.min_wps}..{opts.max_wps}")

    if beats and not is_hook(beats[0]):
        errors.append(
            "first beat is not a hook: give it role 'hook', make the "
            "narration a question, or open with why/how/what/imagine/...")

    last_role = str(beats[-1].get("role", "")).strip().lower()
    if last_role and last_role not in ("payoff", "loop", "payoff-loop", "close"):
        warnings.append(
            f"last beat role is {last_role!r}; a payoff/loop ending usually "
            "lands better than ending mid-mechanism")

    stats = {
        "beats": len(beats),
        "duration_s": round(total_duration, 2),
        "words": total_words,
        "words_per_sec": round(overall_wps, 2),
    }
    return errors, warnings, stats


# --------------------------------------------------------------------- input
def parse_markdown_table(text):
    """Extract beats from the first Markdown table that has narration +
    duration columns. Returns a spec dict or raises ValueError."""
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("|") and line.endswith("|"):
            rows.append([c.strip() for c in line.strip("|").split("|")])
    header_idx = None
    for i, row in enumerate(rows):
        lowered = [c.lower() for c in row]
        if any("duration" in c for c in lowered) and any(
                k in c for c in lowered for k in ("narration", "words", "script")):
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("no beat table found (need Duration + Narration columns)")
    header = [c.lower() for c in rows[header_idx]]

    def col(*names):
        for name in names:
            for j, h in enumerate(header):
                if name in h:
                    return j
        return None

    idx = {
        "role": col("role"),
        "start_s": col("start"),
        "duration_s": col("duration"),
        "narration": col("narration", "words", "script"),
        "visual": col("visual"),
        "audio": col("audio"),
    }
    beats = []
    for row in rows[header_idx + 1:]:
        if all(re.fullmatch(r":?-{2,}:?", c or "-") for c in row):
            continue  # separator row
        if len(row) < len(header):
            row = row + [""] * (len(header) - len(row))
        beat = {}
        for key, j in idx.items():
            if j is None:
                continue
            value = row[j].strip().strip("*_`")
            if key in ("start_s", "duration_s"):
                m = re.search(r"[\d.]+", value)
                beat[key] = float(m.group()) if m else value
            else:
                beat[key] = value
        beats.append(beat)
    if not beats:
        raise ValueError("beat table has a header but no beat rows")
    return {"beats": beats}


def load_spec(path):
    text = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix.lower() == ".json":
        spec = json.loads(text)
        if not isinstance(spec, dict):
            raise ValueError("JSON root must be an object with a 'beats' list")
        return spec
    return parse_markdown_table(text)


# ----------------------------------------------------------------- self-test
def self_test(opts):
    good = {
        "title": "self-test (valid)",
        "target_duration_s": 20,
        "beats": [
            {"role": "hook", "start_s": 0, "duration_s": 4,
             "narration": "Why does this simple lever lift a car?",
             "visual": "Lever under a car, wheel rising", "audio": "quiet room tone"},
            {"role": "misconception", "start_s": 4, "duration_s": 5,
             "narration": "Most people think the answer is brute strength alone.",
             "visual": "Person straining, car unmoved", "audio": "soft strain creak"},
            {"role": "mechanism", "start_s": 9, "duration_s": 6,
             "narration": "A long arm trades distance for force at the pivot point.",
             "visual": "Diagram: long arm, short arm, pivot highlighted",
             "audio": "single click on highlight"},
            {"role": "payoff-loop", "start_s": 15, "duration_s": 5,
             "narration": "Push far, lift heavy. That trade is the whole trick.",
             "visual": "Return to opening shot, wheel fully raised",
             "audio": "settle thunk, then silence"},
        ],
    }
    bad = {
        "title": "self-test (broken)",
        "beats": [
            {"role": "mechanism", "start_s": 0, "duration_s": 2,
             "narration": "Torque is the product of force and perpendicular distance from the axis of rotation in any rigid body system.",
             "visual": "", "audio": ""},
            {"role": "mechanism", "start_s": 9, "duration_s": 2,
             "narration": "More dense text crammed into far too little time here now.",
             "visual": "Text wall", "audio": ""},
        ],
    }
    good_errors, _, good_stats = check(good, opts)
    bad_errors, _, _ = check(bad, opts)
    ok = not good_errors and len(bad_errors) >= 3
    print(f"self-test valid spec:   {'PASS' if not good_errors else 'FAIL ' + str(good_errors)} {good_stats}")
    print(f"self-test broken spec:  {'correctly rejected' if bad_errors else 'NOT rejected (bug)'} "
          f"({len(bad_errors)} errors)")
    for e in bad_errors:
        print(f"  - {e}")
    print("SELF-TEST", "OK" if ok else "FAILED")
    return 0 if ok else 1


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("path", nargs="?", help="storyboard .json or .md file")
    p.add_argument("--self-test", action="store_true",
                   help="run built-in valid/broken specs and exit")
    p.add_argument("--min-beats", type=int, default=4)
    p.add_argument("--max-beats", type=int, default=12)
    p.add_argument("--min-duration", type=float, default=15.0)
    p.add_argument("--max-duration", type=float, default=90.0)
    p.add_argument("--tolerance", type=float, default=5.0,
                   help="allowed seconds from target_duration_s")
    p.add_argument("--min-wps", type=float, default=1.6, help="min overall words/sec")
    p.add_argument("--max-wps", type=float, default=3.2, help="max overall words/sec")
    p.add_argument("--min-beat-wps", type=float, default=1.0)
    p.add_argument("--max-beat-wps", type=float, default=3.6)
    opts = p.parse_args(argv)

    if opts.self_test:
        return self_test(opts)
    if not opts.path:
        p.error("give a storyboard file or --self-test")
    try:
        spec = load_spec(opts.path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot parse {opts.path}: {exc}")
        return 2

    errors, warnings, stats = check(spec, opts)
    title = spec.get("title") or opts.path
    print(f"{title}: {stats.get('beats', 0)} beats, "
          f"{stats.get('duration_s', 0)}s, {stats.get('words', 0)} words, "
          f"{stats.get('words_per_sec', 0)} words/s")
    for w in warnings:
        print(f"  warning: {w}")
    if errors:
        print(f"FAIL — {len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
