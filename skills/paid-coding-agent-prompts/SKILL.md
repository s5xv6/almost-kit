---
name: paid-coding-agent-prompts
description: Write and run prompts for the user's paid coding agent, sized to their usage limits, and check usage, banked and announced resets and free offers without burning the budget.
---

# Paid Coding Agent Prompts

Write prompts for a paid coding agent that respect the user's usage limits, and check usage and resets without spending either. Done means a paste-ready prompt with a priced scope, a phase stop, and checkpoints that survive a limit cutoff.

## Inputs and outputs

- Inputs: the task, exact input paths on the machine the agent runs on, model and effort selected, and current usage per window.
- Outputs: a paste-ready prompt, expected usage per window, and after the run a verified report of what was delivered and what it cost.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Choose the route before writing a prompt

- Do the work yourself when you can do it directly at no paid usage, such as a small edit to a skill, config or document you already have access to. A prompt for the paid agent is for work only that agent can run, or work the user explicitly wants it to run.

- Check the current state before preparing a prompt or a fix. The artifact may already be posted, scheduled, finished or fixed by the user, and a prompt written against a stale state wastes usage and their time.

- State the scope boundary in the prompt itself, including what not to touch. Separate changing a reusable skillset or template for future work from editing the current artifact, and name the excluded one explicitly. When shorthand such as first prompt could mean either the upgrade run or the first artifact made with it, follow the subject just discussed and label the prompt with that target, so the user does not have to correct the aim before pasting it.

- When the user says the other agent builds it and asks only for a prompt, deliver only the prompt. Do not start the build yourself or announce that you are building, since that ambiguity costs a correction round before the prompt even exists.

## Check usage and free offers without spending either

- Check usage through the local command line or the already signed-in agent on the user's machine before opening a browser or sending a login card. A usage check must not send a model prompt, so confirm the check itself burns nothing, then report each window separately with its reset time in the user's timezone and any banked reset credits as their own line.

- Never advise burning the remaining allowance on a rumoured reset. Verify whether the source is the vendor or someone with a track record, and ask what else shares the same pool, such as a chat mode the user still needs, before suggesting they spend what is left.

- Search the vendor help page before answering how a reset works instead of guessing from the natural cycle. Name which kind it is, since a natural refresh, a banked redeemable reset and an announced global reset behave differently. For a banked reset, check whether redeeming restarts the weekly clock, what allowance level and expiry make redemption eligible, and whether redeeming while the weekly window is full wastes it on the short window alone.

- Treat an announced reset time as a deadline, not a landing time. Wording such as before a stated hour means the latest promised moment in that timezone, and rollout can run late or in waves. Convert it, say plainly that it has not landed until the account or local usage check shows it, and do not tell the user it will arrive within the hour or plan a burn around the announcement alone. After a global reset, verify whether the natural reset date moved instead of assuming it stayed or shifted.

- Verify a free month or free credits offer before urging the user to claim it. Read whose quota the work draws on, who is eligible, the redeem deadline and what connecting their account grants, because a free interface running on their own paid quota is not free usage. Present other offers only with terms checked the same way, and label anything unverified as unverified.

## Price the run before designing it

- Treat the user's paid agent usage as their money. Name the expected cost in their terms, such as a share of a short-window limit or a weekly limit, before they run a prompt you wrote. When both windows exist, price both, since the short window is often the real bottleneck even when the weekly share looks small.

- Ask which model and effort level they actually selected, and design for that. Never explain a usage burn by a model they were not running, and do not assume the effort level from the last run.

- Ask which usage window a reported percentage belongs to before treating it as a reset or proposing work that spends it. A short window back at 100 percent says nothing about the weekly window, which can still be nearly exhausted.

- Verify vendor claims about usage allowances, multipliers and how long they last from a current source before repeating them as fact. Say what is unverified, and size the run from observed costs of past runs rather than from a claimed multiplier.

- Keep the run single agent by default, with no worker subagents or orchestrator fan-out. Add workers only when the user explicitly approves them after hearing the extra usage they multiply.

- Split large work into phases with a stop after the first phase. Let the user see what phase one cost before authorizing the rest.

## Scope the inputs tightly

- Inventory the inputs before the deep pass, and write that inventory to a file first. Count files, sizes and media lengths so the scope is a number, not a hope.

- Include only the input class the user named. Leave out long-form media, full histories and unrelated folders unless they asked for them, and say in the prompt what to skip.

- Cap the sample when the full set is large, such as the top items by the metric the user cares about, and state the cap in the prompt. A faster shallower pass the user can rerun beats a deep pass that dies at the limit.

- Give exact paths, output files and a definition of done. Leave no instruction that invites the agent to explore beyond the named folders.

- Write the detailed version first time for build and creative work. Lean means lean usage, not a short prompt, so include the context files to read, locked specs, story or design beats, quality rules, phase stop and definition of done in the first draft instead of making the user ask for a longer prompt on every episode.

