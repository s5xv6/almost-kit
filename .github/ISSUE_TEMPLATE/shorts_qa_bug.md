---
name: Shorts QA bug
about: The flagship checker gave a wrong PASS/FAIL, crashed, or disagrees with the docs
title: "[shorts-qa] "
labels: bug
assignees: ""
---

## What happened

<!-- The verdict you got, and why you believe it is wrong. A false PASS
     (broken file passed) is the most serious bug this repo can have -
     say so plainly if that is what you found. -->

## What you expected

<!-- The verdict/findings the file should have produced. -->

## Exact command

```bash
python3 skills/shorts-qa/tools/shorts_qa.py ...
```

## Report output (redacted)

<!-- Paste the human report or --json output. Redact file paths or
     titles you do not want public. Synthetic/repro files only - please
     do not attach private assets. If you can, say how to generate a
     synthetic file that reproduces it (ffmpeg lavfi commands welcome). -->

```text

```

## Environment

- OS:
- Python version (`python3 --version`):
- ffmpeg version (`ffmpeg -version | head -1`):
- How you installed (npx skills add / git clone / copied folder):
- Agent framework + version, if an agent ran it (or "terminal only"):

## Input file facts

- Container/codecs (`ffprobe` summary if you have it):
- Dimensions / fps / duration:
- Anything unusual (variable frame rate, no audio track, captions sidecar, spec JSON):
