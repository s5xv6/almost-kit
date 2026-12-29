---
name: tiktok-edit
description: TikTok/Reels/Shorts fan edits and showcase edits with code only (ffmpeg + yt-dlp + Python). Beat-synced phonk/velocity edits, lyric/caption edits, rice/showcase edits, trailer-clip edits. Use when the user asks for an "edit" (Iron Man, anime, cars, a PC rice/setup, gaming clips) or wants a clip cut to music.
---

# TikTok Edit (code-only fan/showcase edits)

Adapted from two MIT-licensed repos -
[Dani-Devlop/edit-master-skill](https://github.com/Dani-Devlop/edit-master-skill)
(graphics-first scene engine, karaoke captions, beat-locked cuts, honest QA gates,
genre presets) and
[iamaanahmad/agents-video-editing-skills](https://github.com/iamaanahmad/agents-video-editing-skills)
(ffmpeg essentials, vertical-shorts safe zones, captions, audio mixing/LUFS,
platform export, video QA) - plus current TikTok edit research. All text and
scripts here are rewritten equivalents, not copies.

Output: **1080x1920, 30fps, H.264 + AAC, ~15-45s**, saved as `<slug>-edit.mp4`.

## Inputs and outputs

- Inputs: subject, vibe or template, the named song or a generated beat, length target, and source clips or screenshots.
- Outputs: one 1080x1920, 30fps edit file, its cue sheet and beat grid, QA results, and a deliverable report.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Music policy (confirm the user's rule first)

- **Personal edit (not posting): actual song is fine.** Use a file they supply,
  or fetch the song they name. They explicitly want real songs for personal edits.
- **Posting it:** warn once - copyrighted song/footage can get muted, claimed,
  or struck. Offer: platform's licensed sound library, or an original/generated
  beat (Python synth phonk: kick/808/cowbell/hats at the target BPM).
- Default when they don't name a song and might post: generated beat.
- Never silently swap their named song for a generated beat; ask or flag.

## Workflow

1. **Brief in one line:** subject, vibe/template, song or generated beat, length.
   Don't interrogate when the user signals "you decide" - pick a template and state the choice.
2. **Source clips:**
   - Trailers/official uploads via `yt-dlp` (official channels preferred):
     `yt-dlp -f "bv*[height<=1080]+ba" --download-sections "*MM:SS-MM:SS" <url>`
     Grab 8-14 punchy moments (suit-up, impact, close-up, hero pose).
   - Their own clips/screenshots: inspect every frame first. **Privacy check:**
     reject/crop anything with chats, contacts, notifications, passwords.
   - No clips available -> motion-graphics fallback (PIL/ffmpeg title cards,
     HUD rings, particles) in subject palette. Still deliver.
3. **Beat grid:** detect or set BPM. Cut points on strong beats (kick/808 hits,
   not vocals, for phonk). `scripts/beat_grid.py` prints cut times for a BPM +
   offset; snap clip durations to whole beats/bars (2 beats calm, 1 beat drop).
   Beat-sync tolerance +/-80ms; sentence/vocal start wins over grid for lyric edits.
4. **Assemble (ffmpeg):** center-crop to 9:16, scale 1080x1920, hard cuts on
   beat, concat demuxer or filter_complex. Keep a cue sheet (clip, in, out,
   effect) in the work dir so revisions are cheap.
5. **Effects, timed not constant:**
   - Velocity ramp: 0.4-0.6x hold through buildup -> snap 3-5x within 3 frames
     of the drop (`setpts` segments + `minterpolate` if juddery).
   - Zoom punch 100->115% on impact beats (`zoompan` or scale+crop animated).
   - Shake: small `crop` x/y jitter for 4-8 frames after impact only.
   - Flash frame / whip / blur-peak cut on transitions; reverse-play insert
     stacked on the drop for a second hit.
   - Match cuts: similar shape/motion across the cut reads as one move.
6. **Text:** condensed bold sans, white + dark stroke, 2-3 words per stamp,
   inside safe zones (avoid right rail x>892, bottom caption/UI area).
   Lyric edits: one line per vocal hit, fade out before next lands.
   Karaoke captions (talking clips): single active-word highlight, word-timed.
   Max ~2 text-animation styles per video; kinetic type scale <=1.15.
7. **Grade:** contrast/saturation punch, vignette, light grain (<=0.06),
   chromatic aberration <=2px only on fast moves. Subject palette accents
   (e.g. a crimson/gold/cyan palette).
8. **Audio:** loudness ~ -14 LUFS, true peak <= -1 dBTP (`loudnorm`).
   SFX (whoosh/pop/impact/riser) sparse: 1-3 placements, ducked under music.
   Loop ending: last frame rhymes with first; <=0.05s audio tail.
9. **QA gate (never skip):** ffprobe (duration/res/fps/codecs), extract
   contact sheet + 3 frames, visually check crop/text/privacy, check black
   frames (`blackdetect`) and silence gaps. Report honestly; no fake scores.
10. **Deliver:** the file + one-line spec + posting-risk note if copyrighted
    song/footage. Ask "ship it or change it?" only if the user wants iterations.

## Templates

- **Phonk edit:** distorted-bass track, slow push-in 0.5x -> snap on 808,
  zoom punches, shake, flash cuts, minimal text (name/title stamps).
- **Velocity edit:** continuous speed-curve play (1x->3x->0.4x), motion blur on
  transitions, cuts at peak velocity, music unwarped.
- **Lyric/caption edit:** still or slow-mo base, lyric stamps on vocal hits,
  or karaoke word-highlight captions for talking footage.
- **Rice/showcase edit:** screenshots/wallpaper cards, zoompan in/out alternating,
  spec/feature text cards, punchline end card. Privacy-check every screenshot.
- **Trailer hero edit:** escalating clip order (origin -> power -> hero pose ->
  title card), drop synced to biggest moment, title + quote finale.

## Retention rules (research)

- Hook in first 1s: strongest frame/drop/close-up first, no slow build.
- No dead frames: cut, zoom, or text change at least every 2-3s; faster at drop.
- Pacing follows song energy: long holds calm, rapid cuts intense.
- End loops into start; best part of the song, not the intro.
- Captions/text readable muted; safe-zone compliant.

## ffmpeg recipes

```bash
# Vertical crop+scale a clip segment
ffmpeg -ss 12.0 -t 2.4 -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920,fps=30" -an seg.mp4

# Speed segment (0.5x slow-mo / 3x snap) - setpts factor = 1/speed
ffmpeg -i seg.mp4 -vf "setpts=2.0*PTS" slow.mp4
ffmpeg -i seg.mp4 -vf "setpts=0.333*PTS" fast.mp4

# Zoom punch (animated crop then scale)
ffmpeg -i seg.mp4 -vf "scale=1242:2208,crop=1080:1920:'(in_w-out_w)/2*(1-t/2)':'(in_h-out_h)/2',scale=1080:1920" punch.mp4

# Text stamp (bold, stroke, safe zone)
ffmpeg -i seg.mp4 -vf "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='I AM IRON MAN':fontsize=72:fontcolor=white:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h*0.78" out.mp4

# Grade + grain + vignette
ffmpeg -i seg.mp4 -vf "eq=contrast=1.08:saturation=1.25,vignette=PI/5,noise=alls=6:allf=t" graded.mp4

# Concat segments (same codec params)
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4

# Music mux + loudnorm, shortest wins, fade out
ffmpeg -i joined.mp4 -i song.mp3 -filter_complex "[1:a]loudnorm=I=-14:TP=-1,afade=t=out:st=35:d=2[a]" -map 0:v -map "[a]" -c:v copy -shortest final.mp4

# QA
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration final.mp4
ffmpeg -i final.mp4 -vf "fps=1,scale=270:480,tile=6x6" contact_sheet.jpg
ffmpeg -i final.mp4 -vf blackdetect=d=0.2 -f null - 2>&1 | grep black
```

## Requirements

Python 3, ffmpeg/ffprobe, and yt-dlp on PATH for sourcing clips. The helper
scripts below are stdlib + ffmpeg only; the optional motion-graphics
fallback uses Pillow (PIL), which is not bundled - install it separately
or use ffmpeg title cards. The drawtext recipe assumes a DejaVu Sans Bold
font at the Linux path shown; adjust `fontfile=` to a font that exists on
your machine. Downloading trailers/songs and posting copyrighted material
carry rights/platform risk - see Music policy.

## Helper scripts (rewritten, stdlib+ffmpeg only)

- `scripts/beat_grid.py` - BPM + offset -> cut-time list (beats/bars).
- `scripts/qa_check.py` - ffprobe summary + black/silence scan + contact sheet.

Run scripts only from this skill folder. Never run scripts cloned from the
source repos without a fresh safety review.

## Sources and license note

Both source repos state MIT licensing (verify the current upstream license
before redistributing adapted text). Ideas adapted: edit-master's beat-locked
cuts, karaoke captions, genre presets, QA gates; agents-video-editing-skills'
ffmpeg/vertical/captions/audio/export/QA playbook split. Research additions:
hook-first retention, phonk speed-ramp snap, velocity curves, lyric stamps,
loop endings (creator-editing guides; re-verify platform norms before relying on them).

## Choosing a template

- User names a song and wants lyrics visible -> lyric/caption edit; vocal
  starts win over the beat grid.
- User wants "fast / hype / phonk" or supplies action clips -> phonk or
  velocity edit; cut on kick/808 hits.
- User supplies screenshots, a desktop/setup, or a product -> rice/showcase
  edit; privacy-check every frame and alternate zoom direction.
- User supplies one trailer and wants a hero arc -> trailer hero edit;
  escalate origin -> power -> hero pose -> title card.
- Talking footage -> karaoke captions, one active word highlighted, word-timed.
- No clips at all -> motion-graphics fallback in the subject palette; still
  deliver rather than blocking on assets.

When torn between two templates, pick the one matching the audio the user
named (or the posting-safe default) and state the choice in one line.

## Revisions

Keep the cue sheet (clip, in, out, effect) and the beat grid with the project.
A revision ("swap shot 3", "drop hits too early", "less text") is then a cue
sheet edit plus re-render of affected segments, followed by the full QA gate
again - never ship a revision on the previous version's QA. Report what
changed and re-state the verified spec.

## Deliverable report

Every delivery states: file name, verified spec (resolution, fps, duration,
codecs), audio route (named song vs licensed vs generated) with the
posting-risk note when relevant, measured loudness/true peak, cut-sync
accuracy, clips rejected for privacy with reasons, QA results, and where the
cue sheet lives. No fake quality scores.

## Failure handling

- No usable clips: use the motion-graphics fallback in the subject palette instead of blocking on assets.
- A clip shows chats, contacts, or notifications: reject or crop it out before assembly.
- QA finds black frames, silence gaps, or wrong spec: fix and rerun the full QA gate; never ship a revision on the old QA.

## Verification checklist

- [ ] Beat grid set and cuts snapped to strong beats within tolerance.
- [ ] ffprobe spec verified: duration, resolution, fps, codecs.
- [ ] Contact sheet and frames checked for crop, text, safe zones, and privacy.
- [ ] Black-frame and silence scans run; loudness and true peak measured.
- [ ] Posting-risk note included when song or footage is copyrighted.

## Limitations

- Copyrighted song or footage can be muted, claimed, or struck when posted; rights are the user's responsibility.
- Helper scripts are stdlib plus ffmpeg; the optional graphics fallback needs Pillow installed separately.
- QA measures spec and sync, not retention. Watch the edit once before posting.

## Example

See [examples/example.md](examples/example.md) for a worked 28-second phonk
velocity edit for posting: exact user prompt, step-by-step run, sample
report, QA checklist, and common anti-patterns.
