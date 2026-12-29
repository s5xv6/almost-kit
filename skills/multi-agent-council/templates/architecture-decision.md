# Template - architecture decision council

Use when choosing between designs that are expensive to reverse: data
model, service boundaries, build-vs-buy, framework, hosting, migration
path. Record template value: `architecture`. The output is an architecture
decision record, not a vibe.

## Seats

- Chair: owns the decision criteria and writes the record.
- Proposer per option (one seat can propose several, but each option gets
  its own claim so objections can target it precisely).
- Dissenter: argues for the boring option, the status quo, and the
  smallest reversible step. Their job is to price reversibility.
- Operator: speaks for whoever runs this at 3am - deploys, backups,
  observability, failure modes, cost at real scale.

## Brief (copy, fill, send to the group)

```text
Decision: <one sentence>
Context: <system, scale, team, deadlines, what already exists>
Constraints: <budget, hosting, languages, compliance, usage limits>
Options already ruled out and why: <list>
Criteria, in priority order: <e.g. reversibility, operating cost, latency,
time to first version>
Rounds: <n>, deadline <time>, quorum <n seats>
Rules: every option states its failure modes, its migration path in and
out, and what it costs to operate, not only to build. Estimates carry a
confidence value. No option wins by adjective.
Output: one decision, the claims it rests on, surviving objections, and
the trigger that would make us revisit.
```

## Rounds

1. Options: each proposal as a claim with evidence (docs, benchmarks,
   prior incidents, prototypes). Spikes beat speculation; a one-hour spike
   recorded as evidence outweighs a confident guess.
2. Challenge: dissenter and operator attack failure modes, lock-in, and
   hidden operating cost. Blocking objections must be answered or accepted
   in the record, not talked past.
3. Decide: chair ranks against the stated criteria only. New criteria
   introduced in round 3 restart the ranking in the same reply.

## Evidence bar

- Load, latency, and cost claims need numbers with a source or a spike.
- "Scales fine" without a scale target is not a claim, it is a hope; send
  it back.
- Reversibility is stated concretely: what data moves, what breaks, how
  long the exit takes.

## Record mapping

Each option is a `proposal` claim; criteria live in `constraints`;
objections carry severity, with `blocking` reserved for options that
violate a hard constraint. Unresolved disagreements hold the trade-offs
the decision knowingly accepts, each with a `revisit_trigger` (a metric,
a date, a scale threshold). The decision's `review_trigger` is mandatory
in spirit: architecture decisions expire.

## Failure mode

The council debates features while nobody prices operations or exit cost,
and the record reads "chose X because modern". If the rationale cannot
name the criteria and the claims it rests on, the decision is not ready.
