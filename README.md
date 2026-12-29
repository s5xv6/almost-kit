# Agent Skills

![agent-skills demo](assets/demo.svg)

Practical playbooks for AI agents, published as plain Markdown so any agent
framework can read and adapt them. Each skill is a self-contained workflow with
verification gates, not just prompting advice.

## Skills

- [Character Edit](skills/character-edit/SKILL.md) — high-end fan/character edits with velocity curves, beat-synced impacts, masking and QA gates. Includes analysis/QA scripts.
- [TikTok Edit](skills/tiktok-edit/SKILL.md) — code-only vertical fan/showcase edits (ffmpeg + yt-dlp + Python), beat grids, captions, export QA. Includes scripts.
- [Cloned Voice Narration](skills/cloned-voice-narration/SKILL.md) — set up and verify a reference-based TTS voice, provenance, saved voice kits and finished-audio checks.
- [Creator Sponsor Outreach](skills/creator-sponsor-outreach/SKILL.md) — rank income levers, find realistic sponsor/client leads, pitch with verified proof and honest odds, track replies.
- [Digital Product Launch](skills/digital-product-launch/SKILL.md) — publish a digital product or gig: bundle audit, payout eligibility, pricing, listing fields, cover art, rejection handling.
- [Discord Server + Bot Setup](skills/discord-server-bot-setup/SKILL.md) — channels, roles, onboarding, webhooks, secret handling, hosting and live verification.
- [Multi-Agent Council](skills/multi-agent-council/SKILL.md) — free/low-cost AI assistants that wake, argue in a group and research together; brief and synthesize their debate.
- [Paid Coding Agent Prompts](skills/paid-coding-agent-prompts/SKILL.md) — write and run prompts for a paid coding agent sized to usage limits; check usage and resets without burning budget.
- [Remote Linux Desktop](skills/remote-linux-desktop/SKILL.md) — configure/fix a Linux desktop over SSH: panels, docks, performance, audio routing, game launchers, GPU memory crashes.
- [Site API Credentials Setup](skills/site-api-credentials-setup/SKILL.md) — API keys/OAuth, publishing OAuth apps, env files, verifying the running app loaded them, no secrets in chat.
- [Social First-Comment Automation](skills/social-first-comment-automation/SKILL.md) — post and pin first comments after scheduled uploads, with rechecks, duplicate guards and account-switch safety.
- [Deep Research to Improve a Skillset](skills/deep-research-skill-improvement/SKILL.md) — research across named sources and merge improvements into an existing skill in place, with enforcement verification.
- [Local Price Research](skills/local-price-research/SKILL.md) — real local prices from local listings and shops before generic estimates.

## How to use

Point your agent at a skill folder (or copy it into your agent's skills
directory) and ask it to follow that skill for the matching task. Skills are
plain Markdown with optional helper scripts; review a skill before running any
script it ships, and keep your own credentials in environment variables or a
secret store, never inside a skill file.

## License

MIT — see [LICENSE](LICENSE).
