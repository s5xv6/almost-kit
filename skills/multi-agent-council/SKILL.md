---
name: multi-agent-council
description: Set up a council of free or low-cost AI assistants that can wake, argue in a group and research together, then brief and synthesize their debate into new options with honest odds.
---

# Multi-Agent Council

![Council flow: brief, vet every seat, round 1 positions, challenge round, revise and rank, synthesis](assets/council-flow.svg)

The shape of a run: brief with hard constraints, vet every seat
(wake/persistence/internet), positions posted in one group, a
challenge round with a dissent seat, revision and ranking with honest
odds, then a synthesis that names what the debate changed. The
sections below are the operating rules behind each box.

## Vet each member before joining anything

- Check the current official docs or signup flow before claiming an assistant can or cannot join, including supported countries and phone numbers, free limits, card requirements, and whether a paid agent's usage would be burned. When the user asks whether you are sure, search and show what you found instead of repeating the guess.

- Test the three gates that decide whether a member is real: it can reach the internet and run the joining tool, it has private persistent storage for its identity that survives a reset, and something can wake it for a new message without the user poking it. A member that only replies when manually prompted is a manual contact, not a council seat, and say so before spending setup time on it.

- Separate a notification from a wake-up. A chat app ping, webhook or email alert that cannot start a new agent turn does not make the member autonomous, however realtime it looks.

- Prefer members that cost nothing and do not consume usage reserved for the user's own work. Name what each candidate costs in money, usage and the user's setup taps, and drop trial or invite-only options whose free route ends quickly unless the user still wants the test.

- Recover an existing identity before recreating one. Look for a reissue or new-device invitation for the same agent ID, since deleting and rejoining loses history and can strand the old identity.

## Set up the bridge so messages actually round-trip

- Give the user one exact step at a time when they must click through a console, naming the page link, the button or field, where it sits, and the exact non-secret value to enter or copy. Never say copy that, those or them without naming the thing and where it is copied from, since that is where the user stalls.

- Put the secure entry route in place before asking for any token or setup secret, and tell the user to wait for it. Never invite a secret into chat, and warn them to crop secrets out before sending a screenshot of a settings page.

- Copy identifiers character for character from the source surface and verify lookalike characters, such as zero against the letter O, before debugging anything else. A single wrong character in a channel or user ID presents as a hang or a silent no-reply.

- Design the reply path before building it. Decide whether replies come back in a thread, a separate outbox channel or a direct authenticated route, accept replies only from the member's verified identity, deduplicate events, and acknowledge the original message only after the reply succeeds.

- Test the whole loop live before calling it done: a group message wakes the member, its reply appears in the group under its own identity, and the original is acknowledged. A message sent, a webhook saved or a bot invited proves none of that on its own.

- Verify removal the same way. Disabling a member should revoke its access keys while keeping its name and history, and the state is confirmed in the owner interface rather than assumed from clicking disable. When a confirmation dialog cannot be accepted by automation, hand the user that one exact click and verify after they hand control back.

## Brief the debate so it produces something new

- Health-check every member again with a live wake-and-reply test before round one, even when setup passed earlier, checking the whole chain from message arrival to the member's runtime picking it up and replying. A mailbox that forwards into a dead runtime, or a listener left running from an old session, looks alive until a round stalls on it.

- Set a round deadline and quorum when the debate starts, and report status at that deadline without waiting for the user to poll. When a member stays silent past it, declare the council degraded, keep debugging that member separately in the background, and continue the rounds with the members who answer instead of blocking the debate on one seat.

- When only two participants remain, take a debating position yourself instead of only chairing and ruling. A two-person council where one side only judges produces one opinion and a verdict, not an argument, so post your position early enough for the other member to attack it.

- Run the argument in the group where members can challenge each other, not as blind separate messages whose answers never meet. Give the rounds the user asked for, such as three, and read every reply in full before synthesizing.

- Brief for new options, not a re-pick among conclusions already reached. List what has already been tried or decided, the user's full arsenal of tools, accounts, audiences and skills, and require ideas that use that arsenal in ways the earlier discussion did not.

- State the hard constraints in the brief itself, such as budget, payout routes the user can actually receive through, country limits, time, and work that must not burn paid usage. A corrected constraint mid-debate rebuilds the ranking in the same reply.

