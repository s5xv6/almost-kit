# Contributing

New skills and improvements are welcome. The bar here is simple: a skill must
be a workflow an agent can actually run and verify, not prompting advice.

## Adding a skill

1. Copy `templates/SKILL.template.md` to `skills/<your-skill>/SKILL.md`.
   Folder name is kebab-case; frontmatter `name` must match it exactly.
2. Write the workflow: when to use it, inputs, steps, hard rules, and how the
   agent verifies the result before claiming success.
3. Add `skills/<your-skill>/examples/example.md`: one realistic worked
   example (scenario, the prompt, the run, a sample deliverable, QA checklist,
   common failure). Use plausible example numbers and label them as examples.
4. Link the example from `SKILL.md` and add a row to the README table.
5. Run the validator - it must pass:

   ```bash
   python3 scripts/validate_skills.py
   ```

## Rules

- **No secrets, ever.** No tokens, keys, webhooks, passwords, or personal
  account IDs. Placeholders only (`<YOUR_API_KEY>`). The validator scans for
  common secret formats, but that's a safety net, not permission to be sloppy.
- **No personal data.** No real names/handles of private people, no chat logs,
  no screenshots of private accounts.
- **Verification gates are mandatory.** Every skill must say how the agent
  checks its own work (a QA script, a live re-read, a checklist with pass/fail)
  and must forbid claiming success without that check.
- **Honest limitations.** If a step needs a paid plan, a manual click, or a
  human approval, say so in the skill instead of papering over it.
- Helper scripts are welcome (Python preferred, stdlib where possible).
  Document how to run them and what a passing run prints.

## Improving an existing skill

Small, focused PRs land fastest: a fixed dead link, a sharper QA gate, a
better example. If you change behavior, update the example to match.
