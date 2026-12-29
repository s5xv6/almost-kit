# Example: A Phased Prompt for a Paid Coding Agent

> Illustrative example only. Usage percentages, reset times, file counts,
> and costs below are invented to show the shape of a good run. Verify real
> usage windows, reset rules, and offer terms from the vendor and the
> account itself; never size a run from a rumoured reset or a claimed
> multiplier.

## Scenario

A user pays for a coding agent with two usage windows: a short window
(example: 5 hours) and a weekly window. They want it to add a reporting
feature to their project, but a previous run with worker subagents burned
most of a short window and finished nothing. The project folder also
contains large media and old exports the agent does not need. The user asks
the assistant to write the prompt - not to build the feature itself - and to
say what the run should cost before they paste anything.

## Exact prompt the user gives the agent

```text
Write me a prompt for my paid coding agent to add a CSV export report to my
project at ~/projects/inventory-app. You write the prompt only, it does the
build. Last time workers ate my whole 5-hour limit, so keep it lean. Tell
me what it should cost in usage before I run it, and check how much usage
I have left first. The project folder has a big media/ folder it does not
need.
```

## Step-by-step expected run

1. **Choose the route first.** The user said "you write the prompt only," so
   deliver only the prompt - do not start the build or announce building.
   (If the task were a small edit the assistant could do directly at no
   paid usage, it would offer that instead.) Check current state first:
   confirm the feature does not already exist and the project is where the
   user said it is, so the prompt is not written against stale state.
2. **Check usage without spending any.** Use the local CLI or the already
   signed-in agent on the user's machine; confirm the check sends no model
   prompt. Report each window separately with reset times in the user's
   timezone, and any banked reset credits as their own line. Ask which
   window a reported percentage belongs to before treating it as headroom.
3. **Verify reset/offer claims before advising.** If a reset is rumoured or
   announced, check the vendor source: natural refresh, banked redeemable
   reset, and announced global reset behave differently. A banked reset
   redeemed while the weekly window is full can waste it; an announced
   "before <hour>" is a deadline, not a landing time. Never advise burning
   the remaining allowance on a rumour, and check what else shares the pool.
4. **Price the run before designing it.** Name expected cost in the user's
   terms for both windows (the short window is often the real bottleneck),
   sized from observed costs of past runs. Ask which model and effort level
   they actually selected; design for that, never explain a burn by a model
   they were not running.
5. **Scope inputs tightly.** Inventory inputs first (count files, sizes,
   media lengths) and write the inventory to a file. Include only the named
   input class; explicitly skip `media/` and old exports in the prompt. Cap
   samples when the set is large (example: top 20 files by size or the 10
   most recent modules) and state the cap.
