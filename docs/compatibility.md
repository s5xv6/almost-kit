# Compatibility

Stated the way it was tested. "Installs" and "works end to end" are
different claims, and this page keeps them separate.

| Surface | Status |
|---|---|
| Codex | Install tested 2026-12-30: `npx skills add s5xv6/almost-kit -y --agent codex` copied 16/16 into `.agents/skills/`, the documented Codex project path (personal: `~/.agents/skills/`). Format verified: every SKILL.md has spec-clean `name` matching its folder and `description` under 1024 chars. Running workflows inside Codex: untested end to end here. |
| Claude Code | Install tested: `--agent claude-code` copied 16/16 into `.claude/skills/`, the documented project path (personal: `~/.claude/skills/`). Same format verification. Execution inside Claude Code: untested end to end. |
| OpenCode | Install tested: `--agent opencode` copied 16/16 into `.agents/skills/`, a documented OpenCode compatibility source (native: `.opencode/skills/`, global `~/.config/opencode/skills/`, also reads `.claude/skills/`). Execution inside OpenCode: untested end to end. |
| Antigravity | Install tested: `--agent antigravity` copied 16/16 into `.agents/skills/`, the documented workspace path for Antigravity App, CLI, and IDE. Personal path `~/.gemini/config/skills/` is documented for all three surfaces but was not tested here; legacy `.agent/skills/` also documented. Note: Antigravity scans one level deep, which matches this layout. Execution inside Antigravity: untested end to end. |
| Cursor, Copilot, Gemini CLI | Same SKILL.md format per vendor docs; not individually install-tested in this pass. Rules-file fallbacks untested. |
| Operating system | Tested: local Linux. CI passes on Linux, Windows, and macOS: validator, doc links, and the council, storyboard, and Shorts QA suites with ffmpeg installed per OS (apt, Chocolatey, Homebrew). The bash demo runs in CI on Linux and macOS only. `make_demo.sh` needs bash (WSL or Git Bash on Windows); `python3` may be `python` or `py` there. |
| Python | 3.9+ stated, 3.12 tested in CI. Shorts QA (including profiles, batch, and compare), the storyboard checker, and the repo scripts are standard library only, no pip dependencies. |
| ffmpeg / ffprobe | Required for Shorts QA video checks and the edit skills. Spec-only and caption-only Shorts QA runs work without it. |
| Node.js | Only for the `npx skills add` install route. Not needed to run any checker. |
| Browser | Needed for the Three.js example scenes (modern browser; Three.js loads from a CDN, so internet or a local copy is required) and for playbook steps that work in a live account. The scenes are not browser-tested in CI. |
| Agent without shell or browser | Markdown is readable; executable checkers, edit scripts, and live-account steps are unsupported. |

## Per-skill outside requirements

Installing a skill installs Markdown (and any helper scripts in its
folder). It does not install the tools, accounts, or rights the workflow
needs. Each skill lists its own requirements; the common ones:

- **Video and audio skills** need ffmpeg/ffprobe. Character Edit also
  needs yt-dlp, NumPy/SciPy for music analysis, OpenCV for compositing
  steps, and a bold font file on the render machine. TikTok Edit needs
  yt-dlp for sourcing, and Pillow only for its optional motion-graphics
  fallback.
- **Cloned Voice Narration** needs a TTS or cloning service account or a
  local model, reference audio you have rights to clone, and a
  transcription route for defect checks. Plan limits and commercial-use
  terms are per provider.
- **Creator business skills** need web research access and the relevant
  accounts (platform insights, a marketplace or store, a payout method
  you actually hold). Identity verification and payout eligibility vary
  by store and country.
- **Social First-Comment Automation** needs platform accounts plus a
  scheduler or official API route per platform, each with its own queue
  and rate caps. Pin and first-comment support differs per platform and
  surface and must be verified live.
- **Multi-Agent Council** needs two or more assistant accounts or
  services that pass the wake, persistence, and internet gates, plus a
  bridge between them. Free tiers and country or phone limits vary.
- **Discord Server + Bot Setup** needs a Discord account with server
  admin rights, a bot application, and an always-on host if the bot must
  stay online. No bot code ships with the skill.
- **Remote Linux Desktop** needs SSH access to your own Linux machine
  and you available to run sudo installs yourself.
- **Site API Credentials Setup** needs accounts with each API or OAuth
  provider and access to the env or settings surface the deployed app
  actually reads.
- **Paid Coding Agent Prompts** needs a paid coding-agent plan whose
  usage windows and reset rules you verify from the vendor. The skill
  sizes prompts; it does not grant usage.

See [limitations](limitations.md) for what compatibility does not
guarantee, and [testing](testing.md) for how the tested rows were proven.
