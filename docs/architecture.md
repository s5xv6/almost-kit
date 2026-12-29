# Architecture

AlmostKit is a folder of agent skills, not a framework. There is no server,
no build step, and no shared runtime. Each skill stands alone so it can be
copied into an agent on its own.

## Repo layout

```text
skills/<name>/SKILL.md        the workflow an agent follows
skills/<name>/examples/       one worked run per skill
skills/<name>/tools|scripts/  optional helper code, where a check can be run
assets/                       banner, demo capture, social preview
docs/                         this documentation set
scripts/validate_skills.py    repo validator (frontmatter, examples, links, secret scan)
scripts/check_doc_links.py    documentation link and anchor checker
templates/SKILL.template.md   starting point for a new skill
```

## Anatomy of a skill

Every `SKILL.md` starts with YAML frontmatter (`name` matching the folder,
plus a `description` agents use to decide when to load it). The body states
the purpose, inputs and outputs, prerequisites, the workflow, what to do
when a step fails, a verification checklist, and the honest limitations.
Every skill links a worked example in `examples/example.md`.

Two kinds of skill live here, and the difference matters:

- **Executable checkers** ship code that measures something and returns a
  verdict: Shorts QA, the storyboard validator, and the edit QA helpers.
  These have tests, and their PASS/FAIL comes from measurement.
- **Markdown playbooks** ship instructions and gates. An agent can ignore
  an instruction, so a playbook gate is guidance, not enforcement. The
  playbooks say this plainly instead of pretending otherwise.

## The flagships

### Shorts QA

One Python CLI (`skills/shorts-qa/tools/shorts_qa.py`), standard library
only, plus ffmpeg/ffprobe for the video checks. It measures the exported
file itself (dimensions, fps, duration, audio/video drift, decoded
loudness and true peak), checks a pre-render spec JSON, and checks SRT/VTT
caption reading speed. Output is a human report or `--json`, with exit
code 0 for PASS and 1 for FAIL, so an upload step can gate on it.

This release adds four things on top of the single-file check:

- **Profiles:** named, saved threshold sets, so a repeat setup (one channel,
  one format) does not need the same flags typed every run. A profile is a
  workflow target, not a platform rule.
- **Correction guidance:** a failed check explains what to change, not only
  that it failed.
- **Batch runs:** several exports checked in one run, with a result per
  file, for a folder of renders.
- **Compare mode:** two versions of a file checked side by side, so a
  re-export can be judged against the version it replaced.

### Three.js Short Scene

One HTML file per scene, no build step. The scene is a pure function of
time: `seek(t)` reproduces any frame exactly, which makes frame capture
and contact sheets honest instead of screenshot-and-hope. Camera presets
(orbit, push-in, cutaway), 3-point lighting, and performance caps for
low-end hardware are part of the scaffolding. This release ships three
example scenes as starting points. Three.js itself loads from a CDN, so a
scene needs internet or a local copy of the library.

### Multi-Agent Council

A playbook for running several free or low-cost assistants as one council:
vet each seat (wake, persistence, internet), brief with hard constraints,
positions in one group, a challenge round with a dissent seat, then a
synthesis with honest odds and a first test per surviving option. This
release adds a council utility to support the seat checks and run records
behind that workflow. The utility supports the process; it does not make
a member autonomous. A seat that cannot wake on its own is still a manual
contact, and the skill says so.

## What is not here

The private production engine behind AlmostWorks and AlmostCanon stays
private. AlmostKit is the portable part around it: checks, gates, and
playbooks that work on output from any editor or agent pipeline. Nothing
here uploads, publishes, or spends money on its own; outward actions in
the playbooks are approval-gated in the skill text.

## Validation

`python3 scripts/validate_skills.py` checks every skill folder:
frontmatter, a non-trivial worked example, the example link, relative
links inside skills, and a scan for common secret formats. It also checks
relative links in the README. `python3 scripts/check_doc_links.py` checks
relative links and heading anchors across the README, `docs/`, and the
top-level guides. See [testing](testing.md) for the full test picture and
[limitations](limitations.md) for what none of this proves.