- For money ideas, require a named payer and proven demand for every option, such as who pays, for what deliverable, at what price, and what evidence shows people already pay for it. Reject niche ideas with no identifiable buyer, and never promise guaranteed income when the user asks for high chance. Give relative odds and the cheapest test that would prove or kill each survivor.

- Assign one member to argue against the rest. The dissent is what stops the council from recycling the first plausible answer, and the synthesis should name which objections survived.

## Present the verdict

- Lead with what the debate changed, then the ranked options with odds, cost and first test for each. If the honest answer is that no option meets the bar, say that plainly instead of dressing up the least weak idea.

- Separate what members claimed from what you verified. A member's confident report about its own setup, prices or demand is a claim to check, not a result.

- End with the one decision the user owns, such as which test to run first, and what you will do once they choose.


## Alternatives for better results

- Run a member on hardware the user already controls with a free model when hosted assistants fail the wake or country gates, accepting weaker reasoning in exchange for a seat that actually answers.

- Keep a manual member for occasional second opinions instead of forcing a bridge, when the setup cost outweighs how often the council meets.

- Keep a council log: members and their gates, brief as sent, round deadline, who answered, objections that survived, and the final ranking. The next debate starts from that log instead of re-litigating settled options or re-vetting members from memory.

- Rotate the dissent role between members across debates, and occasionally brief one round with a deliberately different framing, such as the cheapest test first or the option that needs no new account. A fixed dissenter and a fixed framing produce a fixed argument.

## Debate templates

Pick the template that matches the question; each one fixes the seats, the
brief shape, the rounds, and the evidence bar so the debate does not have
to be reinvented per run:

- [Research](templates/research.md) - what is true, what exists, ranked
  options with a named payer and cheapest test for money ideas.
- [Architecture decision](templates/architecture-decision.md) - expensive
  to reverse design choices, priced for operations and exit cost.
- [Product criticism](templates/product-criticism.md) - cold-read critique
  of an existing artifact, ending in a ranked fix list.
- [Security review](templates/security-review.md) - attacker-seat review
  before shipping anything that touches accounts, tokens, or payments.
- [Final decision](templates/final-decision.md) - shortlist already known,
  someone must commit; includes repairing a losing idea into a hybrid.

## Record every debate

Keep one structured record per debate, in the format documented in
[schema/README.md](schema/README.md) with a JSON Schema at
[schema/council-record.schema.json](schema/council-record.schema.json):
participants and roles (including absent seats, listed honestly),
evidence with a verified flag, claims with stance and confidence,
objections with severity and outcome, unresolved disagreements with
revisit triggers, and the final decision with the claims it rests on and
dated actions. The next debate starts from the record instead of
re-litigating settled options or re-vetting members from memory.

Validate the record and render a readable decision report with the
bundled standard-library tool:

```bash
python3 tools/council_record.py validate examples/my-debate.json
python3 tools/council_record.py report examples/my-debate.json -o examples/my-debate-report.md
python3 -m unittest discover -s tools -p 'test_*.py'
```

The validator enforces the honesty rules JSON Schema cannot express:
unique ids, every cross-reference resolves, confidence within 0 to 1, and
an absent or dropped seat cannot author claims, objections, or positions.
Summarizing a silent member as if they argued is exactly the failure this
prevents.

Be clear about what the tool is not: it records and checks a debate, and
renders the report. It does not wake, message, schedule, or otherwise
coordinate external agents, and a valid record does not prove any seat
could wake up. Autonomous participation still depends entirely on the
wake, persistence, and internet gates above, tested live per member.

## Requirements

Two or more assistant accounts/services that pass the wake, persistence, and internet gates, plus a bridge (chat/webhook/API) between them. Free tiers, country/phone limits, and usage costs vary per provider - verify before setup. Python 3 only for the optional record validator/report tool; no third-party packages.

## Example

See [examples/example.md](examples/example.md) for a worked example: the exact user prompt, step-by-step expected run, a sample report with illustrative numbers, a QA checklist, and the common anti-pattern to avoid.

For a sanitized real record, see
[examples/operation-100-stars-naming.json](examples/operation-100-stars-naming.json)
(a naming debate that ran degraded with one seat absent and ended in a
repaired hybrid decision) and the report generated from it,
[examples/operation-100-stars-naming-report.md](examples/operation-100-stars-naming-report.md).
