# Example: benchmarking a replacement narration voice

> All voice names, IDs, numbers, and services below are invented for
> illustration. Never copy an ID from an example; retrieve real IDs from the
> service itself.

## Scenario

A short-form creator's current cloned narration voice "cracks" on longer
scripts. They want to benchmark two replacement cloning models against the
current voice before switching, using a reference clip they recorded
themselves. The narration is for commercially published videos, so licensing
and provenance matter as much as sound.

## Exact prompt the user gives the agent

```text
My current narration voice cracks on anything over ~30 seconds. Benchmark two
replacement cloning models against it using my reference clip
(voice/ref.wav + ref.txt, I recorded it myself). Same script at 30s and 60s
for every voice. Blind set if you can — I'll score before you tell me which
is which. This is for published, monetized videos, so flag any licensing
problem before you generate anything.
```

## Step-by-step expected run

1. **Provenance + rights first.** Confirm the reference is the user's own
   recording (ask; do not assume). Record in `voice/registry.md`: source
   (self-recorded), date, intended use (commercial publication), and each
   candidate model's license for cloned-voice commercial output — verified,
   unverified, or refused, per model. If a model's weights are
   non-commercial-only, it is dropped or flagged *before* any generation.
2. **Validate the reference.** Measure `ref.wav`: example 18.4s, peak -3.1 dB,
   mean -19.8 dB, 0.2s leading silence, no clipping. Check `ref.txt` matches
   the spoken words word-for-word (transcribe and diff). Reject/re-record if
   near-silent, clipped, or mismatched.
3. **Preflight access.** One tiny synthesis (one short sentence) per model/
   account before building anything around it. Separate failure types:
   expired authorization vs exhausted quota vs plan lock — each has a
   different fix and a different person who must tap something.
4. **Freeze the test matrix.** Example: 3 voices (current baseline + Model A
   + Model B) x 2 durations (30s, 60s) x 1 identical script = 6 clips.
   Estimate compute in plain words ("about 25 minutes on this GPU, Model B
   is the slow one") and get the user's go-ahead. Warn if sign-in/consent
   taps will be needed mid-run.
5. **Generate at matched loudness.** Same script, same target loudness
   (-16 LUFS per clip for fair comparison), same sentence-gap setting.
   Report progress as each candidate finishes; never make the user poll.
   If the user cuts a candidate mid-run, confirm exactly which clips are
   dropped, running, and remaining.
6. **Transcribe before delivery.** Run ASR on all 6 clips and diff against the
   script. Example finding: Model A 60s clip repeats the reference's last
   line at 0:47 — flag it as a defect of that sample, not a clean contender.
   Score voice identity and glitches separately.
7. **Blind delivery.** Files renamed `clip-1.wav` … `clip-6.wav` in the folder
   the user opens; the key (`blind-key.md`) kept elsewhere. One script, one
   duration per comparison round so conditions are not confounded. Count
   clips against the frozen matrix in the delivery message and name anything
   missing or blocked.
8. **Reveal + decide.** Reveal only after the user (and any voters they are
   waiting on) has scored, unless they call it early. Aggregate with a stated
   rule, keeping the user's scores separate from friends' scores. No switch
   until the user has heard the set and chosen.
9. **Verify the winner as a kit.** If the chosen model supports a saved
   embedding, claim "saved" only when the embedding file exists where the
   next run loads it *and* a fresh run has loaded it. Otherwise state plainly
   that each run re-extracts from `ref.wav`, and keep that file unchanged.
10. **Final-mix verification.** On the first real narration, measure sentence
    gaps and narration-vs-effects level difference in the finished mix, not
    just in synthesis settings; mastering can remove pauses.

## Sample deliverable / report

```text
Blind benchmark ready: 6 of 6 clips (3 voices x 30s/60s, same script,
matched -16 LUFS). Key is held back until you score.

Pre-delivery checks (defects flagged, identities hidden):
- clip-2 (60s): repeats a reference line at 0:47 — glitch, judge identity
  and glitch separately
- clip-5 (60s): two pauses > 1.2s mid-sentence
- All other clips transcribe clean against the script

Licensing (checked before generating):
- Current voice + Model A: commercial cloned-voice output verified
- Model B: weights are non-commercial — included for sound comparison only,
  cannot be used for published videos unless terms change

Reference: ref.wav 18.4s, peak -3.1 dB, transcript verified word-for-word.
Registry updated in voice/registry.md.

Score 1-5 for identity + stability at 60s, then I'll reveal the key.
Generation took 23 min total; Model B was ~3x slower per clip.
```

After scoring, the reveal report names each clip, the user's ranking, the
chosen voice, whether an embedding kit persists (with the fresh-load test
result), and the canonical audio values (gap length, effects level) updated
in every copy.

## QA / verification checklist

- [ ] Reference origin asked and recorded; registry names source, voice ID
      (retrieved exactly, never reconstructed), plan, and verified use.
- [ ] Commercial/cloning rights verified per model *before* generation;
      unverified voices stopped, with clean alternatives offered.
- [ ] Reference measured (duration, peak/mean level, edge silence) and
      transcript verified word-for-word.
- [ ] Tiny-synthesis preflight passed per account/model; blockers named by
      type (auth vs quota vs plan lock) with whose tap fixes them.
- [ ] Matrix frozen before rendering; baseline included; 60s stability
      judged, not just the 30s sample.
- [ ] Same script, matched loudness; every clip transcribed and defects
      flagged before the user hears them.
- [ ] Blind key outside the delivery folder; reveal only after scoring;
      user's scores kept separate from other voters'.
- [ ] Clip count in the message matches the matrix; missing/blocked named.
- [ ] "Saved kit" claimed only after the embedding file exists and a fresh
      run loads it; reference / kit / output named distinctly.
- [ ] Finished mix measured: sentence gaps and narration/effects difference
      reported as actual numbers.

## Common failures / anti-patterns

- **Presenting locked catalog voices as a cast**: a voice can be visible with
  a copyable ID and still be premium-locked on the user's plan. Verify the
  plan gate in the account; offer a usable fallback instead.
- **Guessing or reconstructing a voice ID**, or sending a category-page link
  plus "the 4th one" — positions shift and the user cannot tell which voice
  an ID belongs to. One line per voice: name, ID, audition link.
- **Cloning first, checking rights later**, or renaming/re-encoding reference
  audio to obscure its origin. Provenance travels with the audio; a new hash
  changes nothing.
- **Feeding synthesis a silent/clipped/mismatched reference** and shipping the
  invented voice it produces as a "clone."
- **Calling a separated stem "voice-only"** without checking its loudest
  sections for music/effects bleed.
- **Confounded blind sets**: different scripts/durations per voice, key in the
  same folder, friends' scores merged with the user's — a winner nobody chose.
- **Partial delivery called complete**: 4 of 6 clips sent as "the set," so
  the user audits instead of judging.
- **Claiming the kit is saved** from a log line or in-memory extraction, then
  discovering next session that nothing persisted.
- **Trusting config values instead of measuring the final mix**, where
  mastering quietly removed the sentence gaps.
- **Going silent during a long benchmark** so the user polls for status, or
  finishing the original matrix after the user cut scope mid-run.
