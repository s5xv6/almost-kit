# Changelog

## v2.0.0 - 2026-12-30

Major version: the Shorts QA CLI surface grew substantially (new
profiles, batch, compare, and correction modes), so this is a major
bump rather than a minor one.

- Rebranded: repository renamed `agent-skills` to `almost-kit`
  (AlmostKit, from AlmostForge; Shorts QA remains the flagship).
  Old GitHub URLs redirect to the new name. Install with
  `npx skills add s5xv6/almost-kit`.
- Shorts QA V2: structured diagnostics with named findings, built-in
  profiles (vertical, horizontal, square) plus user profile files,
  silence and black-frame detection, codec and sample-rate checks,
  and corrupt or truncated input handling that fails loudly instead
  of passing or crashing.
- Shorts QA correction mode: `--fix --dry-run` prints the correction
  plan without writing a file; `--fix --yes` applies it and
  revalidates the corrected export.
- Shorts QA batch mode (multiple files or `--batch-dir`, optional
  recursion, Markdown report) and compare mode (`--compare`) for two
  versions of a file.
- Shorts QA test suite: 61 tests, with `SHORTS_QA_REQUIRE_FFMPEG=1`
  so video tests fail loudly instead of skipping when ffmpeg is
  missing.
- Three.js Short Scene: Mechanical Lab Lite, three example scenes
  (gear assembly, exploded diagram, cross-section) on a shared
  `mechanical-lab.js` module with headless preview captures and
  per-scene guides, alongside the original reference scene. Clean-room
  public teaching material, no private engine source or assets.
- Multi-Agent Council: seat templates, a council record JSON schema,
  and a `council_record.py` validate/report tool (25 tests), plus a
  real naming-debate record and its rendered report as the example.
- Identity rebalanced: AlmostKit is a general-purpose 16-skill
  collection (creative production, engineering, automation, agent
  orchestration) with Shorts QA as initial marketing flagship, not
  the whole identity. Banner redesigned for the full toolkit, each
  flagship gets its own README section, detailed Shorts QA docs move
  to `docs/shorts-qa.md`, and the history line is corrected: agent
  workflows date to June 2025, AlmostWorks and AlmostCanon are more
  recent projects built on them.
- README rebuilt around the Shorts QA flagship: no-agent quickstart,
  real demo capture from synthetic fixtures, flagship sections, and
  an honest supported-agents-and-systems summary. New `docs/` set:
  architecture, compatibility, testing, limitations, examples, and
  a case study with real numbers and reproduction steps.
- New demo assets from real runs: `assets/shorts-qa-v2-demo.gif` and
  `.mp4`, `assets/council-demo.png`, new banner, and a 1280x640 social
  preview carrying the general toolkit identity. The Three.js demo
  (`assets/threejs-demo.gif` and `.mp4`) is a 12-second preview
  montage of the Mechanical Lab Lite headless preview captures,
  labelled as a montage in frame. Stale unreferenced demo assets
  removed.
- Production proof page (`docs/production-proof.md`,
  `assets/production-proof.png`): stills from five published
  AlmostWorks and AlmostCanon episodes, labelled as private-pipeline
  output this toolkit does not reproduce.
- Structure and accuracy pass across the 13 playbook skills:
  dependency wording corrected (ffmpeg required for video checks),
  per-skill Requirements sections, personal/project residue removed,
  helper-script error handling hardened (missing file / bad input
  now exits non-zero with a clear message instead of a traceback or
  a silent pass).
- CI matrix for Linux, Windows, and macOS (validator, doc links,
  council, storyboard, and Shorts QA suites with ffmpeg installed
  per OS; the bash demo runs on Linux and macOS only). All three
  jobs passed for the v2.0.0 release commit.
- Data-preservation hardening from adversarial review: the demo
  refuses any nonempty output directory (filenames are not
  ownership) and deletes nothing, defaulting to a fresh unique
  directory, `--markdown-report` refuses input files and existing
  outputs by default (`--overwrite-markdown-report` to replace a
  report), failed corrections write to a temporary file and publish
  only when revalidation passes (rejected corrections are kept
  under a separate .rejected name), collision checks cover every
  planned output against every input including hard links, and `--json`
  output is strict JSON (non-finite measurements become null).
- Launch gates documented in CONTRIBUTING (delay rather than ship a
  false PASS); focused Shorts QA issue template; generated
  `demo-output/` gitignored.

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
