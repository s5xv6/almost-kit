# Storyboard — TITLE (one question, one mechanism)

- **Audience:** who this is for, and what they already know.
- **Target duration:** e.g. 45s. **Format:** e.g. vertical short / horizontal.
- **The question:** the single question the piece answers, in viewer words.
- **The misconception:** what most viewers wrongly believe before watching.
- **The mechanism in one sentence:** if this sentence is fuzzy, the
  storyboard is not ready — sharpen it before writing beats.
- **Fact-check notes:** sources/uncertainties for every factual claim below;
  mark simplifications explicitly so nobody "fixes" them into errors later.

## Beat table

Keep narration near 2.2–2.7 words/second per beat. One new idea per beat.
The visual must show the thing the narration names, at the moment it is
named. Roles: hook, misconception, mechanism, scale, payoff-loop.

| Beat | Role | Start | Duration | Narration | Visual | Audio |
|---|---|---|---|---|---|---|
| 1 | hook | 0s | 4s | A question or surprising sight the viewer can picture immediately, before any explanation begins? | The puzzle happening on screen, not described. | Diegetic sound first; music can wait. |
| 2 | misconception | 4s | 5s | Most people think the obvious-but-wrong explanation. | Show the wrong model, then visibly retire it. | A sound cue that marks "wrong". |
| 3 | mechanism | 9s | 7s | Inside, the first step of the real mechanism, in plain words, shown step by step. | Cutaway / slow motion / diagram of step one. | Sound tied to the moving part. |
| 4 | mechanism | 16s | 8s | The principle that makes step one work, one idea only. | The principle made visible (highlight, readout, overlay). | Emphasis cue on the key moment. |
| 5 | mechanism | 24s | 7s | What changes when the input is wrong, and the consequence. | Contrast case: wrong input, visibly different outcome. | Contrast cue, quieter than the payoff. |
| 6 | scale | 31s | 7s | A body-scale or everyday comparison for the key number. | Side-by-side comparison finishing together. | Brief drop-out so the comparison lands. |
| 7 | payoff-loop | 38s | 6s | One memorable sentence that restates the whole mechanism in plain everyday language. | Return to the opening framing so a replay loops. | Opening sound returns, then a beat of silence. |

## Checks before production

- [ ] Run the checker on this file (or its JSON twin) and fix every failure:
      `python3 tools/storyboard_check.py storyboard.md`
- [ ] Read the narration aloud at natural pace; any beat you rush or pad
      needs a rewrite, not a faster voice.
- [ ] Every factual claim traced to the fact-check notes above.
- [ ] Captions planned for muted viewing; no essential information exists
      only in the audio column.
- [ ] First frame works as a still: a viewer landing mid-scroll can tell
      what the puzzle is.
