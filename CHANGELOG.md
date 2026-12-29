# Changelog

## Unreleased - 2026-12-30 overhaul

- Rebranded: repository renamed `agent-skills` to `almost-kit`
  (AlmostKit, from AlmostForge; Shorts QA remains the flagship).
  Old GitHub URLs redirect to the new name. Install with
  `npx skills add s5xv6/almost-kit`.

- README rebuilt around the Shorts QA flagship: 60-second no-agent
  quickstart, real demo capture (GIF/still/MP4 from synthetic fixtures),
  proof table with reproduce commands, honest compatibility matrix,
  catalog reorganized with non-core skills under Other workflows.
- New banner and 1280x640 social preview (terminal QA-report style).
- Three.js example preview captured in headless Chromium (orbit /
  push-in / cutaway); multi-agent council flow diagram added.
- Accuracy pass across all 16 skills: dependency wording corrected
  (ffmpeg required for video checks), per-skill Requirements sections,
  personal/project residue removed, helper-script error handling
  hardened (missing file / bad input now exits non-zero with a clear
  message instead of a traceback or a silent pass).
- Launch gates documented in CONTRIBUTING (delay rather than ship a
  false PASS); focused Shorts QA issue template; generated
  `demo-output/` gitignored; stale unreferenced `assets/demo.svg`
  removed.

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
