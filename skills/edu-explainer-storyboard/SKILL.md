---
name: edu-explainer-storyboard
description: Storyboard a short educational mechanism explainer - hook question, named misconception, mechanism revealed in beats, scale comparison, payoff with a loop-friendly ending - as a timed beat table (timing, narration words, visual, audio) plus a machine-checkable JSON spec and a stdlib validator for duration, narration pace, beat count, and hook placement. Use when the user asks to plan, script, or storyboard a how-it-works short, an educational video, or an explainer segment.
---

# Educational Explainer Storyboard

Turn "how does X actually work?" into a production-ready beat table: every
beat has a role, a start time, a duration, exact narration words, a visual
that shows what the words name, and an audio note. The same beats are kept
as JSON so a checker can verify duration, speaking pace, and structure
before anyone records a voice or builds a visual.

Worked example: [examples/example.md](examples/example.md) with its spec in
[examples/example.json](examples/example.json). Blank starting points:
[templates/storyboard.template.md](templates/storyboard.template.md) and
[templates/storyboard.template.json](templates/storyboard.template.json).
Validator: `tools/storyboard_check.py` (Python 3, standard library only).

## When to use / when not to

- Use when: planning a how-it-works short, a mechanism/process explainer, a
  science or engineering segment, or reviewing an existing explainer script
  for pace and structure.
- Don't use when: the piece is a narrative story, review, tutorial with
  hands-on steps, or long-form documentary - those need different structures
  (this one is optimized for a single mechanism in roughly 20-90 seconds).

## One-command usage

```bash
# Install this skill into your agent:
npx skills add s5xv6/almost-kit --skill edu-explainer-storyboard

# Validate a storyboard (JSON spec or Markdown beat table):
python3 skills/edu-explainer-storyboard/tools/storyboard_check.py storyboard.json
```

Then ask the agent for the outcome, e.g. "storyboard a 45-second explainer
on how a thermostat knows the room is cold".

## Inputs

- Topic/mechanism, target duration (default ~45s), audience and what they
  already know, format (vertical/horizontal) if visuals depend on it.
- Outputs: a timed beat table, its JSON spec twin, fact-check notes, and the checker output. Requirements/prerequisites: Python 3 for the validator; no other tooling.
- Any facts the user supplies are treated as claims to verify, not gospel;
  flag anything you could not confirm in the fact-check notes.

## The structure (generic craft, in order)

1. **Hook question.** Open on a puzzle the viewer can picture immediately -
   ideally something they have personally seen happen - shown on screen, not
   described. A question in the first beat outperforms a statement because
   it gives the rest of the piece a debt to repay. No throat-clearing, no
   "today we will learn".
2. **Misconception.** Name the wrong mental model most viewers hold, out
   loud, and visibly retire it. The reveal needs something to replace;
   without this beat the mechanism lands as trivia instead of insight.
3. **Reveal the mechanism in beats.** Split the mechanism into 2-4 beats,
   one new idea each, in causal order: where things go, the principle that
   makes it work, what changes when the input is wrong. Prefer cutaway,
   slow-motion, or diagram visuals for anything invisible in normal use.
   The visual must show the thing the narration names, at the moment it is
   named - narration describing an off-screen process is a storyboard bug.
4. **Scale comparison.** Convert the key number or spec into a body-scale
   or everyday reference (a blink, a door slam, a football field). Numbers
   alone do not land; comparisons do. Keep the comparison honest -
   approximate wording ("about as fast as...") beats a precise-sounding
   figure that varies by model or conditions.
5. **Payoff, loop-friendly ending.** Restate the mechanism as one memorable
   sentence, and return visually to the opening framing. A replay then
   feels continuous instead of restarted, and the final line answers the
   hook question in the hook's own terms.

## Timing and pace rules

- Budget narration at **2.2-2.7 words/second** (comfortable spoken pace
  with room for sound effects). Above ~3.2 wps is unintelligible; below
  ~1.6 usually means dead air or missing content.
- One beat = one idea = roughly 4-8 seconds. If a beat needs more, split
  it; if it needs less, it is probably a transition, not a beat.
- Total beats: 4-12. Fewer cannot carry hook -> misconception -> mechanism ->
  payoff; more usually means two mechanisms are fighting - pick one.
- Write narration to be spoken: short sentences, concrete nouns, no
  subordinate-clause pileups. Read it aloud (or simulate honestly) before
  locking timings.

