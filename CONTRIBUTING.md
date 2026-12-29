# Contributing

New skills and improvements are welcome. The bar here is simple: a skill must
be a workflow an agent can actually run and verify, not prompting advice.

## Adding a skill

1. Copy `templates/SKILL.template.md` to `skills/<your-skill>/SKILL.md`.
   Folder name is kebab-case; frontmatter `name` must match it exactly.
2. Write the workflow: when to use it, inputs, steps, hard rules, and how the
   agent verifies the result before claiming success.
3. Add `skills/<your-skill>/examples/example.md`: one realistic worked
   example (scenario, the prompt, the run, a sample deliverable, QA checklist,
   common failure). Use plausible example numbers and label them as examples.
4. Link the example from `SKILL.md` and add a row to the README table.
5. Run the validator - it must pass:

   ```bash
   python3 scripts/validate_skills.py
   python3 scripts/check_doc_links.py
   ```

## Rules

- **No secrets, ever.** No tokens, keys, webhooks, passwords, or personal
  account IDs. Placeholders only (`<YOUR_API_KEY>`). The validator scans for
  common secret formats, but that's a safety net, not permission to be sloppy.
- **No personal data.** No real names/handles of private people, no chat logs,
  no screenshots of private accounts.
- **Verification gates are mandatory.** Every skill must say how the agent
  checks its own work (a QA script, a live re-read, a checklist with pass/fail)
  and must forbid claiming success without that check.
- **Honest limitations.** If a step needs a paid plan, a manual click, or a
  human approval, say so in the skill instead of papering over it.
- Helper scripts are welcome (Python preferred, stdlib where possible).
  Document how to run them and what a passing run prints.

## Improving an existing skill

Small, focused PRs land fastest: a fixed dead link, a sharper QA gate, a
better example. If you change behavior, update the example to match.

## Launch gates (no false PASS)

The flagship tool's whole pitch is that it catches what agents claim is
fine. A demo or test suite that silently skips, or accepts a generic
crash as an expected FAIL, destroys that reason to exist. So the rule
for this repo is: **delay rather than ship a false PASS.** Dates,
deadlines, and star targets never override these gates. Any item
failing means the fix is narrow and the full gate reruns.

Before any public launch post or release announcement:

1. **ffmpeg-present tests, no silent skips.** CI and the local launch
   run set `SHORTS_QA_REQUIRE_FFMPEG=1`, so missing ffmpeg/ffprobe
   fails loudly instead of skipping video tests. Record the test count,
   the skip count (must be 0 for video tests), and the ffmpeg, ffprobe,
   and Python versions used. A green suite with skipped video tests is
   not a verified demo.
2. **Specific findings asserted, not just exit codes.** In a fresh
   empty output directory, `make_demo.sh` must show: the good fixture
   exits 0 in human and `--json` modes, JSON parses, `ok` is true,
   errors empty, dimensions exactly 1080x1920; the broken fixture
   exits 1 in both modes, `ok` is false, and the errors contain the
   specific expected findings (width 720, height 1280, and a loudness
   finding with measured LUFS below -30). Generation failure aborts
   immediately; stale files can never fake a result.
3. **Negative controls.** Missing input file, corrupt or truncated
   video, and ffmpeg/ffprobe absent from PATH each produce a clear
   error and a non-zero exit - never a PASS, never a traceback
   presented as a verdict. Where a check cannot run, the output says
   so; it does not imply the check passed.
4. **Claims match measurement.** README, repo description, and launch
   copy claim only what the gate proved: no "dependency-free" (ffmpeg
   is required for video checks), defaults described as configurable
   workflow targets not platform requirements, fps described as average
   container metadata, caption safe-zone described as spec-field
   checking not pixel detection, install compatibility described as
   format discovery not per-agent end-to-end testing, platform coverage
   stated as tested (Ubuntu CI plus local Linux) with macOS and
   Windows labelled untested until tested.
5. **Fresh-clone install proof.** From a clean directory: `npx skills
   add s5xv6/almost-kit` discovers and installs all 16 skills; the
   single-skill form (`--skill shorts-qa`) works; the checker runs
   from the cloned path shown in the README, copy-pasted exactly.
6. **Demo honesty.** Any demo GIF, video, or screenshot shows a real
   run with fresh measured output on synthetic fixtures, requirements
   stated (Python 3 plus ffmpeg), and no pre-rendered or fabricated
   PASS. The broken fixture's faults map only to checks the tool
   actually runs.
7. **Delay rule.** If any criterion fails, or a false PASS is found at
   any point including after a soft launch, promotion stops, the
   failure is fixed narrowly, criteria 1 to 5 rerun in full, and
   launch dates move. No post is scheduled against an unverified
   build.
