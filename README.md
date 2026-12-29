# Agent Skills

![Agent Skills — 16 battle-tested playbooks for AI agents](assets/banner.svg)

[![Validate skills](https://github.com/s5xv6/agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/s5xv6/agent-skills/actions/workflows/validate.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-teal.svg)
![Skills: 16](https://img.shields.io/badge/skills-16-orange.svg)

## ⭐ Flagship: Shorts QA

**Check an exported vertical video locally before you publish.**

One dependency-free CLI (Python 3 stdlib + ffmpeg/ffprobe) that measures
your actual export — dimensions, fps, duration, A/V drift, decoded
loudness (LUFS) and true peak — plus caption reading speed and a
pre-render spec check, and answers PASS/FAIL with exit code 0/1 so your
agent or render pipeline can gate on it.

![Shorts QA demo — synthetic FAIL to PASS](assets/demo.gif)

```bash
npx skills add s5xv6/agent-skills   # Agent Skills standard: Claude Code, Codex, Cursor, Copilot, Gemini CLI, OpenCode

# or run the checker directly, no install (needs Python 3 + ffmpeg):
git clone https://github.com/s5xv6/agent-skills.git
python3 agent-skills/skills/shorts-qa/tools/shorts_qa.py your-short.mp4

# prove it on synthetic fixtures first (PASS + deliberately broken FAIL):
bash agent-skills/skills/shorts-qa/examples/make_demo.sh
```

**Requirements:** Python 3.9+ and ffmpeg/ffprobe on PATH for the video
checks. The `npx skills add` route additionally needs Node.js (current
LTS recommended). Everything else in this repo is plain Markdown your
agent can read as-is.

**Honest limits:** caption safe-zone is checked from your spec fields,
not from burned-in pixels; integrated loudness does not prove there is
no brief silent segment; fps is average container metadata, not a
full-decode CFR validation. Defaults (1080×1920, 30fps, −14 LUFS) are
configurable workflow targets, not platform requirements — every
threshold is a CLI flag. Details: [Shorts QA skill](skills/shorts-qa/SKILL.md).

## Why these exist

18 months of building and refining AI agent workflows. Finally open-sourcing the tools I've developed along the way.

Practical playbooks for AI agents, published as plain Markdown so any agent
framework can read and adapt them. Each of the 16 skills is a
self-contained workflow with **verification gates** — the agent has to
prove the work is done before claiming it — plus a **worked example**
showing a full run end to end.

Most "agent skills" are prompting advice. These are the opposite: workflows
distilled from real production use, where the failure modes are known and
written down — the render that shipped at half resolution, the voice ID that
was premium-locked, the pin that silently never posted. Every skill carries
its QA gates and anti-patterns so your agent doesn't have to learn them the
expensive way.

## The skills

### 🎬 Video & audio

| Skill | What it does | Example |
|---|---|---|
| [Character Edit](skills/character-edit/SKILL.md) | High-end fan/character edits: velocity curves, beat-synced impacts, masking, QA scripts | [▶](skills/character-edit/examples/example.md) |
| [TikTok Edit](skills/tiktok-edit/SKILL.md) | Code-only vertical edits (ffmpeg + yt-dlp + Python), beat grids, captions, export QA | [▶](skills/tiktok-edit/examples/example.md) |
| [Shorts QA](skills/shorts-qa/SKILL.md) | Executable QA for vertical Shorts: dims/fps/duration, loudness/true-peak, caption reading speed, spec checks — PASS/FAIL report | [▶](skills/shorts-qa/examples/example.md) |
| [Three.js Short Scene](skills/threejs-short-scene/SKILL.md) | Deterministic 9:16 Three.js scenes: camera presets, 3-point lighting, frame capture, low-end perf caps | [▶](skills/threejs-short-scene/examples/example.md) |
| [Edu Explainer Storyboard](skills/edu-explainer-storyboard/SKILL.md) | Mechanism-explainer storyboards: hook, misconception, beats, payoff + a storyboard validator | [▶](skills/edu-explainer-storyboard/examples/example.md) |
| [Cloned Voice Narration](skills/cloned-voice-narration/SKILL.md) | Reference-based TTS voices: provenance, voice kits, finished-audio verification | [▶](skills/cloned-voice-narration/examples/example.md) |

### 💸 Creator business

| Skill | What it does | Example |
|---|---|---|
| [Creator Sponsor Outreach](skills/creator-sponsor-outreach/SKILL.md) | Rank income levers, find realistic sponsor/client leads, pitch with proof and honest odds | [▶](skills/creator-sponsor-outreach/examples/example.md) |
| [Digital Product Launch](skills/digital-product-launch/SKILL.md) | Publish a product/gig: bundle audit, payout eligibility, pricing, cover art, rejection handling | [▶](skills/digital-product-launch/examples/example.md) |
| [Social First-Comment Automation](skills/social-first-comment-automation/SKILL.md) | Post + pin first comments after scheduled uploads, with rechecks and duplicate guards | [▶](skills/social-first-comment-automation/examples/example.md) |
| [Local Price Research](skills/local-price-research/SKILL.md) | Real local prices from local listings/shops before generic estimates | [▶](skills/local-price-research/examples/example.md) |

### 🤖 Agents & automation

| Skill | What it does | Example |
|---|---|---|
| [Multi-Agent Council](skills/multi-agent-council/SKILL.md) | Free/low-cost assistants that wake, argue in a group and research together | [▶](skills/multi-agent-council/examples/example.md) |
| [Paid Coding Agent Prompts](skills/paid-coding-agent-prompts/SKILL.md) | Prompts sized to usage limits; check usage/resets without burning budget | [▶](skills/paid-coding-agent-prompts/examples/example.md) |
| [Deep Research to Improve a Skillset](skills/deep-research-skill-improvement/SKILL.md) | Research named sources, merge improvements into a skill in place, verify enforcement | [▶](skills/deep-research-skill-improvement/examples/example.md) |

### 🛠️ Systems & setup

| Skill | What it does | Example |
|---|---|---|
| [Discord Server + Bot Setup](skills/discord-server-bot-setup/SKILL.md) | Channels, roles, onboarding, webhooks, secret handling, live verification | [▶](skills/discord-server-bot-setup/examples/example.md) |
| [Remote Linux Desktop](skills/remote-linux-desktop/SKILL.md) | Fix a Linux desktop over SSH: panels, docks, audio routing, GPU crashes | [▶](skills/remote-linux-desktop/examples/example.md) |
| [Site API Credentials Setup](skills/site-api-credentials-setup/SKILL.md) | API keys/OAuth, env files, verifying the app loaded them — no secrets in chat | [▶](skills/site-api-credentials-setup/examples/example.md) |

## Quick start

**Use one skill (30 seconds):** point your agent at the folder, or copy it
into your agent's skills directory:

```bash
npx skills add s5xv6/agent-skills   # Agent Skills standard: Claude Code, Codex, Cursor, Copilot, Gemini CLI, OpenCode
# or manually:
git clone https://github.com/s5xv6/agent-skills.git
cp -r agent-skills/skills/tiktok-edit ~/.your-agent/skills/
```

Then just ask for the outcome — *"make me a beat-synced edit of this clip"* —
and the skill's workflow and QA gates take over. Skills are plain Markdown
with optional helper scripts; review a skill before running any script it
ships, and keep your own credentials in environment variables or a secret
store, never inside a skill file.

**Validate the repo** (structure, frontmatter, examples, links, secret scan):

```bash
python3 scripts/validate_skills.py
```

## Contributing

New skills welcome — start from
[`templates/SKILL.template.md`](templates/SKILL.template.md) and read
[CONTRIBUTING.md](CONTRIBUTING.md). The one hard rule: every skill ships a
worked example and verification gates.

If a skill saved your agent from a dumb failure, a ⭐ helps other people
find it.

## License

MIT — see [LICENSE](LICENSE).
