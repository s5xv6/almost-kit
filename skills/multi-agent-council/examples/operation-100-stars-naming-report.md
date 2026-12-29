# Council decision report - Operation 100 Stars - ExportGuard vs AlmostKit naming debate

- Record: `operation-100-stars-naming` (schema 1.0)
- Date: 2026-12-30
- Template: final-decision
- Status: degraded

## Question

What should the open-source agent-skills repo be named for the push to 100 genuine GitHub stars: ExportGuard, AlmostKit, or something else?

Sanitized record of a real council debate. Seat labels are the assistants' working names. Private project details, account details, and internal strategy beyond the naming question are omitted. One seat was absent, so the record status is degraded and the debate ran with two participants who both took positions.

## Constraints

- Budget is $0 and no paid coding-agent usage may be burned on the debate or the launch
- Stars must be genuine adoption, not vanity metrics; delay beats shipping a false claim
- No private or proprietary engine material may be published in the repo
- The name has to cover a multi-skill kit, not only the flagship QA tool
- A launch wave is scheduled, so the naming decision cannot drift

## Participants

| Seat | Role | Status | Notes |
|---|---|---|---|
| Jarvis | chair and participant (two-seat rule: chair argues, not only judges) | present |  |
| Friday | dissenter and naming advocate | present |  |
| EDITH | devil's advocate seat | absent | Did not take part in this debate. No claims, objections, or positions are attributed to this seat. |

Absent or dropped seats: EDITH. They authored no claims or objections in this record.

## Evidence

| Id | Evidence | Kind | Verified | Summary |
|---|---|---|---|---|
| ev-collision-check | Name collision check for the candidate names | internal | yes | Candidate names were checked for existing projects using the same or near-identical names. ExportGuard and one other candidate had collisions serious enough to reject them as the repo name; AlmostKit and AlmostForge did not. |
| ev-repo-scope | Repo scope inventory | internal | yes | The repo ships multiple agent skills across several domains, with one flagship QA skill. A name describing only the flagship would misdescribe the rest of the kit. |
| ev-star-goal | Operation 100 Stars goal and deadline | internal | no | Goal is 100 genuine stars by a fixed January deadline, with a first launch wave after an exam date. The name is part of the launch surface, so renaming later would waste the wave. |

## Claims

- **claim-exportguard** (Friday, proposal, confidence 0.65, evidence: ev-repo-scope): ExportGuard is the strongest name because it describes the flagship tool's job in plain words, which helps search and first-glance understanding.
- **claim-collision** (Jarvis, against, confidence 0.85, evidence: ev-collision-check, ev-repo-scope): ExportGuard cannot be the repo name: the collision check found existing uses, and the name also narrows a multi-skill kit to one tool.
- **claim-almostkit** (Jarvis, proposal, confidence 0.75, evidence: ev-collision-check, ev-repo-scope): AlmostKit fits the actual scope: a kit of skills under one identity, short, and clear of the collisions found.
- **claim-hybrid** (Friday, proposal, confidence 0.70, evidence: ev-collision-check, ev-repo-scope): Repair the losing idea instead of dropping it: keep AlmostKit as the repo name, use AlmostForge as the identity label, and keep descriptive naming for the flagship tool inside the repo where search and clarity matter most.

## Objections

- **obj-collision-blocking** (Jarvis on claim-exportguard, blocking, accepted): A colliding name risks confusion with existing projects and possible rename pressure after the launch wave, which is the most expensive time to rename.
  - Response: Friday accepted the collision evidence and withdrew ExportGuard as the repo name, then proposed the hybrid repair instead.
- **obj-two-names** (Friday on claim-hybrid, medium, answered): Two names (AlmostKit repo, AlmostForge label) may confuse newcomers about which name to star, cite, or search for.
  - Response: Mitigation agreed: the repo name is the only name used in install commands and links; the forge label is identity and artwork only. Whether that is enough stays unresolved until launch data exists.
- **obj-descriptive-loss** (Friday on claim-almostkit, medium, answered): AlmostKit alone says nothing about what the flagship does, giving up the descriptive advantage ExportGuard had.
  - Response: Answered by the hybrid: descriptive naming moves to the flagship skill and its docs inside the repo, where the audience is already looking.

## Unresolved disagreements

### Whether the AlmostKit / AlmostForge two-name hybrid confuses newcomers

- Friday: Risk is real; a single name would be cleaner and the label may need to be dropped if install commands and citations split across both names.
- Jarvis: Risk is manageable while the label stays artwork-only and every link and install command uses the repo name.
- Why unresolved: No launch data existed at decision time; both positions are predictions about newcomer behaviour.
- Revisit when: First launch wave results: check which name appears in stars, citations, and search referrals, and whether anyone installs from the wrong name.

## Decision

- Status: decided
- Decided by: repo owner, after the council debate
- Summary: Repaired hybrid: AlmostKit is the repo name, AlmostForge is the identity label only, ExportGuard is rejected as the repo name, and descriptive naming is kept for the flagship tool inside the repo.
- Rationale: The collision objection was blocking and evidence-backed, so ExportGuard could not lead. AlmostKit matches the multi-skill scope and cleared the collision check. The hybrid preserves the descriptive-naming insight from the losing proposal instead of discarding it, at the cost of a two-name confusion risk that is recorded as unresolved with a revisit trigger.
- Rests on claims: claim-collision, claim-almostkit, claim-hybrid
- Review when: After the first launch wave, or immediately if a name collision or citation split appears.

### Actions

- Jarvis: Rename the repo to AlmostKit and keep the old URL redirecting; never recreate the old name (due before the first launch wave)
- Jarvis: Use AlmostForge as identity label and artwork only; all install commands and links use AlmostKit
- Friday: Review first-wave results for two-name confusion and report which name people actually cite

---

Generated by `tools/council_record.py` from the council record JSON. The tool validates and renders records; it does not wake or coordinate external agents.