- State where the other agent actually runs and give paths as they exist on that machine. A helper script, wrapper or folder that only exists on your side is not an instruction the agent can follow, and sending the agent over SSH to a machine it is already on wastes a blocked checkpoint. When a reference lives only on your side, sync it to the agent's machine or embed the needed summary in the prompt, and verify each named path from the agent's seat before handover.

- Settle recognizable franchise characters inside the prompt before the agent stops to ask. When the user wants similar characters, say original parody designs with similar silhouettes and colors, no exact logos, faces or supplied assets needed, and include reference image links up front. A prompt that names a franchise cast with no likeness rule invites an asset request and a stalled phase.

## Make the run survive its limit

- Order the prompt to checkpoint early and often, writing findings to named files as it goes rather than holding everything for a final report. A run cut off by a limit should still leave usable work.

- Tell the agent to stop and summarize what is saved when it nears a limit or finishes a phase, instead of starting another expensive pass.

- Write the continuation prompt from the checkpoint files that actually exist. Read them first, name what is already done, and scope the next prompt to only the missing part.

- Report progress at the cadence the user set, from observed output such as files written or items finished. Do not make them poll for status, and do not claim completion from the agent merely stopping.

## Hand it over cleanly

- Inventory every input the other agent needs on the machine it actually runs on, including the skillset, the work package, the prompt and any assets. Syncing one of them does not sync the others, and a package left only in your workspace blocks the run at its first checkpoint.

- Verify each artifact on the destination itself, by listing or hashing it at the exact path the prompt names, before telling the user to run anything or reporting the handover as synced. Report the state per artifact, naming anything not yet copied, instead of one blanket synced claim.

- Present the prompt ready to paste directly in chat, with the model and effort to run it at in one short note above it. Do not make the user download a markdown file to get a prompt they asked for, and use a file only when the prompt is too long for chat or the user asks for one.

- When the user asks you to run it for them, run exactly the scoped version and watch the checkpoint files. Stop and report if usage or scope runs past what was agreed.

- After a run, verify the output files exist and hold what was promised before summarizing them. Name what the run cost when the user reports it, so the next prompt is sized from evidence.

- Lead the handover report with a plain summary of what changed and what is now possible, then the file list. A list of edited files alone leaves the user asking what you actually did.

- When the other agent reports a missing input you were meant to deliver, own the gap in one line, deliver and verify it on that machine, and give the exact recheck step. Never make the user re-upload a package you already hold.

## Run a fair comparison against your own attempt

- When the user wants to compare the paid agent's output with yours on the same task and asks for the prompt first, send it before starting your own attempt.

- Prepare the shared inputs yourself first, such as downloading source media at the requested quality, and name those exact files in the prompt so both sides work from identical material. A comparison where each side found different inputs measures the inputs, not the work.

- Leave input-finding to the paid agent only when the user explicitly wants that tested, and say so in the prompt. Otherwise the shared-input rule stands.

- Score the comparison honestly, including auditing your own output for flaws before the user finds them. Absorb the winning side's techniques into the relevant skillset so the next run starts from them.

## Alternatives for better results

- When a paid run still goes ahead, do the cheap preparation yourself, such as sorting, transcribing or summarizing inputs, so the paid agent spends its budget only on the judgment the user is paying for.

- Offer a lean version beside the detailed default only when the usage tradeoff is real, with expected usage for each, and let the user pick before anything runs.

- Keep a run ledger: date, model and effort, prompt scope, usage before and after per window, and what was actually delivered. Two or three ledger entries size future prompts from evidence better than any vendor multiplier claim.

- Prepare a fallback prompt for the limit cutoff before the run starts, scoped to reading the checkpoint files and finishing only the smallest shippable slice. Writing it mid-cutoff, under time pressure, is how scope quietly doubles.

## Failure handling

- Usage runs past the agreed scope mid-run: stop, summarize what is checkpointed, and scope a continuation from the files that exist.
- The agent reports a missing input: own the gap, deliver and verify it on that machine, and give the exact recheck step.
- A rumoured reset or free offer cannot be verified: label it unverified and do not plan a burn around it.

## Verification checklist

- [ ] Current state checked before writing, so the prompt is not aimed at finished work.
- [ ] Usage checked without sending a model prompt; each window and reset reported separately.
- [ ] Scope, exclusions, phase stop, and definition of done written into the prompt itself.
- [ ] Every named path verified on the destination machine before handover.
- [ ] Output files verified after the run; actual cost recorded for the next sizing.

## Limitations

- This skill sizes prompts; it does not grant usage, resets, or free offers.
- Vendor allowance claims are unverified until observed; size from past runs.
- A detailed prompt still cannot guarantee the other agent follows it.

## Requirements

A paid coding-agent account/plan whose usage windows and reset rules you verify from the vendor. This skill sizes prompts; it does not grant usage or resets.

## Example

See [examples/example.md](examples/example.md) for a worked example: the exact user prompt, step-by-step expected run, a sample report with illustrative numbers, a QA checklist, and the common anti-pattern to avoid.
