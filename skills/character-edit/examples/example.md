# Example: 22-second hero character edit (personal use)

> All names, numbers, and timestamps below are invented for illustration.

## Scenario

A user wants a personal (not-to-be-posted) vertical edit of a fictional armored
hero, cut to a specific song they name. They want the suit-up moment to land
exactly on the drop, a slow build before it, and a hero pose as the final frame.
They have no clips of their own, so footage comes from official trailers.

## Exact prompt the user gives the agent

```text
Make me a personal character edit, not for posting. Subject: the armored hero
from the trailer I linked. Song: use the exact track in ~/music/track.mp3,
don't swap it. About 22 seconds, 1080x1920. Slow and tense before the drop,
suit-up lands on the drop, end on a hero pose, not scenery. Caption just the
hero's name at the end, big and bold.
```

## Step-by-step expected run

1. **Brief lock.** Confirm: personal use, named song file, 22s target,
   1080x1920 @ 60fps, final-frame hero pose, one end caption. No song swap.
2. **Asset intake.** Download 3 official trailers into `project/assets/` with
   `yt-dlp`, probe each (`ffprobe`): e.g. 1920x1080, 23.976fps, 2m14s. Note any
   baked-in subtitles/watermarks per source.
3. **Music map first.** Run `scripts/analyze_music.py` on the track. Example
   output: 140 BPM, drop at 12.000s (frame 720 @ 60fps), accents at 12.000,
   12.857, 13.714, 15.429s, outro release at 20.571s. Save `beats.json`.
4. **Shot catalogue.** Extract contact sheets (1 fps tiles) per trailer, pick
   11 shots. For each, record: source + in/out, action-peak frame (e.g.
   "helmet closes, source frame 3412"), motion direction, crop-focus x,
   subtitle/watermark risk. Reject 2 shots whose subtitles survive the 9:16 crop.
5. **Rough cut, effects OFF.** Assemble on the eighth-note grid from the drop:
   `beat(i) = 720 + i * (60/140/2*60)` ≈ every 12.857 frames. Watch it muted
   and with music: hook (close-up, 0-2s) → anticipation (slow push-ins) →
   suit-up peak exactly on frame 720 → escalation → climax → hero pose held
   1.2s → blackout. If it does not compel here, re-pick shots; do not hide a
   weak cut under effects.
6. **Velocity per shot.** Author curves individually (see
   `references/velocity.md`): e.g. pre-drop hold at 0.45x, suit-up
   fast-slow-fast protecting the helmet-close payoff frames, climax shots
   2.5-3.5x into 0.6x impact holds. Never one global preset.
7. **Optical flow + impacts.** DIS flow at half-res for fractional frames;
   reject warps (diff < 0.85 or > 28) and fall back to nearest frame. Shake,
   RGB split, and exposure flash only on the 3 major impacts (drop + 2 accents),
   not on every cut.
8. **Grade + caption.** Contrast LUT, cool shadows / warm highlights, vignette.
   Verify the bold font file exists on the render machine *before* rendering;
   caption at 76px, checked on a decoded frame at phone size, inside safe zone
   (x < 892, clear of bottom UI).
9. **Export.** H.264 CRF 15, AAC, loudness normalized to -12.5 LUFS, true peak
   -1.3 dBTP. Save `timeline.json` + render params beside the export so the
   edit is reproducible.
10. **QA on the decoded export.** Run `scripts/qa.py`, extract a contact sheet,
    inspect first frame, drop frame ±1, and last second frame-by-frame.

## Sample deliverable / report

```text
Done: hero-edit.mp4 (personal use, not cleared for posting)
- Spec: 1080x1920, 60fps, 22.0s, H.264 CRF15 + AAC, 18.4 MB
- Audio: -12.4 LUFS integrated, true peak -1.3 dBTP
- Sync: suit-up action peak on drop frame 720 (0 frames off);
  other 3 primary accents within 1 frame
- Shots: 11 used, 2 rejected (baked-in subtitles after crop)
- Final frame: hero pose held 1.2s, verified on decoded export
- Caption: hero name, 76px bold, inside safe zone, font verified pre-render
- QA: PASS (resolution, fps, loudness, TP, no mid-edit black > 0.5s)
- Reproducibility: timeline.json + beats.json saved in project/
- Limitation: one climax shot uses nearest-frame fallback for 4 frames
  (flow warp rejected); slight judder possible on a large screen.
```

## QA / verification checklist

- [ ] Song is the exact named track, unswapped; personal-use status stated.
- [ ] `qa.py` exits 0: 1080x1920, 60fps, -14..-11 LUFS, TP <= -1.
- [ ] Primary action peaks within 1 frame of their transients (check decoded
      frames, not just the timeline).
- [ ] Rough cut was reviewed with effects off before compositing.
- [ ] No warped faces/limbs, mask chatter, or interpolation tears on the
      contact sheet; fallbacks noted.
- [ ] No baked-in subtitles/watermarks visible after crop, including final frame.
- [ ] Caption font existed pre-render; text legible at phone size, in safe zone.
- [ ] Last second is a hero image of the subject, not scenery.
- [ ] No mid-edit near-black segment > 0.5s (excluding intentional blackout).
- [ ] `timeline.json`, `beats.json`, and params saved; report lists limitations.

## Common failures / anti-patterns

- **Cutting before mapping the music**, then nudging clips to fit - peaks drift
  and the drop lands mid-gesture instead of on the impact.
- **Syncing cuts, not action peaks**: the cut is on beat but the helmet closes
  6 frames later; it feels late even though the grid is "correct."
- **Global velocity preset** on every shot, which speeds through the payoff
  frames the edit exists to show.
- **Effects as camouflage**: shake/flash/RGB on every cut to hide a rough cut
  that never compelled with effects off.
- **Blind center crop** that decapitates the subject or keeps a subtitle strip;
  crop must track the subject and be checked after cropping.
- **Claiming specs QA did not verify** (e.g. reporting 1080x1920 when the
  export is 540x960). Render success is not done; decode and measure.
- **Missing font file** silently falling back to thin tiny caption text.
- **Ending on scenery** because the last source clip ran out - reserve and
  verify the final hero frame explicitly.
