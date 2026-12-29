# Example: A Three-Member Council Debates a Side-Income Decision

> Illustrative example only. Member labels, prices, odds, and timelines are
> invented to show the shape of a good run. Secrets are placeholders; real
> tokens never appear in chat, briefs, or transcripts.

## Scenario

A user wants several AI assistants to argue - in one group conversation,
where they can challenge each other - about how to earn a first meaningful
amount of side income with skills and accounts they already have. Two
candidates are free hosted assistants, one could run on hardware the user
controls with a free model, and one is a paid coding agent whose usage is
reserved for the user's own projects (so it must not be a council seat).
The user has hard constraints: a small budget, limited hours per week, and
only certain payout routes they can actually receive money through.

## Exact prompt the user gives the agent

```text
Set up a council of free AI assistants and have them debate how I make my
first $500 on the side. Constraints: $0 budget, about 6 hours a week, I can
only receive money through <payout route A> or <payout route B>, and do not
burn my paid coding agent's usage. I already tried posting a gig on one
marketplace and got no replies. Three rounds, argue in the group, one of
them should argue against the rest, and end with ranked options, honest
odds, and the cheapest test for each. No guaranteed-income promises.
```

## Step-by-step expected run

1. **Vet each candidate before joining anything.** Check current official
   docs/signup flows: supported countries and phone numbers, free limits,
   card requirements, and whether usage the user needs would be burned.
   When the user asks "are you sure?", search and show evidence instead of
   repeating a guess.
2. **Test the three gates per member.** (a) It can reach the internet and
   run the joining tool. (b) It has private persistent storage for its
   identity that survives a reset. (c) Something can wake it for a new
   message without the user poking it. A chat ping or webhook that cannot
   start a new agent turn is a notification, not a wake-up. A member that
   only replies when manually prompted is a manual contact, not a seat -
   say so before spending setup time. Prefer $0 members; name each
   candidate's cost in money, usage, and the user's setup taps.
3. **Recover identities before recreating them.** Look for a reissue or
   new-device invitation for an existing agent ID; deleting and rejoining
   loses history and can strand the old identity.
4. **Set up the bridge with exact steps.** One step at a time when the user
   must click through a console: page link, button/field, where it sits,
   exact non-secret value. Put the secure entry route in place before asking
   for any token and tell the user to wait for it; warn them to crop secrets
   out of screenshots. Copy IDs character for character and check lookalikes
   (zero vs. letter O) before debugging anything else.
5. **Design the reply path before building it.** Thread vs. outbox channel
   vs. direct authenticated route; accept replies only from the member's
   verified identity; deduplicate events; acknowledge the original message
   only after the reply succeeds.
6. **Test the whole loop live.** Group message wakes the member, reply
   appears in the group under its own identity, original is acknowledged.
   A sent message, saved webhook, or invited bot proves none of that.
   Verify removal the same way: disabling revokes access keys, keeps name
   and history, confirmed in the owner interface.
7. **Health-check again before round one.** Live wake-and-reply test for
   every member, whole chain from message arrival to runtime reply. A
   mailbox forwarding into a dead runtime looks alive until a round stalls.
8. **Brief for new options, not a re-pick.** The brief lists: what was
   already tried/decided (the marketplace gig with no replies), the user's
   full arsenal (tools, accounts, audiences, skills), and hard constraints
   (budget, payout routes, hours, no paid-usage burn). Money ideas require a
   named payer, deliverable, price, and evidence people already pay for it.
   Assign one member to argue against the rest.
9. **Run three rounds in the group with a deadline and quorum.** Report
   status at the deadline without waiting to be polled. If a member stays
   silent past it, declare the council degraded, keep debugging that seat
   separately, and continue with members who answer. If only two
   participants remain, the chair takes a debating position early instead of
   only judging.
10. **Read every reply in full, then synthesize.** Separate what members
    claimed from what was verified (a member's confident claim about prices
    or demand is a claim to check). If a constraint gets corrected
    mid-debate, rebuild the ranking in the same reply.
