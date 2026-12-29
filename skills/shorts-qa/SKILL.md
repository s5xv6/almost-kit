---
name: shorts-qa
description: QA gate for publishable short-form video (YouTube Shorts, TikTok, Reels, plus horizontal/square profiles) - checks encoded video dimensions/aspect ratio/fps/duration/codecs/sample rate/decoded loudness LUFS and true peak/sustained silence/sustained black frames/corrupted media, a pre-render spec JSON (title, script length vs duration, caption safe zone, callouts, hashtags, SFX density), and SRT/VTT captions (reading speed, cue length, gaps, overlaps, timestamps outside the video). Structured diagnostics with stable codes, batch mode, measurable compare deltas, and an opt-in correction mode that never overwrites the original. Use before publishing or scheduling any short, after rendering, or when a video came out quiet, wrong-sized, silent, black, or with unreadable captions.
---

# Shorts QA

One CLI with no pip dependencies ([tools/shorts_qa.py](tools/shorts_qa.py),
Python 3 stdlib only; ffmpeg/ffprobe required for the video checks, not
for spec/caption-only runs) that answers "is this encoded video safe to
publish against my targets?" with a human report or `--json` and exit
code 0/1, so an agent or a render pipeline can gate on it. It catches the
failures viewers and platforms punish silently: wrong dimensions or
aspect ratio, quiet or clipping audio (measured on the *decoded* stream,
not the project settings), sustained silence, sustained black frames,
A/V duration drift, corrupted/unreadable media, a script that cannot fit
its slot, captions nobody can read in time, caption timestamps that run
past the end of the video, and text parked under platform UI.

Every finding carries structured diagnostics: a stable `code`,
`severity`, `explanation`, `measured` value, `expected` value/range,
`remediation`, and an `auto_fix_supported` flag. The JSON report keeps
the original keys (`ok`/`strict`/`info`/`errors`/`warnings`/`findings`,
with `level`/`category`/`message` on each finding) and adds the
structured fields, so existing consumers keep working.

## Install / use in one command

With the Agent Skills CLI:

```bash
npx skills add s5xv6/almost-kit
```

Or clone and copy the folder into your agent's skills directory:

