---
name: character-edit
description: High-end personal TikTok character edits (Marvel, anime, cars, any subject) with velocity curves, beat-synced impacts, optical flow, masking. Song named by the user, personal use, not posting. NOT other channel pipelines.
---

# Character Edit

Output 1080x1920, 60fps, 20-25s default, H.264 CRF15 + AAC, -11 to -14 LUFS, TP <=-1.
Personal edits: actual song they name, never swap. Assets: yt-dlp for official trailers/scenepacks into project/assets/. Keep separate from other production pipelines.

## Inputs and outputs

- Inputs: subject, the exact song the user names, vibe, length target, and source clips or links (see Brief template).
- Outputs: one 1080x1920, 60fps personal edit, its timeline and shot files, QA output, and a deliverable report.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Non-negotiables
1. Analyze music before timeline. Catalogue footage before selecting shots.
2. Align ACTION PEAKS (helmet closes, impact lands) to transients, not just cuts. Sync <=1 frame primary.
3. Clean rough cut must compel with effects OFF before compositing.
4. Velocity authored per shot, never global preset. Protect payoff frames.
5. Every effect needs visual/musical reason. Shake/RGB/flash only major impacts.
6. Full-res compositing (a past edit rendered internally at 612x1088 and shipped soft). No blind center crop, track subject, safe zones x<892.
7. Reject warped faces/limbs, mask chatter, interpolation tears. Fallback nearest frame.
8. Save timeline JSON + params, reproducible. Inspect decoded export frame by frame, contact sheet.
9. Reserve signature moment for drop. Emotional arc: hook personality, anticipation, transformation, escalation, climax, final hero image + blackout/release.
10. Report limitations honestly. Render success != done.
11. Captions: verify the font file EXISTS on the render machine before rendering (a past edit pointed drawtext at a missing DejaVuSans-Bold.ttf and fell back to thin tiny text). Bold font, >=64px at 1080 wide, checked on a decoded frame at phone size.
12. Reject shots with baked-in subtitles/watermarks visible after crop, or crop them fully out.
13. Final frame must be a hero image of the subject, verified on the decoded last second, not scenery/clouds.

## Workflow
1. Brief: subject, song (named), vibe, length. Assets download, probe.
2. Music map: scripts/analyze_music.py (spectral flux, low energy, autocorr tempo, transient refine) -> beats.json with drop, accents, sections.
3. Shot catalogue: contact sheets per source, pick 8-14 shots, note action peak frame, motion direction, crop focus x.
4. Timeline: segments on eighth-note grid from drop frame. beat(i)=drop_frame+i*(60/BPM/2*60).
5. Velocity profiles (references/velocity.md): hold, decel, accel, fast-slow-fast, smoothstep. Map output u->source q, fractional frame.
6. Optical flow DIS FAST half-res, bidirectional warp, reject diff<0.85 or >28, frac<.09 or >.91 nearest.
7. Impacts: decaying shake (9px H,13px V,15f, rot .52deg, zoom 4.9%), directional blur 10/6/3/1, whip 21px, RGB offsets 3/2/1 major only, exposure [0.54,0.19,0.072,0.026,0].
8. Transitions: match cuts, luminance diagonal wipe (references/masking.md), masked reveals. No generic presets.
9. Grade: contrast LUT, cool shadows warm highlights, vignette, unsharp, protect highlights.
10. QA: scripts/qa.py HARD-FAILS (exit 1) on resolution !=1080x1920, fps !=60, loudness outside -14..-11 LUFS, TP >-1, mid-edit near-black >0.5s (pix_th=0.04, so dark grades dont false-fail). Never claim specs QA did not verify (a past v1 shipped 540x960 while claimed as 1080). Plus beat-sync check. Deliver the file only after QA PASS, or with failures stated.

## Requirements

Python 3, ffmpeg/ffprobe, and yt-dlp on PATH; NumPy + SciPy for
`scripts/analyze_music.py` and OpenCV for the compositing steps the agent
writes per project (see requirements.txt, unpinned - pin versions in your
project venv). `scripts/qa.py` itself is stdlib + ffmpeg/ffprobe only.
A bold font file must exist on the render machine. Optional later: SAM2
rotoscope, Depth Anything parallax, RIFE, RAFT, only when a shot needs it;
check their licenses and your GPU/RAM headroom first. Source footage and
music rights are the user's responsibility; this skill is written for
personal, non-posted edits.

## Brief template

Lock these before downloading anything; ask only for what is missing:

- Subject and source links (or "you pick from official trailers")
- Exact song: file or named track, never substituted; personal use vs posting
- Length target (default 20-25s) and vibe in one line
- Signature moment: what must land on the drop
- Caption text, if any, and final-frame expectation (hero image of subject)

## Project layout and revisions

```text
project/
  assets/          # source clips, untouched
  beats.json       # music map: BPM, drop, accents, sections
  shots.md         # catalogue: source, in/out, action peak, crop focus, risks
  timeline.json    # segments, velocity curves, effects, params
  export/          # rendered file + contact sheet + QA output
```

Revisions edit `timeline.json` / `shots.md` and re-render; never hand-tweak an
export. Keep the previous export until the new one passes QA, and report what
changed (shots swapped, sync moved, grade changed) rather than just "v2 done."

## Deliverable report

Every delivery states: file name, verified spec (resolution, fps, duration,
codecs, size), measured loudness/true peak, sync accuracy on primary accents,
shots used/rejected with reasons, QA pass/fail per gate, where the
reproducibility files live, and known limitations (fallbacks used, judder,
rights status for posting). Never claim a spec QA did not measure.

## Failure handling

- Missing or wrong song file: stop and ask; never substitute a similar track.
- A shot fails masking or interpolation checks: use the nearest-frame fallback or drop the shot, and say which.
- QA hard-fails: fix and re-render, or deliver only with the failures stated plainly.

## Verification checklist

- [ ] Clean rough cut works with effects off before compositing.
- [ ] `scripts/qa.py` passes: size, fps, loudness, true peak, no mid-edit near-black.
- [ ] Primary action peaks land within 1 frame of their transients.
- [ ] Decoded export inspected frame by frame; final frame is a hero image of the subject.
- [ ] Caption font file exists and text is readable at phone size.

## Limitations

- Written for personal, non-posted edits; footage and music rights are the user's responsibility.
- Optical flow and masking can still warp on fast or occluded motion; rejected shots stay rejected.
- QA measures specs and sync, not whether the edit feels good. Watch it once.

## Example

See [examples/example.md](examples/example.md) for a worked 22-second personal
hero edit: exact user prompt, step-by-step run, sample report, QA checklist,
and common anti-patterns.
