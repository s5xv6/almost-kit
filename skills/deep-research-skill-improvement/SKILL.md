---
name: deep-research-skill-improvement
description: Research deeply across the sources the user names and merge usable improvements into their existing skill or playbook in place, apply direct edits so code, config and QA enforce the new rule, and deliver the attached package with a plain findings list and an exact report of what changed.
---

# Deep Research to Improve a Skillset

Improve an existing skill or playbook in place from researched evidence, instead of creating a duplicate or handing back generic advice. Done means the skill text, every copy of it, and the code or QA that enforces its rules all agree, with an exact report of what changed.

## Inputs and outputs

- Inputs: the existing skill (every copy), the sources the user names, and any settled facts that must not be contradicted.
- Outputs: the improved skill synced to every copy, updated enforcers, research notes, and a plain findings list.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Find and read the existing skillset first

- Locate every existing copy before researching, including any bundle or project folder and copies installed for other agents. A skill that is absent from one folder may already exist in another, and creating a duplicate instead of improving the original is a failed run.

- Read the existing skill whole and note its current rules, cadence, formats and facts the user has already settled. Research improves that document, so new findings must fit or explicitly supersede what is there, never silently contradict a settled fact such as posting cadence.

- Back up the original before editing it, and keep a list of every copy that must stay in sync.

- For a direct edit the user asked for, with no research requested, skip the research sections and go straight to the enforcer search and measured-output checks under Verify. The copy inventory above still applies.

## Research the sources the user named

- Cover each source class the user asked for, such as videos, community forums, chat servers and code repositories, and look at actual examples in the format rather than only articles about it. Record how many items you examined in each class.

- Say plainly when a source is gated or inaccessible, such as a chat server that needs membership. Never invent quotes, tips or numbers from a source you could not read.

- Verify any claim that would change the user's plan, such as a tool expiring, a plan restriction or a platform rule, in the user's own account or a current primary source before writing it into the skill. An unverified warning presented as fact sends the user fixing a problem they may not have.

- Treat depth as coverage plus synthesis, not elapsed time. Parallel research can finish fast, but a thin report with few examined examples is not deep however long it took, and calling it done invites the user to check and find it shallow.

## Merge improvements, not risks

- Lead with positive, usable improvements the user can apply on the next piece of work, such as templates, timings, formulas and checklists. Keep risks and negatives as a short guardrail section, clearly secondary, because a list of warnings is not an improvement to a production playbook.

- Write each addition as a concrete rule with its evidence, such as the winning examples behind a length or title rule. Cut generic advice the existing skill already covers.

- For a competitor teardown, separate the reusable format shells from the exact topics and scripts. Name the shell, length, cadence and topic stakes in ordinary words first, and say what the user would copy and what stays their own. When paid agent usage is rationed, put the teardown in a prep package for the later run instead of changing the live skill on the spot.

- Preserve the existing production method unless the research or the user supersedes it. When a finding conflicts with a settled choice, surface the conflict instead of rewriting around it, and apply any correction the user makes to the skill itself in the same pass so the wrong version survives in no copy.

- Read the licence by asset class before recommending a steal from a repository or library. Code, documentation and prompt text, demo media and bundled assets can each carry different terms, and permission to use adapted ideas in the user's own monetized work does not imply permission to share or sell the adapted text. State both halves plainly, rewrite adopted rules in your own words, and keep licensed text out of any paid bundle unless a commercial licence covers it.

## Verify and report exactly what changed

- Search the code, config and QA checks that enforce a rule whenever you change its number or wording in the skill text. A mixer, linter or validator holding the old target will quietly undo the new rule on the next run, so update every enforcer in the same pass and grep for the old value afterward.

- Measure the actual output before calling a numeric change done, such as the landed loudness, length, timing or file size on a test run. Matching skill text across copies proves the copies agree, not that the produced work follows the new rule.

- Diagnose every contributing layer before retuning a number the user says is still wrong. An auto-added default, such as a background bed the mixer tiles under every output, can be the real cause, and changing the level first then removing the default leaves the number wrong in the other direction. Test with the suspect layer off before settling the new value.

- Sync every copy of the skill and verify they match, for example by size or hash, including copies on the user's other machines. Report that verification, not just that files were written.

- Verify the state of the work itself before asking the user to approve anything about it. Records can say a piece is still in preproduction when a finished or published version already exists, so check the artifacts and channels, and correct the record instead of asking the user to approve a stale state.

- Deliver the package and the findings together in the same message. Attach the archive the first time you announce it, since saying a zip is ready or above is not sending it, and verify the attachment is actually in the message before sending.

- Put the important findings and exact additions in that first delivery as a plain list the user can check against the document, improvements first and guardrails last, explaining the complicated parts in ordinary words and naming anything you could not access or verify. A thin summary forces the user to ask again for more, then for a list, then whether that is all, and each round reads as though findings are being held back. Answer later questions about what improved from that same list.

- Treat a research handoff as raw material, not as delivery. When another agent returns a rich report, carry its substance into the visible reply instead of compressing it to technique names in one line. For each recommended steal, say what it is in ordinary words, the exact benefit for the user's format, and its cost or conflict, then name what to skip and why. If the user has to ask for the deep version or a plain explanation afterward, the first delivery was too thin, so expand from the report you already hold rather than researching again.

- Itemize what a blanket approval covers and what it does not before acting on it, naming exclusions such as publishing or spending. When part of the list turns out already done or differently decided, say so and update the record rather than treating the approval as covering it.

## Alternatives for better results

- Test one improvement at a time on real output when the user can judge results, instead of adopting every researched rule at once and never learning which one worked.

- Keep the raw research notes beside the skill, so a later run can recheck a rule's evidence instead of researching from zero.

## Failure handling

- A named source is gated or unreadable: say so plainly and never invent its contents.
- A finding conflicts with a settled choice: surface the conflict and let the user decide; do not rewrite around it.
- An enforcer still holds the old value: the change is not done until it is updated and grepped clean.

## Verification checklist

- [ ] Every existing copy found, read, and backed up before editing.
- [ ] Each addition is a concrete rule with its evidence; generic filler cut.
- [ ] Code, config, and QA grepped for old values after the change.
- [ ] Numeric changes proven on measured output, not only matching text.
- [ ] All copies verified in sync by size or hash.

## Limitations

- Research improves a playbook; it cannot make an agent follow it.
- Licensed text stays out of paid bundles unless a commercial licence covers it.
- Depth is coverage plus synthesis, not elapsed time or report length.

## Requirements

Filesystem access to every copy of the skill being improved and research access to the sources the user names (some sources may be gated or need membership). No code ships with this skill.

## Example

See [examples/example.md](examples/example.md) for a worked run: researching competitor short-form formats, merging three rules into an existing production skill, updating its QA enforcer, and verifying the copies match.
