# Template - research council

Use when the question is "what is true, what exists, and what are our
options" before any commitment: market or tool surveys, income options,
technology scouting, claim checking. Record template value: `research`.

## Seats

- Chair: owns the brief, the deadline, and the synthesis. Argues too if
  only two seats are live.
- Researcher(s): gather evidence; every factual claim needs a source a
  human could open.
- Dissenter: attacks demand, pricing, and feasibility claims; asks "who
  pays, and what proves it" for every money option.
- Verifier (can be the chair): re-checks the load-bearing claims
  independently before the synthesis. Claimed is not verified.

## Brief (copy, fill, send to the group)

```text
Question: <one question>
Constraints: <budget, time, payout routes, country limits, usage that must
not be burned, anything else that kills options>
Already tried / already decided: <list, so the council does not re-pick
settled conclusions>
Arsenal: <tools, accounts, audiences, skills, hardware the user already has>
Rounds: <n>, deadline <time>, quorum <n seats>
Rules: argue in the group, not blind DMs. Every option needs evidence, not
vibes. Money options need a named payer, deliverable, price, demand
evidence, relative odds, and the cheapest test that proves or kills it.
No guaranteed-income language.
Output: ranked options with odds and first test, objections that survived,
and the one decision the user owns.
```

## Rounds

1. Positions: each seat posts options with evidence links or measurements.
2. Challenge: dissenter attacks the strongest claims first; seats answer in
   the group so objections collide.
3. Revise and rank: survivors re-ranked with odds, cost, and cheapest test.
   Options with no payer or no evidence are dropped, not parked.

## Evidence bar

- A price, limit, or capability claim needs a current source (official docs
  or a live check), recorded as an evidence entry with `verified` set only
  after an independent check.
- Demand claims need behaviour evidence (sales, waitlists, repeated
  requests), not "people would probably pay".
- Confidence is recorded per claim; a confident claim with empty
  `evidence_ids` is a red flag the synthesis must name.

## Record mapping

Claims are the options and factual assertions; objections carry the
dissenter's attacks with severity; unresolved disagreements hold options
the evidence could not separate, with a `revisit_trigger` naming the test
that would. The decision names the test to run first, or states plainly
that nothing met the bar.

## Failure mode

Three similar lists pasted together, ranked by enthusiasm, with the
already-tried option back on top. If the brief lacked constraints and the
already-tried list, that is a brief failure, not a council failure; fix the
brief and rerun.
