# Council record format

One JSON file per debate. It is the durable log the skill asks for: who
sat, who was absent, what was claimed on what evidence, which objections
survived, what stayed unresolved, and what was decided. The next debate
starts from this record instead of re-litigating settled options.

Two artifacts define the format:

- [council-record.schema.json](council-record.schema.json) - JSON Schema
  (draft 2020-12) for editors and external validators.
- [../tools/council_record.py](../tools/council_record.py) - the executable
  reference. Standard library only; it validates structure and enums, plus
  the cross-reference rules JSON Schema cannot express, and renders a
  readable Markdown decision report.

```bash
python3 tools/council_record.py validate examples/my-debate.json
python3 tools/council_record.py report examples/my-debate.json -o examples/my-debate-report.md
```

The tool records and checks a debate. It does not wake, message, or
coordinate external agents, and a valid record does not prove a seat was
ever able to wake up; that is what the skill's gate tests are for.

## Fields

Top level:

| Field | Meaning |
|---|---|
| `schema_version` | Always `"1.0"` for this format. |
| `id` | Stable slug for the record, e.g. `2026-12-30-naming-debate`. |
| `title` | Human-readable debate title. |
| `date` | Debate date, `YYYY-MM-DD`. |
| `template` | `research`, `architecture`, `product-criticism`, `security`, `final-decision`, or `other`. See [../templates/](../templates/research.md). |
| `question` | The one question the council was asked. |
| `context` | Optional background the brief carried. |
| `constraints` | Hard constraints from the brief, one string each. |
| `status` | `completed`, `degraded` (a seat was absent or silent and the debate continued), `inconclusive`, or `abandoned`. |
| `participants` | Every seat, including absent ones. See below. |
| `evidence` | Evidence entries claims can cite. |
| `claims` | Positions argued, with author, stance, and confidence. |
| `objections` | Attacks on specific claims, with severity and outcome. |
| `unresolved_disagreements` | Disagreements the debate did not settle. Empty is a claim; only use it when true. |
| `decision` | The final call, its rationale, and follow-up actions. |

Participants: `id`, `name`, `role` (chair, dissenter, researcher, security
reviewer, and so on), `status`, optional `notes`. Status is `present`,
`manual` (only replies when a human prompts it; not an autonomous seat),
`absent`, or `dropped`. List absent seats honestly: the validator rejects
any claim, objection, or disagreement position authored by an absent or
dropped participant, because summarizing silence as a position is exactly
the failure this format exists to prevent.

Evidence: `id`, `title`, `kind` (`document`, `measurement`, `test`,
`observation`, `external`, `internal`), optional `source`, `summary`, and
`verified`. Set `verified` true only when someone checked it independently
of the member who claimed it. Never put secrets, tokens, or private URLs
with credentials in `source`.

Claims: `id`, `author` (participant id), `text`, `stance` (`for`,
`against`, `neutral`, `proposal`), `confidence` (0 to 1, the author's
stated confidence, recorded not endorsed), and `evidence_ids` (may be
empty; empty means unsupported and the report shows it).

Objections: `id`, `author`, `target_claim_id`, `text`, `severity`
(`low`, `medium`, `high`, `blocking`), `status` (`open`, `answered`,
`accepted`, `rejected`), optional `response`.

Unresolved disagreements: `id`, `topic`, `positions` (at least two, each
with `participant_id` and `position`), `why_unresolved`, optional
`revisit_trigger` naming what evidence would settle it.

Decision: `status` (`decided`, `deferred`, `no-decision`), `summary`,
`rationale`, optional `decided_by`, `based_on_claim_ids` (at least one
claim when decided), `actions` (each with `action`, optional `owner` and
`due`), optional `review_trigger`.

## Validation rules beyond the schema

`council_record.py validate` additionally enforces:

- Ids are unique within each collection and match
  `^[A-Za-z0-9][A-Za-z0-9_-]*$`.
- At least two seats are listed and at least one is present or manual.
- Every author, evidence reference, objection target, disagreement
  position, and decision basis resolves to a listed entry.
- Absent or dropped participants author nothing.
- Confidence is a number from 0 to 1; the date is a real calendar date.
- Unknown fields are rejected, so typos fail loudly instead of being
  silently dropped from the report.

Exit codes: 0 valid, 1 validation errors (all listed), 2 unreadable file
or invalid JSON. The `report` command validates first and refuses to
render an invalid record.

## Worked example

[../examples/operation-100-stars-naming.json](../examples/operation-100-stars-naming.json)
is a sanitized real record (a naming debate with one seat absent), and
[../examples/operation-100-stars-naming-report.md](../examples/operation-100-stars-naming-report.md)
is the report the tool generated from it.
