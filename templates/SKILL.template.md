---
name: your-skill-name
description: One or two sentences. What it does, when to use it, and the trigger phrases a user might say.
---

# Your Skill Name

One short paragraph: what outcome this skill produces and what "done" means.

## When to use / when not to

- Use when: …
- Don't use when: … (name the neighboring skill that fits instead)

## Inputs

- What the agent needs before starting, and what to ask if it's missing.
- Approvals needed before any outward/irreversible action.

## Hard rules

1. Non-negotiables, in order. Include safety/secret-handling rules.
2. …

## Workflow

1. Step one - concrete, with the exact tool/command/page where it matters.
2. Step two - …
3. Verify (see QA gates) before reporting success.

## QA gates

- [ ] Checkable condition, with how to check it.
- [ ] …

Never claim success on a gate you did not actually run; report failures
plainly with the evidence.

## Example

See [examples/example.md](examples/example.md) for a full worked run.
