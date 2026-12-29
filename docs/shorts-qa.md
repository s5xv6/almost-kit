# Shorts QA in detail

Shorts QA is the initial marketing flagship of AlmostKit, one skill in a
general-purpose collection of 16. This page holds the detailed checker
documentation so the [README](../README.md) can stay about the whole
toolkit. The skill itself lives in
[skills/shorts-qa](../skills/shorts-qa/SKILL.md).

## What it measures

Shorts QA measures the file you actually exported, not the project you
meant to export:

- Dimensions, aspect ratio, average fps, duration, frame count
- Video and audio codecs, audio sample rate, audio/video drift
- Decoded integrated loudness (LUFS) and true peak
- Sustained silence and sustained black frames
- Corrupt, truncated, or missing input (fails loudly, never passes)
- A pre-render spec JSON (title, script length, hashtags, SFX density,
  caption settings) and SRT/VTT caption reading speed

Every finding is structured: a stable code, the measured value, the
expected value, and a remediation. The verdict is PASS or FAIL with
exit code 0 or 1, in text, strict JSON, or a Markdown report, so a
person or a pipeline can gate an upload on it.

## Profiles

Named profiles cover repeat setups: `vertical` (1080x1920),
`horizontal` (1920x1080), and `square` (1080x1080), plus user profile
files in JSON. Profiles are configurable workflow targets, not
platform rules. Explicit flags always override profile values.

## Correction mode

`--fix --dry-run` prints the correction plan and the exact ffmpeg
command without writing anything. `--fix --yes` executes it: scale and
pad to target resolution, fps normalization, codec conversion, sample
rate conversion, and two-pass loudnorm using measured values. The
original is never overwritten. The corrected file is written to a
temporary file first and published only when revalidation passes; a
rejected correction is kept under a separate `.rejected` name and any
prior output is preserved.

## Batch and compare

Batch mode checks several exports in one run (multiple files or
`--batch-dir`, optional recursion) and reports per file, with an
optional Markdown report. Compare mode (`--compare`) reports measurable
deltas between two versions of a file: resolution, duration, fps,
loudness, peak, codecs, and finding codes. It makes no perceptual
quality claim.

## Data preservation rules

- The demo deletes nothing: it refuses any nonempty output directory
  and defaults to a fresh unique directory.
- `--markdown-report` refuses input files and existing outputs by
  default, uses exclusive create, and collision checks cover every
  planned output against every input, hard links included.
- Failed or rejected corrections never delete a prior output.

## Reproduce it

```bash
bash skills/shorts-qa/examples/make_demo.sh
python3 skills/shorts-qa/tools/shorts_qa.py your-short.mp4 --strict
python3 skills/shorts-qa/tools/shorts_qa.py your-short.mp4 --json
SHORTS_QA_REQUIRE_FFMPEG=1 python3 -m unittest discover -s skills/shorts-qa/tests -v
```

The two-fixture demo above is different from the README demo GIF,
which shows the V2 correction case study. Full numbers:
[case study](case-study.md). What the checker cannot prove:
[limitations](limitations.md). Test evidence: [testing](testing.md).