## JSON spec

The Markdown table is for humans; the JSON twin is for the checker. Keep
both in sync - generate one from the other, never edit both by hand.

```json
{
  "title": "How a vending machine rejects fake coins",
  "target_duration_s": 45,
  "beats": [
    {"role": "hook", "start_s": 0, "duration_s": 4,
     "narration": "Why does the machine reject a coin that looks perfect?",
     "visual": "Coin drops in, clatters into the return cup.",
     "audio": "Coin clink, return-cup clatter."}
  ]
}
```

Roles: `hook`, `misconception`, `mechanism`, `scale`, `payoff-loop`
(extra `mechanism` beats are normal). `start_s` is the cumulative sum of
previous durations; the checker verifies it.

## Workflow

1. **One-sentence mechanism.** Write the whole explanation in one sentence.
   If it is fuzzy, research until it is not - storyboarding around a fuzzy
   mechanism produces confident-sounding nonsense.
2. **Fact-check before beats.** List every factual claim the piece will
   make, its source or uncertainty, and any deliberate simplifications.
   Simplification is fine; invented steps are not.
3. **Draft beats from the template**, hook first, payoff second (so the
   ending is promised by the opening), mechanism beats in between.
4. **Time it.** Count words per beat, set durations from the pace rule,
   fill start times cumulatively.
5. **Run the checker** on the JSON (and the Markdown table if that is the
   deliverable). Fix failures by rewriting beats, not by loosening limits -
   unless the format genuinely differs, in which case pass explicit flags
   (`--max-duration`, `--max-wps`, ...) and say why.
6. **Deliver** the beat table, the JSON spec, fact-check notes, and the
   checker output. State anything unverified plainly.

## QA gates

- [ ] `storyboard_check.py` passes on the delivered spec/table (paste the
      summary line: beats, duration, words, words/second).
- [ ] First beat is a hook (question or curiosity opener) and the final
      beat answers it; opening and closing visuals rhyme for looping.
- [ ] Misconception beat present, or its absence is a deliberate, stated
      choice (e.g. audience already knows the wrong model is wrong).
- [ ] Every mechanism beat's visual shows what its narration names, when
      it names it; no essential information lives only in audio (muted
      viewers and captions must still work).
- [ ] Every factual claim appears in the fact-check notes with a source,
      an uncertainty flag, or a marked simplification.
- [ ] Narration read aloud at natural pace without rushing any beat.

Never claim a gate passed that you did not run; if a claim could not be
verified, it stays flagged in the notes rather than being quietly dropped
or quietly asserted.

## Failure handling

- The mechanism cannot be stated in one sentence: research first; do not storyboard around a fuzzy mechanism.
- The checker fails: rewrite beats to fix pace or structure; loosen a limit only with an explicit flag and a stated reason.
- A factual claim cannot be verified: keep it flagged in the fact-check notes or cut it; never assert it quietly.
- Markdown table and JSON spec disagree: regenerate one from the other and rerun the checker.

## Limitations

- The checker verifies duration, pace, beat count, and hook placement. It cannot verify that the explanation is correct or interesting.
- Optimized for one mechanism in roughly 20-90 seconds; narrative, review, and hands-on tutorial formats need different structures.
- A scale comparison is approximate by design; keep the wording honest instead of precise-sounding.

## Agent compatibility

Plain Markdown + JSON + a stdlib Python checker. Install discovery was
verified via the Agent Skills standard route (`npx skills add`); the
workflow was not separately end-to-end tested inside each agent below.
The checker is tested in CI on Ubuntu (Python 3.12) and locally:

- **Claude Code / Codex / Gemini CLI / OpenCode:** install with
  `npx skills add s5xv6/almost-kit --skill edu-explainer-storyboard`, or copy
  this folder into the agent's skills directory; the agent follows this
  file and runs the checker itself.
- **Cursor / Copilot:** install via the same standard route if your
  version supports it, otherwise reference this `SKILL.md` from your rules
  or instructions file, or paste the structure + pace rules into the chat;
  the templates are the starting documents either way. This fallback route
  is untested.
- No agent-specific APIs are used; the checker runs on any Python 3.8+.

## Example

See [examples/example.md](examples/example.md) for a full worked storyboard
(how a vending machine rejects fake coins), including why each beat is
shaped the way it is and the checker output that proves the pace.
