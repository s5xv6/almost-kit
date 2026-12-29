# Worked example: gate a short before publishing

Scenario: you rendered a 6-second vertical short and want proof — not hope —
that it is the right size, loud enough, and readable before it goes out.
This example uses the bundled synthetic demo so every number below is real
and reproducible in under a minute, then shows how the same commands apply
to your own render.

## 1. Generate a passing short and a broken one

[make_demo.sh](make_demo.sh) needs only ffmpeg. It measures a synthetic
440 Hz tone with ffmpeg's `loudnorm`, applies exactly the gain needed to
land on -14 LUFS, and encodes a 1080x1920/30fps clip (`good.mp4`). It also
encodes a deliberately broken twin: 720x1280 and far too quiet
(`broken.mp4`). Then it runs the checker ([../tools/shorts_qa.py](../tools/shorts_qa.py))
on both.

```bash
bash examples/make_demo.sh
```

## 2. The PASS report (video + spec + captions, strict)

The good clip is checked together with [sample-spec.json](sample-spec.json)
(the pre-render plan: title, script lines, caption placement, callouts,
hashtags, SFX cues) and [sample.srt](sample.srt) (sidecar captions).
`--strict` means even warnings would fail the gate:

```bash
python3 tools/shorts_qa.py good.mp4 \
  --spec examples/sample-spec.json --captions examples/sample.srt --strict
```

Real output:

```text
[video]
  PASS dimensions 1080x1920
  PASS fps 30.00
  PASS duration 6.00s
  PASS frame count 180 matches duration*fps
  PASS A/V durations agree within 0.00s
  PASS loudness -14.1 LUFS (target -14 +/-1.0)
  PASS true peak -13.2 dBTP
[spec]
  PASS title 6 words
  PASS script 17 words ~= 5.9s at 2.9 words/s vs target 6.0s (2% off)
  PASS caption font 64px
  PASS caption top y=1300 inside safe zone
  PASS 4 hashtags, well-formed
  PASS SFX density 0.33/s
[captions]
  PASS 3 cues: lengths, reading speed, durations and gaps all within limits
PASS — 0 error(s), 0 warning(s) (strict: warnings fail)
```

Exit code 0: safe to publish or schedule. Note the loudness line is
*measured on the decoded audio* — the tone was corrected to -14 LUFS and
the checker confirms -14.1 after AAC encoding, which is the number the
platform's normalization will see.

## 3. The FAIL report (what broken looks like)

```bash
python3 tools/shorts_qa.py broken.mp4
```

```text
[video]
  FAIL width 720 != expected 1080
  FAIL height 1280 != expected 1920
  PASS fps 30.00
  PASS duration 6.00s
  PASS frame count 180 matches duration*fps
  PASS A/V durations agree within 0.00s
  FAIL loudness -48.8 LUFS outside -14+/-2.0
  PASS true peak -46.9 dBTP
FAIL — 3 error(s), 0 warning(s)
```

Exit code 1. Each failure maps to a concrete fix, never to loosening a
flag: wrong dimensions → fix the export preset to 1080x1920; -48.8 LUFS →
the mix/export gain is broken, re-normalize with
`loudnorm=I=-14:TP=-1` and re-check. A true-peak failure (above -0.8 dBTP)
means clipping risk after platform re-encode: lower the limiter ceiling
to -1 dBTP or below.

## 4. Pre-render: check the plan before spending render time

The spec check alone catches the expensive mistakes early — a 120-word
script cannot fit a 6-second slot at ~2.9 words/second of narration, a
40-character callout will clip on a phone, `#two words` is not a hashtag:

```bash
python3 tools/shorts_qa.py --spec examples/sample-spec.json
python3 tools/shorts_qa.py --captions examples/sample.srt
```

Caption failures read the same way: an overlap, a cue flashing by in 0.4s,
or 45 chars/second of reading speed each get a named line with the cue
number, so the fix is "split cue 7" rather than "captions feel off".

## 5. Machine-readable output for pipelines and agents

Add `--json` and gate on the exit code (0 pass / 1 fail; `--strict` makes
warnings fail too):

```bash
python3 tools/shorts_qa.py final.mp4 --spec spec.json \
  --captions final.srt --strict --json
```

```json
{
  "ok": true,
  "strict": true,
  "info": {"width": 1080, "height": 1920, "fps": 30.0,
           "video_duration": 6.0, "lufs_i": -14.05,
           "true_peak_dbtp": -13.16, "script_words": 17,
           "caption_cues": 3},
  "errors": [],
  "warnings": [],
  "findings": [{"level": "pass", "category": "video",
                "message": "dimensions 1080x1920"}]
}
```

(Info/findings trimmed here; the real payload carries every measurement.)

## 6. Tuning thresholds for a different format

Defaults target mainstream vertical shorts. A 720p pipeline, a 60fps
gaming clip, or a platform with a different loudness norm is a flag away —
document the deviation where you set it:

```bash
python3 tools/shorts_qa.py clip.mp4 --width 720 --height 1280 --fps 60 \
  --lufs-target -16 --min-duration 15 --max-duration 90
```

`python3 tools/shorts_qa.py --help` lists every threshold with its default.

## 7. Verify the checker itself

```bash
python3 -m unittest discover -s tests -v
```

23 tests: spec and caption logic plus synthetic ffmpeg clips covering
pass, wrong dimensions, quiet audio, missing audio, and duration range
(video tests skip cleanly when ffmpeg is absent). See
[../tests/test_shorts_qa.py](../tests/test_shorts_qa.py).

## What this gate does not do

It cannot see a bad crop, a typo burned into a frame, a dead first second,
or a joke that does not land. Run the gate, then watch the video once.
Measurement plus eyes is the publishable bar; either alone is not.
