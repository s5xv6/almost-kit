# Template - final decision council

Use when options are already known and someone must commit: naming,
pricing, launch go / no-go, which test runs first, whether to kill a
project. Record template value: `final-decision`. This template is short
on purpose; its job is a decision with a paper trail, not more research.

## Seats

- Chair: states the options and criteria, then argues a position like
  everyone else. With two seats live, chairing without arguing produces
  one opinion and a verdict, not a debate.
- Advocate per leading option: makes the strongest honest case, including
  its costs.
- Dissenter: attacks the leading option and defends the option nobody
  wants to pick, including "do nothing" and "delay".
- Absent seats are listed as absent in the record. The debate proceeds
  degraded rather than blocking, and nobody summarizes the absent seat's
  silence as a position.

## Brief (copy, fill, send to the group)

```text
Decision: <one sentence, with the deadline>
Options: <the real shortlist, including do-nothing if it is real>
Criteria, in priority order: <what "best" means here>
Constraints: <budget, time, irreversible costs, who owns the final call>
Evidence already gathered: <links or summaries; new research only if a
blocking objection needs it>
Rounds: <n, usually 2>, deadline <time>, quorum <n seats>
Rules: attack the leading option first. A losing idea may be repaired into
a hybrid instead of dropped; say what the repair keeps and what it costs.
Output: one decision, rationale, surviving objections, unresolved
disagreements with revisit triggers, and dated actions.
```

## Rounds

1. Cases: each advocate states their option as a proposal claim with
   evidence and confidence. Dissenter files objections against the leader.
2. Repair and decide: hybrids and mitigations are proposed, blocking
   objections are answered or accepted, then the owner decides. A tie is
   broken by the stated criteria, not by volume.

## Evidence bar

- The decision rests on named claims (`based_on_claim_ids`); a decision
  resting on no claims is a coin flip with minutes taken.
- Blocking objections need evidence to be dismissed; "we will handle it
  later" converts them into unresolved disagreements with a trigger.
- Confidence values are recorded so the review can tell a close call from
  a confident one.

## Record mapping

Options are `proposal` claims, attacks are objections, and the hybrid, if
one emerges, is its own claim so the record shows what was repaired. The
decision summary states the call in one sentence; the rationale names the
criteria and the objection that mattered most. Actions carry owners and
due dates; `review_trigger` says when this decision gets revisited.

## Failure mode

The council reopens research, the deadline slides, and the record ends
`inconclusive` with no owner. If evidence is genuinely missing, decide
what test buys it, by when, and what happens by default; that is still a
decision, and it goes in the record as one.

Worked example: [../examples/operation-100-stars-naming.json](../examples/operation-100-stars-naming.json)
and its generated report,
[../examples/operation-100-stars-naming-report.md](../examples/operation-100-stars-naming-report.md).