```bash
git clone https://github.com/s5xv6/almost-kit
cp -r almost-kit/skills/shorts-qa ~/.claude/skills/   # path varies by agent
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
ffmpeg) and locally. The checker is a plain CLI: an agent without skill
support can still run `python3 tools/shorts_qa.py --help` and gate on
the exit code.

## When to use / when not to

- Use when: a short has just rendered and before it is published or
  scheduled; a spec/script exists and you want to catch length, caption,
  and metadata problems *before* spending render time; captions were
  generated and need a readability pass; a published video sounds quiet
  and you want the measured LUFS/true peak; a batch of renders needs one
  aggregate pass/fail report; a revision needs measurable deltas against
  the previous export; a fixable export defect (size, fps, codec,
  loudness, sample rate) should be corrected to a new file and
  revalidated.
- Don't use when: you need creative judgment (hook quality, pacing,
  whether the joke lands) or visual review of framing/crop - this gate
  is deterministic measurement only and complements, never replaces,
  watching the video once. It does not upload or schedule anything, and
  correction mode only runs when explicitly asked with `--fix --yes`.

## Profiles: configurable targets, not platform rules

Profiles set workflow targets. They are not platform requirements -
platforms accept other values, and every value can be overridden.
Precedence: explicit flags > `--profile-file` > `--profile` > built-in
defaults.

| Profile | Dimensions | Aspect | FPS | Duration |
| --- | --- | --- | --- | --- |
| `vertical` (default targets) | 1080x1920 | 9:16 | 30 | 3-180s |
| `horizontal` | 1920x1080 | 16:9 | 30 | 3-180s |
| `square` | 1080x1080 | 1:1 | 30 | 3-180s |

```bash
python3 tools/shorts_qa.py wide.mp4 --profile horizontal
python3 tools/shorts_qa.py wide.mp4 --profile horizontal --width 1280 --height 720
python3 tools/shorts_qa.py final.mp4 --profile-file my-targets.json
```

A profile file is a JSON object; unknown keys fail closed with
`PROFILE_INVALID` so a typo cannot silently turn a target off:

```json
{
  "width": 720, "height": 1280, "fps": 24,
  "min_duration": 5, "max_duration": 60,
  "aspect_ratio": "9:16",
  "lufs_target": -14, "true_peak_max": -1,
  "sample_rate": 48000,
  "video_codecs": ["h264"], "audio_codecs": ["aac"],
  "silence_threshold_db": -50, "silence_min_duration": 2,
  "black_min_duration": 2
}
```

CamelCase aliases (`minDuration`, `aspectRatio`, `videoCodecs`, ...) are
accepted too.

## Inputs

Any combination; at least one is required:

1. **Encoded video(s)** (positional): the actual exported file(s), e.g.
   `final.mp4`. Multiple files run in batch mode. Defaults expect the
   vertical targets above, audio present, -14 LUFS +/-1 (warn to +/-2),
   true peak warn above -1 dBTP / fail above -0.8.
2. **`--spec spec.json`**: the pre-render plan. Forgiving field names -
   `title`, `duration`/`targetDuration`, `lines`/`beats`/`script`,
   `captions: {fontSize, top, safeZone, rightEdge}`, `callouts: [{label,
   start, end}]`, `hashtags`, `sfx: [{sfx, t, gain}]`. See
   [examples/sample-spec.json](examples/sample-spec.json).
3. **`--captions file.srt|file.vtt`**: sidecar captions to check for cue
   length, reading speed (warn >20 chars/s, fail >28), minimum duration,
   gaps, overlaps, and - when a video is given too - cue timestamps
   outside the video duration.

## Video checks and thresholds

Every threshold is a flag (`--help` lists them with defaults):

- Dimensions (`--width`/`--height`, 0 = any) and aspect ratio
  (`--aspect-ratio 9:16`, `--aspect-tolerance 0.01` relative).
- FPS (`--fps`, `--fps-tolerance 0.6`), duration range
  (`--min-duration`/`--max-duration`), optional exact
  `--expected-duration`, A/V duration mismatch (`--av-tolerance 0.5`),
  frame-count sanity (nb_frames vs duration*fps).
- Codecs: `--video-codecs h264,hevc` / `--audio-codecs aac,mp3`
  allowlists. With no explicit allowlist, an unknown/unusual codec
  warns (defaults: video h264/hevc/vp9/av1/mpeg4, audio
  aac/mp3/opus/vorbis/flac/pcm/alac); an explicit allowlist fails.
- Audio presence (`--no-audio` if intentional) and sample rate
  (`--sample-rate`; default target 48000 Hz warns on mismatch, an
  explicit value fails).
- Decoded integrated loudness (`--lufs-target -14`,
  `--lufs-tolerance 1`, `--lufs-warn-tolerance 2`) and true peak
  (`--true-peak-max -1`, `--true-peak-error -0.8`); `--skip-loudness`
  skips the measurement.
- Sustained silence via ffmpeg `silencedetect`
  (`--silence-threshold-db -50`, `--silence-min-duration 2`,
  `--skip-silence`): a segment at or below the threshold for at least
  the minimum duration fails with its timestamps. Intentional pauses:
  raise the minimum, lower the threshold, or skip the check explicitly.
- Sustained black frames via ffmpeg `blackdetect`
  (`--black-min-duration 2`, `--black-picture-threshold 0.98` of the
  frame, `--black-pixel-threshold 0.10` luma, `--skip-black`).
- Corrupted/unreadable media: a probe failure, a missing/empty file, or
  a container with no streams is always a FAIL
  (`VIDEO_PROBE_FAILED` / `VIDEO_FILE_MISSING`), never a PASS. Missing
  ffmpeg also fails closed (`VIDEO_TOOL_MISSING`) instead of passing
  silently.

Spec thresholds: title word range, narration pace
(`--words-per-second`, default 2.9), caption font range, callout length,
hashtag count, SFX density. Caption thresholds: CPS/length/gap/duration
limits plus `--caption-duration-tolerance 0.5` (seconds a cue may run
past the video end before `CAPTIONS_OUTSIDE_VIDEO_DURATION` fails).
`--strict` makes warnings fail.

## Diagnostic codes

Codes are stable strings for pipelines and agents to match on. The main
video codes:

| Code | Meaning | Auto-fix |
| --- | --- | --- |
| `VIDEO_FILE_MISSING` | missing or empty file | no |
| `VIDEO_PROBE_FAILED` | corrupted/unreadable media, no streams | no |
| `VIDEO_TOOL_MISSING` | ffmpeg/ffprobe not on PATH | no |
| `VIDEO_STREAM_MISSING` | no video stream | no |
| `VIDEO_WIDTH` / `VIDEO_HEIGHT` / `VIDEO_DIMENSIONS` | size vs target | yes (scale/pad) |
| `VIDEO_ASPECT_RATIO` | frame shape vs target aspect | yes (scale/pad) |
| `VIDEO_FPS` | average fps vs target | yes |
| `VIDEO_DURATION` / `VIDEO_DURATION_EXPECTED` | duration range/exact | no |
| `VIDEO_VIDEO_CODEC` / `VIDEO_AUDIO_CODEC` | codec allowlist | yes (h264/aac) |
| `VIDEO_AUDIO_MISSING` | no audio stream | no, never invented |
| `VIDEO_SAMPLE_RATE` | sample rate vs target | yes |
| `VIDEO_AV_MISMATCH` | audio/video length disagreement | no |
| `VIDEO_FRAME_COUNT` | nb_frames vs duration*fps drift | no |
| `VIDEO_SILENCE` | sustained silent segment(s) | no, never invented |
| `VIDEO_BLACK_FRAMES` | sustained black segment(s) | no, never invented |
| `VIDEO_LOUDNESS` / `VIDEO_TRUE_PEAK` | LUFS / dBTP vs target | yes (loudnorm) |
| `VIDEO_LOUDNESS_UNMEASURABLE` | silent/unreadable audio | no |

Caption codes include `CAPTIONS_CUE_OVERLAP`,
`CAPTIONS_READING_SPEED`, `CAPTIONS_CUE_LENGTH`,
`CAPTIONS_LINE_LENGTH`, `CAPTIONS_CUE_DURATION`, `CAPTIONS_CUE_GAP`,
`CAPTIONS_CUE_EMPTY`, `CAPTIONS_TIMING_UNPARSEABLE`,
`CAPTIONS_NO_CUES`, and `CAPTIONS_OUTSIDE_VIDEO_DURATION`. Spec codes
include `SPEC_TITLE_LENGTH`, `SPEC_SCRIPT_LENGTH`, `SPEC_CAPTION_FONT`,
`SPEC_CAPTION_POSITION`, `SPEC_CAPTION_SAFE_ZONE`,
`SPEC_CALLOUT_LABEL`, `SPEC_HASHTAG_FORMAT`, `SPEC_SFX_DENSITY`, and
friends. Mode codes: `PROFILE_INVALID`, `BATCH_INVALID`,
`FIX_CONFIRMATION_REQUIRED`, `FIX_REFUSED`, `FIX_EXECUTION_FAILED`,
`COMPARE_TARGET_UNREADABLE`.

## Correction mode (--fix): safety contract

Correction is opt-in and conservative:

```bash
python3 tools/shorts_qa.py final.mp4 --fix --dry-run   # proposed ops + exact ffmpeg command, nothing executed
python3 tools/shorts_qa.py final.mp4 --fix             # same, plus a confirmation-required warning
python3 tools/shorts_qa.py final.mp4 --fix --yes       # execute to final_fixed.mp4, then revalidate
python3 tools/shorts_qa.py final.mp4 --fix --yes --fix-output final_v2.mp4
```

- Execution requires explicit `--fix --yes`. `--fix` alone and
  `--fix --dry-run` only show the proposed operations.
- The original is never overwritten: an output path equal to the input
  is refused (`FIX_REFUSED`), an existing output is refused unless
  `--overwrite-fixed` is given (which still never touches the input),
  and ffmpeg itself runs with `-n` by default. Default output is
  `<name>_fixed.mp4` (`--fix-suffix`, `--fix-dir` for batch).
- Fixable operations only: resolution normalize preserving aspect with
  padding, fps normalize, codec conversion to h264/aac, loudness
  normalize (two-pass `loudnorm` using measured I/TP/LRA/thresh/offset),
  and sample-rate conversion. `--fix-crf`/`--fix-preset` tune the x264
  re-encode when one is needed; streams that need no change are copied.
- Never invented content: missing audio, sustained silence, black
  frames, wrong duration, and caption/spec problems are reported as
  unfixable. Correction does not create narration, captions, picture,
  or retime cues.
- The corrected output is revalidated automatically against the same
  targets (plus spec/captions if given). The report includes the
  revalidation findings and an `unresolved` list; the exit code follows
  the corrected output when a correction executed, and the original
  otherwise. A dry run never changes the verdict.

## Batch and compare

```bash
python3 tools/shorts_qa.py a.mp4 b.mp4 c.mp4 --json
python3 tools/shorts_qa.py --batch-dir renders/ --markdown-report report.md
python3 tools/shorts_qa.py final.mp4 --compare previous.mp4
```

- Batch: multiple positional files and/or `--batch-dir` (`.mp4`, `.mov`,
  `.webm`, `.mkv`, `.m4v`; `--batch-recursive` to descend). JSON adds
  per-file `results` plus a `summary` with total/passed/failed and
  aggregate error/warning counts; top-level `errors`/`warnings`/
  `findings` aggregate across files with the filename attached.
  `--markdown-report FILE` also writes a human report (works for single
  files too). Spec/captions, if given, are checked against each file.
  Exit 0 only when every file passes.
- Compare: exactly one base file plus `--compare OTHER`. Reports
  measurable deltas only (other minus base): width, height, duration,
  fps, LUFS, true peak, sample rate, aspect ratio, video/audio codec
  changes, and finding counts/codes only in one file. It makes no
  perceptual quality claim. The exit code follows the base file gate;
  an unreadable compare target fails (`COMPARE_TARGET_UNREADABLE`).

## Workflow

1. **Pre-render:** run the spec check as soon as title/script/captions are
   drafted. A script whose implied duration (words / 2.9 per second) is
   >20% off target will not fit its slot - fix words, not playback speed.
2. **Post-render:** run the full gate on the exported file plus spec and
   captions: `python3 tools/shorts_qa.py final.mp4 --spec spec.json
   --captions final.srt --strict`. Gate publishing/scheduling on exit 0.
3. **Fix by measurement, not vibes:** read the finding codes. For
   fixable defects, inspect `--fix --dry-run` first, then `--fix --yes`
   and check the automatic revalidation; for unfixable ones (missing
   audio, silence, black frames, caption timing) fix the edit itself.
   Caption CPS fails: split cues or trim words, never shrink the font
   below legibility.
4. **Re-run after every fix.** A revision never ships on the previous
   render's QA. Report the measured numbers (LUFS, true peak,
   dimensions, duration) with the delivery, not just "QA passed".

## QA gates

- [ ] Video: dimensions, aspect ratio, fps, duration in range, codecs in
      allowlist, audio present, sample rate, A/V mismatch <=0.5s, frame
      count sane, loudness -14 +/-1 LUFS, true peak <=-1 dBTP, no
      sustained silence, no sustained black frames, file probes cleanly
      (defaults; profile/flags override per format).
- [ ] Spec: title in word range, script fits target duration at ~2.9
      words/s, caption font/position inside the safe zone, callout
      labels short, hashtags well-formed, SFX sparse (default
      <=0.5 cues/s).
- [ ] Captions: no overlaps/empty cues, reading speed and cue/line
      lengths within limits, durations and gaps sane, no cue timestamps
      outside the video duration.
- [ ] Exit code checked (`--strict` for publish gates); warnings either
      fixed or explicitly accepted with a reason.
- [ ] A human/agent still watched the video once - this gate cannot see
      a bad crop, a typo burned into a frame, or a dead hook.

Never claim a gate passed that was not actually run; if ffmpeg is
missing, say the video checks could not run instead of implying they
passed.

## Anti-patterns

- **Trusting project settings instead of the decoded file.** Encoders,
  resampling, and platform re-encode change loudness and peaks; measure
  the export.
- **Loosening flags to make a bad export pass.** Flags and profiles
  exist for genuinely different formats (e.g. `--profile horizontal`, or
  `--width 720 --height 1280` for a 720p pipeline), not to bless a
  mistake.
- **Normalizing by peak/RMS and calling it LUFS.** Platforms normalize
  by integrated loudness; a peak-normalized quiet voice stays quiet.
- **Caption walls:** one cue with 100+ characters at 30 chars/s is
  technically "captioned" and practically unreadable.
- **Dense SFX/foley on every second.** Sparse key beats read as
  production value; constant noise reads as a mistake and fights the
  narration.
- **Text in the platform UI zones** (right action rail, bottom caption
  stack, top title area) - it will be covered on the viewer's phone
  even though it looked fine in the editor.
- **Blind `--fix --yes` without reading the dry run**, and treating a
  corrected file as creative approval. Correction only normalizes
  measurable export defects; it cannot rescue missing content.

## Honest limits (what this gate does not prove)

- **No burned-in caption inspection.** Caption safe-zone is checked from
  spec fields (declared font size / position in your spec JSON) and
  caption timing/length from the sidecar .srt/.vtt file. There is no
  OCR or frame analysis of burned-in caption pixels; text rendered
  somewhere else than the spec says will not be caught.
- **Silence/black detection is threshold-based.** `silencedetect` and
  `blackdetect` measure signal levels, not intent: a deliberate pause or
  fade can fail, and a near-silent mumble above the threshold can pass.
  Tune `--silence-*`/`--black-*` or skip explicitly, with a reason.
- **Integrated loudness is a whole-file average.** The silence check
  covers sustained holes, but a passing LUFS still does not prove every
  moment is well mixed.
- **FPS is average container metadata** (`avg_frame_rate`), not a
  full-decode constant-frame-rate validation.
- **Compare is measurement, not perception.** Deltas say what changed
  numerically; they do not say which version looks or sounds better.
- **Correction normalizes, it does not create.** Padding bars, fps
  duplication, and loudnorm change the file; whether the result is
  creatively acceptable still needs a watch. Missing audio/captions/
  picture are never invented.
- **Defaults and profiles are workflow targets, not platform
  requirements.** 1080x1920, 30fps, and -14 LUFS are sensible defaults
  for vertical shorts; platforms accept other values. Every threshold
  is a CLI flag - set them to your pipeline's actual spec.
- A PASS means "no measured defect", not "publishable" in the creative
  sense. Watch the video once yourself.

## Try it in under a minute

[examples/make_demo.sh](examples/make_demo.sh) synthesizes a passing
short and a deliberately broken one with ffmpeg lavfi (color + tone,
loudness measured and corrected to -14 LUFS) and runs the gate on both:

```bash
bash examples/make_demo.sh
```

Tests (deterministic synthetic fixtures generated with ffmpeg lavfi -
valid, wrong resolution, missing audio, quiet, loud, silence, black,
invalid subtitles, corrupted media, multi-failure, correction success
and unfixable correction; video tests skip without ffmpeg unless
`SHORTS_QA_REQUIRE_FFMPEG=1`, which CI sets so green means verified):
`python3 -m unittest discover -s tests -v`

## Example

See [examples/example.md](examples/example.md) for a full worked run: the
demo's real PASS and FAIL reports, a pre-render spec check, JSON output
for pipelines, and how to fix each failure class.
