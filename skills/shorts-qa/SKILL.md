---
name: shorts-qa
description: QA gate for publishable vertical shorts (YouTube Shorts, TikTok, Reels) - checks encoded video dimensions/fps/duration/decoded loudness LUFS and true peak, a pre-render spec JSON (title, script length vs duration, caption safe zone, callouts, hashtags, SFX density), and SRT/VTT captions (reading speed, cue length, gaps, overlaps). Use before publishing or scheduling any short, after rendering, or when a video came out quiet, wrong-sized, or with unreadable captions.
---

# Shorts QA

One CLI with no pip dependencies ([tools/shorts_qa.py](tools/shorts_qa.py),
Python 3 stdlib only; ffmpeg/ffprobe required for the video checks, not
for spec/caption-only runs) that answers "is this vertical short safe to
publish?" with a human report or `--json` and exit code 0/1, so an agent or
a render pipeline can gate on it. It catches the failures viewers and
platforms punish silently: wrong dimensions, quiet or clipping audio
(measured on the *decoded* stream, not the project settings), A/V duration
drift, a script that cannot fit its slot, captions nobody can read in time,
and text parked under platform UI.

## Install / use in one command

With the Agent Skills CLI:

```bash
npx skills add s5xv6/agent-skills
```

Or clone and copy the folder into your agent's skills directory:

```bash
git clone https://github.com/s5xv6/agent-skills
cp -r agent-skills/skills/shorts-qa ~/.claude/skills/   # path varies by agent
```

No install is needed to run the checker itself - just Python 3 and ffmpeg:

```bash
python3 tools/shorts_qa.py final.mp4 --spec spec.json --captions final.srt
```

## Agent compatibility

This is a standard Agent Skills folder (`SKILL.md` + supporting files),
installable via `npx skills add` into agents that support the Agent Skills
standard (for example Claude Code, Codex, Cursor, Copilot, Gemini CLI,
OpenCode). Install discovery was verified through that standard route;
the workflow was not separately end-to-end tested inside each of those
agents. The checker itself is tested in CI on Ubuntu (Python 3.12 +
ffmpeg) and locally. The checker is a
plain CLI: an agent without skill support can still run
`python3 tools/shorts_qa.py --help` and gate on the exit code.

## When to use / when not to

- Use when: a short has just rendered and before it is published or
  scheduled; a spec/script exists and you want to catch length, caption,
  and metadata problems *before* spending render time; captions were
  generated and need a readability pass; a published video sounds quiet
  and you want the measured LUFS/true peak.
- Don't use when: you need creative judgment (hook quality, pacing, whether
  the joke lands) or visual review of framing/crop - this gate is
  deterministic measurement only and complements, never replaces, watching
  the video once. It also does not upload, schedule, or edit anything.

## Inputs

Any combination of the three; at least one is required:

1. **Encoded video** (positional): the actual exported file, e.g.
   `final.mp4`. Defaults expect 1080x1920, 30fps, 3-180s, audio present,
   -14 LUFS +/-1 (warn to +/-2), true peak warn above -1 dBTP / fail
   above -0.8.
2. **`--spec spec.json`**: the pre-render plan. Forgiving field names -
   `title`, `duration`/`targetDuration`, `lines`/`beats`/`script`,
   `captions: {fontSize, top, safeZone, rightEdge}`, `callouts: [{label,
   start, end}]`, `hashtags`, `sfx: [{sfx, t, gain}]`. See
   [examples/sample-spec.json](examples/sample-spec.json).
3. **`--captions file.srt|file.vtt`**: sidecar captions to check for cue
   length, reading speed (warn >20 chars/s, fail >28), minimum duration,
   gaps, and overlaps.

Every threshold is a flag (`--help` lists them with defaults): dimensions,
fps, duration range, LUFS target/bands, true-peak limits, title word range,
narration pace (`--words-per-second`, default 2.9), caption font range,
callout length, hashtag count, SFX density, caption CPS/length/gap limits.
`--strict` makes warnings fail; `--json` emits `{ok, info, errors,
warnings, findings}` for pipelines and agents.

## Workflow

1. **Pre-render:** run the spec check as soon as title/script/captions are
   drafted. A script whose implied duration (words / 2.9 per second) is
   >20% off target will not fit its slot - fix words, not playback speed.
