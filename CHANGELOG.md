# Changelog

## v1.1.0 - 2026-12-30

- New executable skills (16 total): `shorts-qa` (stdlib+ffmpeg Shorts QA CLI
  with tests + synthetic demo), `threejs-short-scene` (deterministic 9:16
  Three.js scene example), `edu-explainer-storyboard` (storyboard craft +
  validator). All standalone, no private engine dependency.
- Issue templates added.

- Every one of the 13 skills now ships a worked example
  (`skills/<name>/examples/example.md`): scenario, prompt, full run, sample
  deliverable, QA checklist, and the common failure to avoid.
- All skills carry YAML frontmatter (`name` + `description`) so agent
  frameworks can index and trigger them automatically.
- `local-price-research` expanded from a stub into a full workflow
  (sources, unit/currency normalization, outlier handling, report format).
- README rebuilt: banner, categorized skill tables with example links,
  quick start, validation instructions.
- New: `scripts/validate_skills.py` + CI workflow - checks frontmatter,
  examples, relative links, and scans for leaked secret formats on every push.
- New: `CONTRIBUTING.md` and `templates/SKILL.template.md`.

## 2026-12-29

- Published 13 skills (MIT): character-edit, tiktok-edit,
  cloned-voice-narration, creator-sponsor-outreach, digital-product-launch,
  discord-server-bot-setup, multi-agent-council, paid-coding-agent-prompts,
  remote-linux-desktop, site-api-credentials-setup,
  social-first-comment-automation, deep-research-skill-improvement,
  local-price-research.
- Repo cleanup: README/about, topics, `.gitignore` secret hardening.
