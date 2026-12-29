# Example: Deep-researching competitor formats into an existing production skill

> All names, numbers, and findings below are illustrative examples, not real channels or measurements.

## Scenario

A creator has a working production skill for 30-second animated explainer shorts: script template, caption size, loudness target, posting cadence (twice daily), and a QA script that checks duration and loudness before scheduling. Views have plateaued. They want a deep research pass over competitor channels in the niche - videos, community forums, and code/template repositories - merged into the existing skill, not a brand-new document and not a list of warnings.

## Exact prompt the user gives the agent

> "Deep research: watch how the top channels in my niche structure these shorts, check the forums and any template repos, and improve my existing production skill with what actually works. Don't change my posting cadence. Show me exactly what you changed."

## Step-by-step expected run

1. **Find and read every existing copy first.** Locate the skill in the project folder, the copy installed for the coding agent, and any bundle copy. Read the current skill whole and note settled facts: twice-daily cadence, 28–32s length, caption size, loudness target, and the QA script that enforces duration/loudness. Back up the original and list every copy that must stay in sync. Creating a duplicate skill instead of improving the original is a failed run.

2. **Research the named source classes and count coverage.** Example run: 42 competitor videos examined frame-by-frame at the hook and payoff, 18 forum threads, 6 template repositories. Record the counts per class. One chat server requires membership the agent does not have - say so plainly; never invent quotes or numbers from a source that could not be read.

3. **Verify plan-changing claims in primary sources.** A forum post claims the platform now suppresses videos under 30 seconds. Before that goes into the skill, check the platform's current official documentation / the user's own analytics. Example outcome: no such rule found; the claim is reported as unverified and kept out of the skill.

4. **Separate format shells from topics.** For each winning competitor pattern, name the reusable shell in ordinary words - structure, length, cadence, stakes - and what the user would copy vs what stays their own. Example shells found:
   - "Impossible choice" shell: binary choice stated in the first 2 seconds, consequences escalate, payoff re-asks the choice (seen in 11 of the 15 most-viewed examples; median length 31s).
   - "Suffering character" shell: one character visibly endures the escalating consequence; the punchline is shown, not narrated.
   - Title formula: question + concrete number ("What if gravity doubled every hour?") in 9 of 15 top titles vs 2 of 15 bottom titles.

5. **Check licences before recommending a steal.** One template repo is MIT for code but its bundled example media is all-rights-reserved; another's prompt text is share-alike. State both halves: adapted *ideas* in the user's own monetized videos are fine; copying the prompt text into a paid bundle is not. Rewrite adopted rules in the skill's own words.

6. **Merge improvements, not risks.** Lead with usable additions as concrete rules with evidence; keep risks as a short guardrail section at the end. Preserve the settled cadence and production method; where a finding conflicts with a settled choice (e.g. competitors posting 3×/day), surface the conflict instead of rewriting around it.

7. **Update every enforcer in the same pass.** The research moves the target length from 28–32s to 30–34s and the hook payoff deadline to 2s. Grep the QA script and config for the old values (`28`, `32`, hook timing constant) and update them together; a validator holding the old target quietly undoes the new rule on the next run. Grep again afterward for the old values.

8. **Measure actual output.** Render one test episode under the new rules and measure it: example result 32.4s duration, hook payoff at 1.8s, loudness on target. Matching skill text across copies proves the copies agree, not that produced work follows the rule.

9. **Sync and verify all copies** (size/hash), then deliver findings + the updated package together in the same message, improvements first, guardrails last, naming anything inaccessible or unverified.

## Sample deliverable / report

> **Deep research done - skill improved in place. Cadence unchanged (2×/day, as settled).**
>
> Coverage: 42 competitor videos, 18 forum threads, 6 template repos examined. One chat server was membership-gated; I could not read it and nothing below comes from it.
>
> **Improvements merged into the skill (with evidence):**
> 1. **Hook rule:** state the binary choice or impossible premise within the first 2 seconds. 11 of the 15 most-viewed examples did this; median time-to-premise was 1.6s vs 4.1s for the bottom 15.
> 2. **Length target 28–32s → 30–34s.** Top-quartile median was 31s; the extra seconds go to the payoff beat, not setup. QA script updated to match (old values grepped out).
> 3. **Title formula:** question + concrete number. 9/15 top titles vs 2/15 bottom titles.
> 4. **Visual punchline rule:** the final gag is shown on screen, not narrated - present in 13/15 top examples.
>
> **Guardrails (secondary):** one repo's prompt text is share-alike - rules were rewritten in our words, nothing copied into the skill verbatim; its example media is not licensed for reuse. A forum claim that sub-30s videos are suppressed could not be verified in official docs or your analytics, so it was **not** added.
>
> **Conflict surfaced, not applied:** top competitors post 3×/day. You settled on 2×/day, so the skill still says 2×/day - say the word if you want that revisited.
>
> **Verification:** test episode rendered under the new rules measured 32.4s, payoff at 1.8s, loudness on target. All 3 copies of the skill synced and hash-verified identical. Backup of the previous version kept beside the original. Updated package attached to this message.
>
> **Suggested next test:** apply only the hook rule to the next 4 episodes before adopting the title formula, so you can tell which change moved views.

## QA / verification checklist

- [ ] Every existing copy of the skill located, read, and listed before researching; no duplicate created.
- [ ] Settled facts (cadence, formats, method) noted; conflicts surfaced, never silently overwritten.
- [ ] Each named source class actually covered, with counts of items examined; gated/inaccessible sources named, nothing invented from them.
- [ ] Plan-changing claims verified in a primary source or the user's own account before entering the skill.
- [ ] Additions written as concrete rules with evidence; generic advice the skill already covered was cut.
- [ ] Licences read by asset class (code vs docs/prompt text vs media); adopted rules rewritten in own words.
- [ ] Every enforcer (code, config, QA checks) updated in the same pass; old values grepped afterward.
- [ ] Actual output measured on a test run before numeric changes were called done.
- [ ] All copies synced and verified matching (size/hash), including copies on other machines.
- [ ] Findings and package delivered together, improvements first, guardrails last, with exact changes listed.
- [ ] Blanket approvals itemized (what is covered, what is excluded, e.g. publishing/spending) before acting.

## Common failure / anti-pattern

**The 8-minute "deep research" that delivers a duplicate and a warning list.** The agent skips reading the existing skill, creates a second near-identical skill in another folder, fills it with generic risks ("post consistently, avoid clickbait"), cites a gated community it never read, and announces "done - zip is ready" without attaching anything. The user then has to ask what actually improved, then for a list, then whether that is all. Depth is coverage plus synthesis, not elapsed time - and the delivery is findings-first, in the same message as the package, with exact changes the user can check against the document. A subtler variant: updating the skill text but not the QA script, so the next production run is silently validated against the old numbers.