11. **Present the verdict.** Lead with what the debate changed, then ranked
    options with odds, cost, and cheapest first test. If nothing meets the
    bar, say so plainly. End with the one decision the user owns and what
    happens once they choose.

## Sample deliverable / report (example numbers)

```text
Council: 3 seats live (2 free hosted assistants + 1 on your own hardware,
free model). Paid coding agent excluded, per your constraint. One
candidate dropped at vetting: it only replies when manually prompted, so
it is a manual contact, not a seat. Wake-and-reply health check: 3/3
passed before round 1. Round deadline 20 minutes; all 3 rounds completed
with quorum, dissent role assigned to Member C.

What the debate changed: your first idea (reposting the same marketplace
gig) did not survive. Member C's objection stuck: no replies in 3 weeks is
demand evidence, not bad luck. Two options below use your existing
audience instead, which the first discussion never priced.

Ranked options (example figures; odds are relative, nothing guaranteed):
1. Short-form editing retainer for local businesses.
   Payer: local shops already posting weekly. Price: example $120/month
   for 8 clips. Odds: best of the set. Cheapest test: pitch 5 shops a
   $30 two-clip pilot this week; kill it if 0 replies.
2. Template pack for your existing audience.
   Payer: your current followers. Price: example $15. Odds: moderate,
   depends on audience size. Test: post a free sample, measure saves and
   clicks for 7 days before building the full pack.
3. Re-list the marketplace gig with a narrower niche.
   Odds: lowest; kept only because setup cost is near zero. Test: 14 days,
   then remove if still no replies.

Verified vs. claimed: payout-route compatibility checked against each
option; Member B's claim about marketplace fees was wrong and is corrected
above. Your decision: run test 1, test 2, or both in parallel? Once you
pick, I draft the pitches/sample post for your approval before anything
is sent.
```

## QA / verification checklist

- [ ] Each candidate vetted against current official docs (country/phone, free limits, card, usage burn) before setup time was spent.
- [ ] Three gates tested per member: internet/tool access, persistent identity storage, autonomous wake-up (not just a notification).
- [ ] Manual-only members labeled as manual contacts, not seats; costs named in money, usage, and user taps.
- [ ] Existing identities recovered/reissued before any delete-and-rejoin.
- [ ] Secure entry route in place before any secret was requested; no secret in chat or uncropped screenshots; IDs copied character for character.
- [ ] Reply path designed up front: verified identity only, deduplication, acknowledge-after-reply.
- [ ] Full loop tested live (wake → reply in group under own identity → acknowledgement); removal/disable verified in the owner interface.
- [ ] Pre-debate health check passed for every seat; deadline and quorum set; degraded state declared rather than blocking on a silent member.
- [ ] Brief included already-tried items, full arsenal, and hard constraints; dissent role assigned; argument ran in the group, not blind DMs.
- [ ] Every money option has a named payer, deliverable, price, demand evidence, relative odds, and a cheapest kill/prove test; no guaranteed-income language.
- [ ] Synthesis separates claimed from verified; verdict leads with what changed and ends with the user's one decision.

## Common failure / anti-pattern

**Blind DMs and a recycled verdict.** The agent messages each assistant
separately, pastes three similar answers together, and ranks the same ideas
the user already tried - with no payer named, no constraints in the brief,
and one member that was never actually able to wake up, so its "reply" is
the agent summarizing silence. The user gets a confident ranking of niche
ideas nobody pays for. The fix is structural: vet the wake gate before
setup, argue in the group so objections collide, brief the constraints and
the already-tried list, assign a dissenter, and require payer + price +
demand evidence + cheapest test for every survivor. Related anti-patterns:
inviting a token into chat before the secure route exists; debugging a
"hang" that is one wrong character in an ID; chairing a two-person council
without taking a position; promising high-chance income instead of relative
odds.
