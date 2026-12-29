# Security policy

## Reporting a vulnerability

If you find a security issue in any script or skill in this repository -
for example a checker that can be tricked into running arbitrary commands,
or instructions that would leak a user's credentials - please report it
privately instead of opening a public issue:

- Use GitHub's **private vulnerability reporting** for this repository
  (Security tab → "Report a vulnerability"), if enabled, or
- Open an issue that says only "security report - please contact me" with
  no details, and the maintainer will follow up.

Please include the file, the input that triggers it, and what happens.
Reports are read by a single maintainer, so allow a few days.

## Scope and expectations

- Skills here are Markdown workflows plus small helper scripts. Review a
  skill before running any script it ships, exactly as you would review
  code from any repository.
- Never paste credentials, tokens, or API keys into a skill file, an
  issue, or a pull request. The skills are designed to read secrets from
  environment variables or a secret store.
- CI runs a secret-format scan on every push; it is a safety net, not a
  guarantee.
- There is no support SLA and no bounty. Fixes for confirmed issues are
  prioritized over features.
