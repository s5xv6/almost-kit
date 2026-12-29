# Template - product criticism council

Use when something exists (a page, a video, a listing, a feature, a name)
and the question is "what is wrong with this and what do we change first".
Record template value: `product-criticism`. Criticism without a ranked fix
list is entertainment; this template forces the fix list.

## Seats

- Chair: owns the criteria (who is this for, what should they do) and the
  ranked fix list.
- First-impression seat: reacts as a cold newcomer in the first ten
  seconds, before reading any explanation. Their confusion is data.
- Domain seat: knows the craft (design, copy, pricing, platform rules) and
  cites comparable examples that work.
- Dissenter: argues the product is fine, or that the proposed fixes cost
  more than the problem. Stops redesign-by-committee.

## Brief (copy, fill, send to the group)

```text
Artifact: <link, file, or exact text under review>
Audience: <who it is for, in one sentence>
Job: <the one action or understanding it must produce>
Constraints: <budget, time, brand rules, platform rules, things that
cannot change>
Known problems: <what the owner already suspects, so seats go deeper>
Rounds: <n>, deadline <time>, quorum <n seats>
Rules: every criticism names the exact element, the audience harm, and a
concrete fix with its cost. "Make it pop" is not a criticism. Praise must
also be specific, so working parts are not redesigned away.
Output: ranked fix list (impact vs cost), what to leave alone, and the one
change to make first.
```

## Rounds

1. Cold read: first-impression seat reacts before anyone explains intent.
   Intent-versus-reception gaps are the highest-value findings.
2. Critique: domain seat and dissenter argue element by element; each
   criticism becomes an objection against the claim "this element works".
3. Rank fixes: impact against cost, cheapest high-impact fix first.
   Fixes that need new evidence (a test, analytics) become actions with a
   revisit trigger instead of opinions.

## Evidence bar

- Comparable examples that demonstrably work beat taste claims; record
  them as evidence.
- Metrics (retention, clicks, conversion, replies) beat impressions when
  they exist; when they do not, say so and lower confidence.
- A criticism the owner cannot act on (no budget, platform forbids it) is
  recorded as a constraint, not a fix.

## Record mapping

The artifact's working assumptions are `for` claims; criticisms are
objections targeting them, severity by audience harm. The decision is the
ranked fix list as actions with owners. Unresolved disagreements hold
taste splits the council could not settle, with the test that would
settle them as `revisit_trigger`.

## Failure mode

Polite seats praise, one seat nitpicks fonts, nobody says the offer is
unclear. If the cold-read round produced no confusion, either the artifact
is genuinely clear or the seat was briefed with the intent first; rerun
the cold read properly.