2. **Post-render:** run the full gate on the exported file plus spec and
   captions: `python3 tools/shorts_qa.py final.mp4 --spec spec.json
   --captions final.srt --strict`. Gate publishing/scheduling on exit 0.
3. **Fix by measurement, not vibes:** loudness off target → re-normalize
   with ffmpeg `loudnorm=I=-14:TP=-1` (two-pass with measured values for
   accuracy) and re-check the decoded result; dimensions/fps off → fix the
   export preset, not the checker flags; caption CPS fails → split cues or
   trim words, never shrink the font below legibility.
4. **Re-run after every fix.** A revision never ships on the previous
   render's QA. Report the measured numbers (LUFS, true peak, dimensions,
   duration) with the delivery, not just "QA passed".

## QA gates

- [ ] Video: dimensions, fps, duration in range, audio present, A/V
      mismatch <=0.5s, frame count sane, loudness -14 +/-1 LUFS, true peak
      <=-1 dBTP (defaults; flags override per platform/format).
- [ ] Spec: title in word range, script fits target duration at ~2.9
      words/s, caption font/position inside the safe zone, callout labels
      short, hashtags well-formed, SFX sparse (default <=0.5 cues/s).
- [ ] Captions: no overlaps/empty cues, reading speed and cue/line lengths
      within limits, durations and gaps sane.
- [ ] Exit code checked (`--strict` for publish gates); warnings either
      fixed or explicitly accepted with a reason.
- [ ] A human/agent still watched the video once - this gate cannot see a
      bad crop, a typo burned into a frame, or a dead hook.

Never claim a gate passed that was not actually run; if ffmpeg is missing,
say the video checks could not run instead of implying they passed.

## Anti-patterns

- **Trusting project settings instead of the decoded file.** Encoders,
  resampling, and platform re-encode change loudness and peaks; measure
  the export.
- **Loosening flags to make a bad export pass.** Flags exist for genuinely
  different formats (e.g. `--width 720 --height 1280` for a 720p pipeline),
  not to bless a mistake.
- **Normalizing by peak/RMS and calling it LUFS.** Platforms normalize by
  integrated loudness; a peak-normalized quiet voice stays quiet.
- **Caption walls:** one cue with 100+ characters at 30 chars/s is
  technically "captioned" and practically unreadable.
- **Dense SFX/foley on every second.** Sparse key beats read as production
  value; constant noise reads as a mistake and fights the narration.
- **Text in the platform UI zones** (right action rail, bottom caption
  stack, top title area) - it will be covered on the viewer's phone even
  though it looked fine in the editor.

## Honest limits (what this gate does not prove)

- **Caption safe-zone is checked from spec fields** (declared font size /
  position in your spec JSON), not from burned-in pixels. There is no
  OCR or frame analysis; text rendered somewhere else than the spec says
  will not be caught.
- **Integrated loudness is a whole-file average.** A passing LUFS does
  not prove there is no brief silent or near-silent segment inside.
- **FPS is average container metadata** (`avg_frame_rate`), not a
  full-decode constant-frame-rate validation.
- **Defaults are workflow targets, not platform requirements.**
  1080x1920, 30fps, and -14 LUFS are sensible defaults for vertical
  shorts; platforms accept other values. Every threshold is a CLI flag -
  set them to your pipeline's actual spec.
- A PASS means "no measured defect", not "publishable" in the creative
  sense. Watch the video once yourself.

## Try it in under a minute

[examples/make_demo.sh](examples/make_demo.sh) synthesizes a passing short
and a deliberately broken one with ffmpeg lavfi (color + tone, loudness
measured and corrected to -14 LUFS) and runs the gate on both:

```bash
bash examples/make_demo.sh
```

Tests (synthetic clips; video tests skip without ffmpeg unless
`SHORTS_QA_REQUIRE_FFMPEG=1`, which CI sets so green means verified):
`python3 -m unittest discover -s tests -v`

## Example

See [examples/example.md](examples/example.md) for a full worked run: the
demo's real PASS and FAIL reports, a pre-render spec check, JSON output for
pipelines, and how to fix each failure class.
