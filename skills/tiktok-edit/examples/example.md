# Example: 28-second phonk velocity edit for posting

> All names, numbers, and timestamps below are invented for illustration.

## Scenario

A user wants a short vertical fan edit of a sports car from their own phone
clips, and this one *is* for posting. They have no song in mind. Because it
will be posted and no song is named, the agent defaults to a generated beat
rather than a copyrighted track, and says so up front.

## Exact prompt the user gives the agent

```text
Make me a TikTok edit from the car clips in ~/clips/car-day/ — phonk style,
fast, about 30 seconds, I'm posting this one. No song in mind, you decide.
Text stamps are fine but keep them minimal.
```

## Step-by-step expected run

1. **Brief in one line.** Subject: user's car clips; template: phonk/velocity;
   audio: generated beat (posting + no named song); length ~28s; minimal text.
   State the music choice and why; do not silently pick a copyrighted song.
2. **Inspect every clip first.** Example intake: 9 clips, 4K/30fps phone video,
   6-18s each. Privacy check on every frame: reject 1 clip showing a license
   plate close-up the user did not ask to feature and 1 frame range with a
   notification banner; note usable ranges for the other 8.
3. **Beat grid.** Generate/synthesize a phonk beat at 145 BPM (kick/808/
   cowbell/hats) or set the grid to the generated track's BPM. Run
   `scripts/beat_grid.py`: beat = 0.414s; drop at 8.276s (beat 20). Calm
   section cuts every 2 beats (0.828s), drop section every 1 beat.
4. **Hook first.** Open on the strongest frame (low-angle rolling shot, exhaust
   flare) in the first 1s — no slow logo build. Order escalates: detail shots
   → rolling shots → launch → hero parked shot as the loop point.
5. **Assemble.** Center-crop to 9:16 tracking the car (not blind center when
   the car sits left of frame), scale 1080x1920 @ 30fps, hard cuts snapped to
   the grid within ±80ms. Keep a cue sheet (`cue-sheet.csv`: clip, in, out,
   effect) so a revision is a row edit, not a rebuild.
6. **Effects, timed.** 0.5x slow push-ins through the buildup; snap to 3.5x
   within 3 frames of the drop; zoom punch 100→115% on 4 impact beats; shake
   4-6 frames after impacts only; one flash-frame transition into the hero
   shot; reverse-play insert stacked on the drop for a second hit.
7. **Text.** Three stamps maximum, 2-3 words each (e.g. model name, one spec,
   end-card word), condensed bold sans, white + dark stroke, inside safe zones
   (clear of right rail x > 892 and bottom caption area). One animation style.
8. **Grade + audio.** Contrast/saturation punch, vignette, grain 0.04,
   chromatic aberration 1-2px only on fast moves. Loudnorm to -14 LUFS,
   TP <= -1 dBTP. Two SFX placements (riser into drop, impact on hero shot),
   ducked under the beat. Last frame rhymes with first for looping; audio
   tail <= 0.05s.
9. **QA gate.** `ffprobe` the export, run `scripts/qa_check.py`, extract a
   contact sheet + 3 frames, check crop/text/privacy visually, `blackdetect`
   and silence scan.
10. **Deliver** with spec line and posting note.

## Sample deliverable / report

```text
Done: car-day-edit.mp4
- Spec: 1080x1920, 30fps, 28.3s, H.264 + AAC, 14.1 MB
- Audio: generated phonk beat @ 145 BPM (no copyrighted song, safe to post),
  -14.1 LUFS, true peak -1.2 dBTP
- Sync: 17 cuts, all within 60ms of the beat grid; drop snap at 8.28s
- Clips: 8 of 9 used; 1 rejected (plate close-up), 1 range trimmed
  (notification banner) — privacy check passed on final frames
- Text: 3 stamps, safe-zone checked on contact sheet
- QA: PASS (res/fps/codecs, no black segments > 0.2s, no silence gaps)
- Note: footage is your own; beat is generated, so no mute/claim risk
  from audio. Want any shot swapped? Cue sheet is saved, it's a quick change.
```

## QA / verification checklist

- [ ] Music route matches posting intent: named song only if user accepts the
      claim/mute risk after one warning; otherwise licensed/generated audio.
- [ ] Every source frame privacy-checked (chats, plates, notifications,
      passwords) — including frames revealed by zoom-outs.
- [ ] Hook lands in the first 1s; no dead stretch > 2-3s without a cut, zoom,
      or text change.
- [ ] Cuts within ±80ms of strong beats (kick/808, not vocals, for phonk).
- [ ] Text inside safe zones, readable muted, <= 2 animation styles.
- [ ] Export verified by `ffprobe`: 1080x1920, 30fps, H.264 + AAC, duration.
- [ ] Loudness ≈ -14 LUFS, TP <= -1 dBTP; SFX sparse (1-3) and ducked.
- [ ] Contact sheet + 3 frames visually checked; no black/silence gaps.
- [ ] Loop ending: last frame rhymes with first, minimal audio tail.
- [ ] Cue sheet saved; report states limitations honestly, no fake scores.

## Common failures / anti-patterns

- **Silently swapping the named song** for a generated beat (or vice versa).
  Flag it; the user decides.
- **Posting a copyrighted track without the one warning** — the edit gets
  muted after upload and the work is wasted.
- **Slow build intro**: 4 seconds of logo/fade before anything moves; viewers
  leave before the drop.
- **Constant effects**: shake/zoom/aberration on everything, so the drop has
  nothing left to escalate to.
- **Text under the UI**: stamps behind the right rail or bottom caption area,
  unreadable on the actual platform.
- **Skipping the privacy pass** on the user's own screenshots/clips and
  publishing a notification or chat.
- **Blind center crop** cutting the subject in half on off-center shots.
- **No cue sheet**, so "swap shot 3" means rebuilding the whole edit.
- **Declaring QA passed without probing the file** — wrong fps/resolution
  shipped on trust.
