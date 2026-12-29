# Case study: one broken export, four errors, one correction

![Shorts QA V2 demo - broken export FAILs, correction plan, corrected export PASSes](../assets/shorts-qa-v2-demo.gif)

<sub>24-second demo of the run below. Video: [assets/shorts-qa-v2-demo.mp4](../assets/shorts-qa-v2-demo.mp4).</sub>

## Why this fixture is synthetic, stated plainly

This case study does not use a real AlmostWorks production export, and it
does not pretend to. Production exports carry private voice and engine
material that does not belong in a public repo, and no genuine production
failure was available to share safely. So the input below is a synthetic
fixture built with ffmpeg, combining four export mistakes that are each
common on their own: wrong resolution, wrong frame rate, wrong sample
rate, and audio far below target loudness. Every number after that point
is real: the findings, the correction plan, the corrected file, and the
revalidation all come from running the shipped CLI on that fixture. The
reproduction commands at the end rebuild the same fixture and rerun the
same gate.

## The original file

`broken.mp4`: 6.0 seconds, H.264 video, AAC audio, 4,553,642 bytes.

| Property | Measured | Gate target |
|---|---|---|
| Dimensions | 720x1280 | 1080x1920 |
| Frame rate | 24 fps | 30 fps |
| Audio sample rate | 44,100 Hz | 48,000 Hz |
| Integrated loudness | -48.75 LUFS | -14 LUFS |
| True peak | -47.45 dBTP | warn above -1 dBTP |
| Aspect ratio, codecs, duration, A/V sync | 9:16, h264/aac, 6.00s, 0.00s mismatch | pass |

Nothing here looks broken in a player. The aspect ratio is right, the
codecs are right, and it plays. The failures are the kind an audience
notices instead: a softer picture than the slot allows, motion at the
wrong rate, and audio roughly 35 dB under where the platform expects it,
which reads as "this video is broken" next to everything else in the feed.

## Findings

```bash
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4
# exit code 1
```

```text
  FAIL [VIDEO_WIDTH] width 720 != expected 1080
  FAIL [VIDEO_HEIGHT] height 1280 != expected 1920
  FAIL [VIDEO_FPS] fps 24.00 != expected 30 (tolerance 0.6)
  WARN [VIDEO_SAMPLE_RATE] sample rate 44100 Hz (target 48000 Hz)
  FAIL [VIDEO_LOUDNESS] loudness -48.8 LUFS outside -14+/-2.0
FAIL - 4 error(s), 1 warning(s)
```

Each finding also prints its measured value, the expected value, and a
fix hint. The sample rate is a warning, not an error, because the gate
only fails on sample rate when you pass `--sample-rate` explicitly; the
default target warns. That distinction is deliberate: warnings are for
"probably not what you meant", errors are for "do not publish".

## The correction plan, before anything runs

```bash
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4 --fix --dry-run
# exit code 1 (the input still fails; nothing was executed)
```

```text
  proposed [resolution] scale preserving aspect and pad to 1080x1920
  proposed [fps] normalize frame rate to 30 fps
  proposed [sample_rate] convert sample rate 44100 Hz to 48000 Hz
  proposed [loudness] two-pass loudnorm to -14 LUFS / TP -1.0 dBTP using measured I=-48.75 TP=-47.45
  dry run: nothing executed; output would be broken_fixed.mp4
```

The dry run also prints the exact ffmpeg command it would run. Correction
is opt-in, writes a new file, and never overwrites the original, so the
broken export stays on disk as evidence of what the preset produced.

## Correction and revalidation

```bash
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4 --fix --yes
# exit code 0; wrote broken_fixed.mp4 and revalidated it
python3 skills/shorts-qa/tools/shorts_qa.py broken_fixed.mp4
# exit code 0
```

```text
  PASS [VIDEO_DIMENSIONS] dimensions 1080x1920
  PASS [VIDEO_FPS] fps 30.00
  PASS [VIDEO_SAMPLE_RATE] sample rate 48000 Hz
  PASS [VIDEO_LOUDNESS] loudness -13.9 LUFS (target -14 +/-1.0)
PASS - 0 error(s), 0 warning(s)
```

`--compare` puts the before and after side by side as measurable deltas
only, with no perceptual quality claim:

```bash
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4 --compare broken_fixed.mp4
```

```text
  width: base=720 other=1080 delta=360
  height: base=1280 other=1920 delta=640
  fps: base=24.0 other=30.0 delta=6.0
  lufs_i: base=-48.75 other=-13.95 delta=34.8
  true_peak_dbtp: base=-47.45 other=-12.59 delta=34.86
  sample_rate: base=44100 other=48000 delta=3900
  findings: errors base=4 other=0 delta=-4; warnings base=1 other=0 delta=-1
```

## Before and after

| Property | Before | After | Verdict change |
|---|---|---|---|
| Dimensions | 720x1280 | 1080x1920 | FAIL to PASS |
| Frame rate | 24 fps | 30 fps | FAIL to PASS |
| Sample rate | 44,100 Hz | 48,000 Hz | WARN to PASS |
| Loudness | -48.75 LUFS | -13.95 LUFS | FAIL to PASS |
| True peak | -47.45 dBTP | -12.59 dBTP | PASS to PASS |
| Errors / warnings | 4 / 1, exit 1 | 0 / 0, exit 0 | do not publish to publishable |

## What the correction cannot do

Passing the gate is not the same as recovering the original quality, and
this run shows why. Scaling 720x1280 up to 1080x1920 adds pixels, not
detail. Converting 24 fps to 30 fps duplicates frames; it does not create
the motion a 30 fps render would have had. Loudnorm raising audio by
about 35 dB raises the noise floor with it. The corrected file is
publishable by measurement, and that is genuinely useful when the source
project is gone or the deadline is now. When the project still exists,
the better fix is the one the finding hints name first: fix the export
preset and re-export. The gate's job is to make sure you find out before
your audience does, whichever route you take.

## Reproduce it

Needs Python 3.9+ and ffmpeg/ffprobe on PATH. From the repo root:

```bash
# 1. Build the same synthetic broken fixture (test pattern + quiet tone).
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i "testsrc2=s=720x1280:r=24:d=6" \
  -f lavfi -i "sine=frequency=440:sample_rate=44100:d=6" \
  -filter_complex "[1:a]volume=-30dB,pan=stereo|c0=c0|c1=c0[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset ultrafast -pix_fmt yuv420p \
  -c:a aac -b:a 96k broken.mp4

# 2. Gate it. Expect FAIL, 4 errors, 1 warning, exit code 1.
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4

# 3. See the correction plan. Nothing is executed.
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4 --fix --dry-run

# 4. Execute the correction to broken_fixed.mp4 and revalidate.
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4 --fix --yes

# 5. Gate the corrected file on its own. Expect PASS, exit code 0.
python3 skills/shorts-qa/tools/shorts_qa.py broken_fixed.mp4

# 6. Optional: measurable before/after deltas.
python3 skills/shorts-qa/tools/shorts_qa.py broken.mp4 --compare broken_fixed.mp4
```

Measured values can differ in the last decimal across ffmpeg versions;
the findings and verdicts should not. See [testing](testing.md) for the
test suites behind the checker and [limitations](limitations.md) for what
a PASS does not prove. Back to the [README](../README.md) or the
[examples index](examples.md).
