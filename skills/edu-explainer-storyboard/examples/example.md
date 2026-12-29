# Worked example - "How a vending machine rejects fake coins"

**Request:** "Storyboard a ~45-second educational short explaining how a
vending machine spots a fake coin. Audience: curious general viewers, no
physics background assumed."

**Deliverables:** this storyboard, the same beats as a machine-checkable
spec in [example.json](example.json), and a passing run of
`tools/storyboard_check.py` (command and output at the bottom).

## Angle chosen

The obvious angle - "the machine checks the coin's design" - is also the
wrong one, which makes it the perfect misconception to open against. The
real mechanism (a coin validator timing how a coin's metal mix interacts
with a magnet and sensors as it falls) is invisible in normal use, so every
mechanism beat is staged as a cutaway or slow-motion view: the storyboard
shows what the viewer can never see from outside the machine. One mechanism,
one question, no tangents into vending-machine history or payment apps.

## Beat table

| Beat | Role | Start | Duration | Narration | Visual | Audio |
|---|---|---|---|---|---|---|
| 1 | hook | 0s | 4s | Why does the machine reject a coin that looks perfect? | Close-up: a shiny coin drops into the slot, then clatters straight into the return cup. Freeze on the rejected coin. | Coin clink, slot whir, return-cup clatter. No music yet. |
| 2 | misconception | 4s | 5s | Most people think it reads the picture stamped on the coin's face. | The coin's face fills the frame; a magnifying graphic sweeps the portrait, then a red X crosses it out. | Soft whoosh on the sweep, dull thud on the X. |
| 3 | mechanism | 9s | 7s | Inside, your coin rolls down a ramp past magnets and sensors that time exactly how it falls. | Cutaway of the coin path: coin rolls down an inclined ramp past a magnet block and two sensor gates that flash as it crosses. | Rolling metal, two sensor blips timed to the flashes. |
| 4 | mechanism | 16s | 8s | Real coins have a precise mix of metals, so they slow down by a predictable amount in the magnetic field. | Slow motion: the coin visibly brakes passing the magnet; a speed readout settles inside a green band. | Pitch bends down as the coin slows; soft confirmation tone. |
| 5 | mechanism | 24s | 7s | A fake with the wrong metal falls too fast or too slow, so a gate diverts it. | A dull fake coin zips past the magnet, readout lands in a red band, a flap gate swings it into the reject chute. | Fast zip, quiet error buzz, flap clack, return-cup landing. |
| 6 | scale | 31s | 7s | It is judging weight, size, and metal about as fast as a blink, without seeing the design. | The whole test replays at full speed beside an eye-blink icon; both finish together, portrait blurred. | One blink-length whoosh; other sound drops out. |
| 7 | payoff-loop | 38s | 6s | So the machine never trusted how your coin looked. It trusted how it fell. | Return to the opening close-up, identical framing to beat 1, so the piece can loop. | Same return-cup clatter as the opening, then silence. |

## Why it is shaped this way

- **Hook (beat 1)** is a question the viewer has personally experienced -
  a rejected coin - shown happening, not described. The puzzle is visible
  before any explanation starts.
- **Misconception (beat 2)** names the wrong mental model out loud so the
  reveal has something to replace. Skipping this is the most common reason
  mechanism explainers feel like trivia instead of insight.
- **Mechanism in three beats (3–5):** path (where the coin goes), principle
  (metal mix changes fall speed), consequence (wrong speed, diverted). Each
  beat adds exactly one new idea, and each visual shows the thing the
  narration names at the moment it is named.
- **Scale comparison (beat 6)** converts an abstract spec ("fast electronic
  validation") into a body-scale reference (a blink). Numbers alone do not
  land; comparisons do.
- **Payoff + loop (beat 7)** restates the mechanism as one memorable
  sentence and returns to the opening shot, so a replay feels continuous
  rather than restarted.
- **Pace:** 107 narration words over 44 seconds ≈ 2.4 words/second -
  comfortable spoken pace with room for the sound effects to breathe.
  Every beat sits between 2.3 and 2.5 words/second, so no section rushes.

## Fact-check notes

- Coin validators do measure properties such as size, weight, and
  electromagnetic response as the coin passes sensors; eddy-current braking
  from a magnet is a real part of how metal composition affects the coin's
  transit. The storyboard simplifies (one ramp, one magnet, one gate) but
  does not invent a step: nothing shown contradicts how validators work.
- "About as fast as a blink" is deliberately approximate - validation
  happens during the coin's short fall, on the same order of time as a
  blink. The wording avoids a precise millisecond claim that would vary by
  machine model.

## Verification

```bash
python3 ../tools/storyboard_check.py example.json
python3 ../tools/storyboard_check.py example.md
```

Both print the beat/duration/pace summary and `PASS` (7 beats, 44s,
≈2.43 words/s, hook present in beat 1, start times cumulative). If a future
edit breaks the pace or drops the hook, the checker fails with the specific
beat and number instead of a vague warning.
