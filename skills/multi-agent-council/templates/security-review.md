# Template - security review council

Use before shipping anything that touches accounts, tokens, payments,
personal data, or other people's machines: bots, bridges, automations,
listings, public repos. Record template value: `security`. This template
finds and records risk; it does not certify anything as safe.

## Seats

- Chair: owns scope and the ship / no-ship recommendation.
- Attacker seat: thinks like the abuser - credential theft, spam, fraud,
  account takeover, scraping, denial of service, social engineering.
- Builder seat: knows how the thing actually works and where the secrets
  and trust boundaries really are. Must answer with mechanisms, not
  assurances.
- Dissenter: argues the review is over-scoped or the risk is acceptable,
  so accepted risks are explicit decisions, not oversights.

## Brief (copy, fill, send to the group)

```text
System under review: <what it does, who uses it, what it can access>
Assets: <accounts, tokens, money, personal data, reputation>
Trust boundaries: <who can send input, which identities are verified,
where secrets live - names of stores only, never secret values>
Constraints: <budget, platform rules, deadlines, what cannot change>
Already in place: <auth, rate limits, backups, monitoring>
Rounds: <n>, deadline <time>, quorum <n seats>
Rules: no secret values in the brief, the debate, or the record - ever.
Every finding names the attack, the asset it reaches, severity, and a
concrete mitigation with cost. "Probably fine" is not a mitigation.
Output: findings ranked by severity, accepted risks stated plainly, and a
ship / fix-first / no-ship recommendation.
```

## Rounds

1. Threat model: attacker seat lists attacks against each asset; builder
   seat corrects the model where the real system differs.
2. Findings: each attack that survives the model becomes an objection
   against the claim "this boundary holds", severity by impact and ease.
3. Mitigate or accept: every high and blocking finding gets a mitigation
   action or an explicit accepted-risk entry in unresolved disagreements.
   Silence is not acceptance.

## Evidence bar

- A mitigation counts when it is implemented and tested, recorded as
  evidence with `verified` true; planned mitigations are actions, not
  evidence.
- Platform and provider claims (rate limits, token scopes, policy) need a
  current source, not memory.
- Test the unhappy paths live where possible: wrong identity, replayed
  event, revoked key, duplicate delivery.

## Record mapping

Boundary assumptions are claims; findings are objections with severity.
Accepted risks go in `unresolved_disagreements` with a `revisit_trigger`
(a date, a user count, a money threshold). The decision is ship,
fix-first, or no-ship, resting on the claims that survived. Never record
secret values, private URLs with credentials, or personal data in the
record; name the store, not the secret.

## Failure mode

The council reviews the happy path, the builder seat reassures, and the
record says "secure". If no finding reached high severity, ask whether the
attacker seat actually attacked; a clean review of a token-handling system
is a prompt to rerun, not a result to frame.