6. **Write the detailed prompt first time.** Lean means lean usage, not a
   short prompt: context files to read, locked specs, quality rules, exact
   paths as they exist on the machine the agent runs on, output files,
   definition of done, phase stop, and explicit exclusions ("do not touch
   the billing module; do not edit the reusable template, only this app").
   Settle anything that would make the agent stop and ask (asset/likeness
   rules, naming, defaults) inside the prompt.
7. **Single agent, phased, checkpointed.** No worker subagents or fan-out
   unless the user explicitly approves after hearing the multiplied cost.
   Phase 1 stops for review so the user sees what it cost before authorizing
   the rest. Order checkpoint files early and often so a limit cutoff still
   leaves usable work; tell the agent to stop and summarize what is saved
   near a limit instead of starting another expensive pass.
8. **Inventory and verify the handover on the destination machine.** Skillset,
   work package, prompt, and assets each verified at the exact path the
   prompt names (list or hash), reported per artifact - syncing one does not
   sync the others, and a helper that only exists on the assistant's side is
   not an instruction the agent can follow.
9. **Hand over paste-ready.** Prompt directly in chat, with model/effort in
   one short note above it. No markdown download required to get the prompt;
   a file only when it is too long for chat or the user asks.
10. **After the run, verify before summarizing.** Output files exist and hold
    what was promised; lead with a plain summary of what changed and what is
    now possible, then the file list. Record what the run actually cost so
    the next prompt is sized from evidence. Write any continuation prompt
    from the checkpoint files that actually exist, scoped to only the
    missing part. If an input the assistant was meant to deliver is missing,
    own the gap in one line, deliver and verify it, give the exact recheck
    step - never make the user re-upload a package the assistant already holds.

## Sample deliverable / report (example numbers)

```text
Usage check (example figures, checked via local CLI, cost: nothing):
  Short window: 62% left, resets 18:40 your time.
  Weekly window: 38% left, resets Monday 09:00 your time.
  Banked resets: 1 (redeeming now would restart the weekly clock while
  weekly is still partly full, so hold it until the week is burned).

Expected cost of this prompt: roughly 15-25% of the short window and
5-8% of weekly, based on your last two single-agent runs of similar size.
Phase 1 alone should be about a third of that. No workers.

Run it at: <model the user selected>, medium effort. Paste-ready prompt:

---
You are working in ~/projects/inventory-app on this machine.
Read first: README.md, docs/reporting-spec.md, src/reports/ (12 files).
Skip entirely: media/, exports/, node_modules/. Do not touch src/billing/.
Do not edit the shared template package; this app only.

Goal: add a CSV export report per docs/reporting-spec.md.
Definition of done: export command runs on sample data, output matches the
spec's column order, existing tests pass, new test covers empty inventory.

Phase 1 only, then STOP: write PLAN.md with files you will change and any
spec ambiguity resolved with the default you chose. Checkpoint findings to
PLAN.md as you go. Do not start Phase 2 in this run.
If you near a usage limit, stop and summarize what is saved in PLAN.md.
Single agent: do not spawn workers or subagents.
---

Inputs verified on your machine: spec, sample data (example: 3 files),
and this prompt's paths all exist. Nothing needs uploading.
After Phase 1, send me PLAN.md plus the usage you see left; I will write
the Phase 2 prompt from that checkpoint, scoped to what remains.
```

## QA / verification checklist

- [ ] Route respected: prompt only when the user said prompt only; direct no-cost edit offered when the assistant can do it itself; current state checked before writing.
- [ ] Usage checked without sending a model prompt; both windows reported separately with reset times in the user's timezone; banked resets on their own line.
- [ ] Reset/offer claims verified at the vendor source; no burn advised on a rumour; shared-pool consumers considered.
- [ ] Run priced in both windows from observed past costs; model/effort confirmed with the user, not assumed.
- [ ] Inputs inventoried to a file (counts/sizes); only the named class included; exclusions and sample caps stated in the prompt.
- [ ] Prompt is detailed first time: context files, locked specs, exact on-machine paths, outputs, definition of done, exclusions, stop-and-ask points settled.
- [ ] Single agent by default; workers only on explicit approval after cost warning; phases with a stop after phase 1.
- [ ] Checkpoints ordered early/often; stop-and-summarize instruction near limits; continuation scoped from real checkpoint files.
- [ ] Every handover artifact verified on the destination machine at the exact named path, reported per artifact.
- [ ] Prompt paste-ready in chat with model/effort note; post-run outputs verified before summarizing; actual cost recorded.

## Common failure / anti-pattern

**The fan-out burn.** The assistant writes "explore the codebase and
implement the feature, use subagents to parallelize," the paid agent spawns
workers that each re-read the whole project (including the media folder),
the short window dies at 90% with no checkpoint files, and the user has
paid for heat instead of a feature. A close cousin: advising the user to
burn the rest of their allowance because a reset is "coming within the
hour," when the announcement said "before" that hour and rollout ran late.
The fix is pricing and scoping before designing: check usage for free,
price both windows, single agent, capped inputs with explicit skips,
phased stops, and checkpoints that survive a cutoff. Related anti-patterns:
a short vague prompt that makes the user ask for a longer one every time;
paths that exist only on the assistant's machine; claiming "synced" when
only one of four artifacts was copied; summarizing a run from the agent
merely stopping.
