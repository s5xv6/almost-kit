![AlmostKit by AlmostForge - 16 agent skills for creative production, engineering, automation, and agent orchestration](assets/banner.svg)

[![Validate skills](https://github.com/s5xv6/almost-kit/actions/workflows/validate.yml/badge.svg)](https://github.com/s5xv6/almost-kit/actions/workflows/validate.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-teal.svg)
[![Release](https://img.shields.io/github/v/release/s5xv6/almost-kit)](https://github.com/s5xv6/almost-kit/releases)

**AlmostKit is a general-purpose collection of 16 agent skills for creative production, engineering, automation, and agent orchestration, starting with Shorts QA, a local PASS/FAIL gate that catches broken vertical video exports before you publish them.**

```bash
npx skills add s5xv6/almost-kit --skill shorts-qa  # just the flagship
npx skills add s5xv6/almost-kit                    # all 16 skills
```

[Demo](#shorts-qa-demo) - [Quickstart](#quickstart) - [All 16 skills](#all-16-skills) - [Compatibility](#supported-agents-and-systems) - [Docs](docs/shorts-qa.md)

## Shorts QA demo

![Shorts QA V2 demo - broken export FAILs with 4 errors, correction plan, corrected export PASSes](assets/shorts-qa-v2-demo.gif)

<sub>Real CLI run on a synthetic broken fixture (720x1280, 24 fps, -48.8 LUFS): findings, `--fix --dry-run` plan, correction, revalidation PASS. Terminal lines verbatim, abridged to findings. Video: [assets/shorts-qa-v2-demo.mp4](assets/shorts-qa-v2-demo.mp4), static still for mobile: [assets/shorts-qa-demo-still.png](assets/shorts-qa-demo-still.png) - full numbers and reproduction: [case study](docs/case-study.md).</sub>

18 months of building and refining AI agent workflows. Finally open-sourcing the tools I've developed along the way.

The workflows themselves date to June 2025 and have been refined across real projects since then. AlmostWorks, a faceless low-poly 3D engineering Shorts channel, and AlmostCanon, its animated sibling, are more recent projects built on them, not 18-month-old channels. The private production engine stays private. What is open here is the portable part: the checks, gates, and playbooks around it. [Production proof](docs/production-proof.md) shows published episodes from both channels as evidence of that production work, labelled plainly as private-pipeline output this toolkit does not reproduce.

## Quickstart

You need Python 3.9+ and ffmpeg/ffprobe on PATH for the video checks. No API key, no pip installs.

```bash
git clone https://github.com/s5xv6/almost-kit.git
cd almost-kit
bash skills/shorts-qa/examples/make_demo.sh
```

That makes two synthetic clips and checks both. The broken one (720x1280, -48.8 LUFS) FAILs with those findings and exit code 1. The corrected one (1080x1920, -14.1 LUFS, plus spec and captions in strict mode) PASSes with exit code 0. The script asserts the findings, so a crash cannot fake a rejection.

Then check your own export, or install the skills into your agent:

```bash
python3 skills/shorts-qa/tools/shorts_qa.py your-short.mp4 --strict
python3 skills/shorts-qa/tools/shorts_qa.py your-short.mp4 --json   # for pipelines and agents

npx skills add s5xv6/almost-kit                    # all 16 skills (needs Node.js)
npx skills add s5xv6/almost-kit --skill shorts-qa  # just the flagship
```

Or clone the repo and copy any skill folder into your agent's skills directory. Skills are plain Markdown with optional helper scripts. Review a skill before running any script it ships, and keep credentials in environment variables or a secret store, never inside a skill file.

## Flagship: Shorts QA

**[Shorts QA](skills/shorts-qa/SKILL.md)** measures the file you actually exported: dimensions, fps, duration, audio/video drift, decoded loudness (LUFS) and true peak. It also checks a pre-render spec and SRT/VTT caption reading speed. The answer is PASS or FAIL, with exit code 0 or 1 and optional JSON, so a person or a pipeline can gate an upload on it. This release adds named profiles for repeat setups, correction mode with dry-run plans, batch runs over several exports, and a compare mode for two versions of a file. It works on output from any editor or agent pipeline. Detailed checker documentation: [docs/shorts-qa.md](docs/shorts-qa.md).

## Flagship: Three.js Short Scene

**[Three.js Short Scene](skills/threejs-short-scene/SKILL.md)** builds a deterministic 9:16 Three.js scene in one HTML file, with camera presets, 3-point lighting, and a `seek(t)` function so any frame can be captured exactly. This release ships Mechanical Lab Lite, three polished example scenes (gear assembly, exploded diagram, engine cross-section) on a shared module, to start from instead of one.

## Flagship: Multi-Agent Council

**[Multi-Agent Council](skills/multi-agent-council/SKILL.md)** sets up free or low-cost assistants that wake, argue in one group, and research together, with a dissent seat, a quorum rule, and a synthesis that gives honest odds. This release adds seat templates, a council record schema, and a validate/report utility, with a real naming debate as the worked example.

<img src="assets/threejs-demo.gif" width="100%" alt="Mechanical Lab Lite preview montage - gear assembly, exploded diagram, and cross-section example scenes">
<img src="assets/council-demo.png" width="70%" alt="Multi-Agent Council demo - real naming debate record with disagreement, evidence, and decision">

<sub>Above: Mechanical Lab Lite, the three Three.js example scenes, as a 12-second preview montage built from their shipped headless preview captures ([video](assets/threejs-demo.mp4)). Below it: a real council record, disagreement and unresolved item included. More in [examples](docs/examples.md).</sub>

The other 13 skills are mostly Markdown playbooks. Their gates are instructions an agent can ignore, not enforcement, and each one says so. The skills with executable checkers (Shorts QA, the storyboard validator, the edit QA helpers) are the ones with tests. See [limitations](docs/limitations.md) for what each part cannot do.


## Measured proof

| Claim | Measured | Reproduce |
|---|---|---|
| Broken export is caught | 720x1280, -48.8 LUFS fixture FAILs, exit 1 | `bash skills/shorts-qa/examples/make_demo.sh` |
| Corrected export passes | 1080x1920, -14.1 LUFS fixture PASSes strict, exit 0 | same script, asserts findings |
| Checker tests | Shorts QA 61 tests, 0 skipped with ffmpeg required | [testing](docs/testing.md) |
| Other suites | Council 25, storyboard 8, validator 16 skills, doc links checked | [testing](docs/testing.md) |
| Cross-platform CI | Linux, Windows, macOS green on the release commit | Actions tab |
| Install | `npx skills add` installs 16/16 per agent target tested below | [compatibility](docs/compatibility.md) |

No benchmarks beyond these numbers are claimed.

## All 16 skills

### Flagships

| Skill | What it does | Example |
|---|---|---|
| [Shorts QA](skills/shorts-qa/SKILL.md) | PASS/FAIL gate for vertical video: size, fps, duration, loudness, captions, spec, profiles, batch, compare | [example](skills/shorts-qa/examples/example.md) |
| [Three.js Short Scene](skills/threejs-short-scene/SKILL.md) | Deterministic 9:16 Three.js scenes, Mechanical Lab Lite example scenes, exact frame capture | [example](skills/threejs-short-scene/examples/example.md) |
| [Multi-Agent Council](skills/multi-agent-council/SKILL.md) | Assistants that argue in one group and research together; dissent seat, quorum, council utility | [example](skills/multi-agent-council/examples/example.md) |

### Video and audio

| Skill | What it does | Example |
|---|---|---|
| [Edu Explainer Storyboard](skills/edu-explainer-storyboard/SKILL.md) | How-it-works storyboards as timed beats, plus a storyboard validator with tests | [example](skills/edu-explainer-storyboard/examples/example.md) |
| [Character Edit](skills/character-edit/SKILL.md) | Personal character edits: velocity curves, beat-synced impacts, masking, QA scripts | [example](skills/character-edit/examples/example.md) |
| [TikTok Edit](skills/tiktok-edit/SKILL.md) | Code-only vertical edits with ffmpeg and Python, beat grids, captions, export QA | [example](skills/tiktok-edit/examples/example.md) |
| [Cloned Voice Narration](skills/cloned-voice-narration/SKILL.md) | Reference-based TTS voices: provenance, licensing, voice kits, audio checks | [example](skills/cloned-voice-narration/examples/example.md) |

### Creator business

| Skill | What it does | Example |
|---|---|---|
| [Creator Sponsor Outreach](skills/creator-sponsor-outreach/SKILL.md) | Rank income options, find sponsor and client leads, pitch only after exact approval | [example](skills/creator-sponsor-outreach/examples/example.md) |
| [Digital Product Launch](skills/digital-product-launch/SKILL.md) | Publish a product or gig: bundle audit, payout checks, pricing, listing, appeals | [example](skills/digital-product-launch/examples/example.md) |
| [Local Price Research](skills/local-price-research/SKILL.md) | Real local prices from local listings, normalized, before any generic estimate | [example](skills/local-price-research/examples/example.md) |

### Agents and automation

| Skill | What it does | Example |
|---|---|---|
| [Paid Coding Agent Prompts](skills/paid-coding-agent-prompts/SKILL.md) | Prompts sized to usage limits; check usage and resets without burning budget | [example](skills/paid-coding-agent-prompts/examples/example.md) |
| [Deep Research to Improve a Skillset](skills/deep-research-skill-improvement/SKILL.md) | Research named sources, merge improvements into a skill, verify the checks enforce them | [example](skills/deep-research-skill-improvement/examples/example.md) |
| [Social First-Comment Automation](skills/social-first-comment-automation/SKILL.md) | First and pinned comments after scheduled uploads, with cap checks and duplicate guards | [example](skills/social-first-comment-automation/examples/example.md) |

### Systems and setup

| Skill | What it does | Example |
|---|---|---|
| [Discord Server + Bot Setup](skills/discord-server-bot-setup/SKILL.md) | Channels, roles, onboarding, webhooks, secret handling, live checks | [example](skills/discord-server-bot-setup/examples/example.md) |
| [Remote Linux Desktop](skills/remote-linux-desktop/SKILL.md) | Fix a Linux desktop over SSH: panels, docks, audio, GPU crashes, sudo boundary | [example](skills/remote-linux-desktop/examples/example.md) |
| [Site API Credentials Setup](skills/site-api-credentials-setup/SKILL.md) | API keys and OAuth, env files, proving the app loaded them, no secrets in chat | [example](skills/site-api-credentials-setup/examples/example.md) |

## Supported agents and systems

| Agent | Install path tested | Format | Execution |
|---|---|---|---|
| Codex | `.agents/skills/` via `npx skills add s5xv6/almost-kit --agent codex`, 16/16 | SKILL.md name+description | Workflow run inside Codex untested end to end |
| Claude Code | `.claude/skills/` via `--agent claude-code`, 16/16 | same | untested end to end |
| OpenCode | `.agents/skills/` (documented compatibility path) via `--agent opencode`, 16/16 | same | untested end to end |
| Antigravity | `.agents/skills/` workspace path via `--agent antigravity`, 16/16; personal path `~/.gemini/config/skills/` documented, not tested | same | untested end to end |

Cursor, Copilot, and Gemini CLI use the same format per their docs; not individually install-tested here.
- **Systems:** tested on local Linux, and CI passes on Linux, Windows, and macOS (validator, doc links, and the council, storyboard, and Shorts QA test suites with ffmpeg installed per OS; the bash demo runs on Linux and macOS only). On Windows, `make_demo.sh` needs bash (WSL or Git Bash), and `python3` may be `python` or `py`.
- **Tools:** Python 3.9+ (3.12 in CI). ffmpeg/ffprobe for video checks. Node.js only for the `npx` install route. Some skills need outside tools, accounts, or APIs; each skill lists its own requirements, and installing the Markdown does not install those tools.

Full detail: [compatibility](docs/compatibility.md).

## Docs, contributing, license

- [Shorts QA in detail](docs/shorts-qa.md) - checks, profiles, correction, batch, compare, data-preservation rules
- [Architecture](docs/architecture.md) - how the repo and skills are put together
- [Compatibility](docs/compatibility.md) - agents, systems, and tool versions, honestly
- [Testing](docs/testing.md) - what is tested, and the commands to reproduce it
- [Limitations](docs/limitations.md) - what these tools cannot prove
- [Examples](docs/examples.md) - every worked example in one index
- [Case study](docs/case-study.md) - one broken export through findings, correction, and revalidation, with real numbers
- [Production proof](docs/production-proof.md) - published AlmostWorks and AlmostCanon episodes as production evidence, and what this toolkit can and cannot reproduce
- [Contributing](CONTRIBUTING.md) - start from the [skill template](templates/SKILL.template.md); every skill ships a worked example and verification gates, and the flagship never ships a false PASS
- [Security](SECURITY.md) and [Changelog](CHANGELOG.md)

MIT - see [LICENSE](LICENSE).

If Shorts QA caught a broken export before your audience did, a star helps the next creator find it.
