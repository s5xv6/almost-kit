# Examples

Every skill ships one worked example: the scenario, the prompt, the full
run, a sample deliverable, a QA checklist, and the common failure to
avoid. Numbers in examples are plausible sample numbers, labelled as
examples, unless a checker produced them.

## Run the flagship demo first

```bash
git clone https://github.com/s5xv6/almost-kit.git
cd almost-kit
bash skills/shorts-qa/examples/make_demo.sh
```

Two synthetic clips are generated and gated: the broken one FAILs with
specific findings, the corrected one PASSes. That is the two-fixture
demo. The README demo GIF below is a different run: the V2 correction
case study, where a broken fixture is corrected and revalidated. Then use profiles for a repeat setup, correction
guidance on a failed check, batch mode over a folder of exports, and
compare mode on two versions of one file. See the
[Shorts QA example](../skills/shorts-qa/examples/example.md).

## Demos

Three demos, each built from real output. The Shorts QA and council demos
show verbatim tool output and record text; the Three.js demo is a montage
of the shipped scene previews.

### Shorts QA V2: broken export to corrected PASS

![Shorts QA V2 demo](../assets/shorts-qa-v2-demo.gif)

A synthetic broken fixture (720x1280, 24 fps, 44.1 kHz, -48.8 LUFS)
FAILs with 4 errors and 1 warning. `--fix --dry-run` shows the correction
plan without executing anything, `--fix --yes` writes `broken_fixed.mp4`
and revalidates it, and the corrected file PASSes the same gate at
1080x1920, 30 fps, -13.9 LUFS. Video:
[assets/shorts-qa-v2-demo.mp4](../assets/shorts-qa-v2-demo.mp4). Full
before/after table and why the fixture is synthetic:
[case study](case-study.md).

Reproduce the run (fixture generation plus every command) from the
[case study reproduction steps](case-study.md#reproduce-it). The demo
frames were composed from that run's captured terminal output, abridged
to findings.

### Three.js Short Scene: three example scenes

![Three.js Short Scene demo](../assets/threejs-demo.gif)

Gear assembly, exploded diagram, and cross-section, each shown at its
three camera presets. These are the shipped preview captures, not new
renders. Video: [assets/threejs-demo.mp4](../assets/threejs-demo.mp4).
Run a scene yourself:

```bash
python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
# then open http://localhost:8000/gear-assembly.html
# (also exploded-diagram.html and cross-section.html)
```

### Multi-Agent Council: a real disagreement, kept in the record

![Multi-Agent Council demo](../assets/council-demo.png)

A sanitized record of the real debate that named this repo. Friday
proposed ExportGuard, Jarvis objected on verified collision evidence,
Friday withdrew it and proposed the hybrid that was adopted, and one
disagreement (does the two-name hybrid confuse newcomers?) was left
unresolved with a revisit trigger instead of being smoothed over. One
seat was absent, so the record status is degraded and says so.

Reproduce the record handling:

```bash
python3 skills/multi-agent-council/tools/council_record.py validate \
  skills/multi-agent-council/examples/operation-100-stars-naming.json
python3 skills/multi-agent-council/tools/council_record.py report \
  skills/multi-agent-council/examples/operation-100-stars-naming.json
```

The report command renders the decision report shipped beside the record:
[operation-100-stars-naming-report.md](../skills/multi-agent-council/examples/operation-100-stars-naming-report.md).

## Flagships

- [Shorts QA](../skills/shorts-qa/examples/example.md) - gating an export
  before publishing, with the sample spec and captions beside it.
- [Three.js Short Scene](../skills/threejs-short-scene/examples/example.md) -
  a worked scene run. This release ships three example scenes; open one
  in a browser (Three.js loads from a CDN) or serve the folder:

  ```bash
  python3 -m http.server 8000 --directory skills/threejs-short-scene/examples
  # then open http://localhost:8000/scene.html
  ```

- [Multi-Agent Council](../skills/multi-agent-council/examples/example.md) -
  briefing a council, the challenge round, and the honest-odds synthesis,
  with the council utility supporting seat checks and the run record.

## Video and audio

- [Edu Explainer Storyboard](../skills/edu-explainer-storyboard/examples/example.md) -
  a full storyboard with its JSON spec and validator output.
- [Character Edit](../skills/character-edit/examples/example.md) - a
  22-second personal hero edit, step by step.
- [TikTok Edit](../skills/tiktok-edit/examples/example.md) - a 28-second
  phonk velocity edit for posting.
- [Cloned Voice Narration](../skills/cloned-voice-narration/examples/example.md) -
  a replacement-voice benchmark with a blind set.

## Creator business

- [Creator Sponsor Outreach](../skills/creator-sponsor-outreach/examples/example.md) -
  a first sponsor batch for a small channel.
- [Digital Product Launch](../skills/digital-product-launch/examples/example.md) -
  auditing a bundle and building the listing.
- [Local Price Research](../skills/local-price-research/examples/example.md) -
  part-only versus installed local prices, with bait and stale posts
  excluded.

## Agents and automation

- [Paid Coding Agent Prompts](../skills/paid-coding-agent-prompts/examples/example.md) -
  sizing a run against usage windows before spending them.
- [Deep Research to Improve a Skillset](../skills/deep-research-skill-improvement/examples/example.md) -
  merging researched rules into an existing skill and updating its QA
  enforcer.
- [Social First-Comment Automation](../skills/social-first-comment-automation/examples/example.md) -
  a twice-daily channel hitting a scheduler cap, and the overflow route.

## Systems and setup

- [Discord Server + Bot Setup](../skills/discord-server-bot-setup/examples/example.md) -
  structure, roles, onboarding, and live verification.
- [Remote Linux Desktop](../skills/remote-linux-desktop/examples/example.md) -
  fixing a desktop over SSH and proving it live.
- [Site API Credentials Setup](../skills/site-api-credentials-setup/examples/example.md) -
  wiring a self-hosted dashboard to two accounts without secrets in chat.

Back to the [README](../README.md), or see
[case study](case-study.md), [architecture](architecture.md),
[testing](testing.md), and [limitations](limitations.md).
