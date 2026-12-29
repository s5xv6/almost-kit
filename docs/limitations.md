# Limitations

Honest limits, in one place. If a claim in this repo ever reads stronger
than this page, this page wins and the claim is a bug.

## Shorts QA

- Caption safe-zone is checked from your spec fields, not from burned-in
  pixels. Text can still sit under platform UI in the rendered frame.
- Integrated loudness is one number for the whole file. It does not prove
  there is no brief silent segment.
- fps is average container metadata, not a full-decode constant-frame-rate
  validation. A variable-frame-rate file can report a clean average.
- Defaults (1080x1920, 30fps, -14 LUFS) and any saved profile are
  configurable workflow targets, not platform requirements. A PASS means
  "matches your targets", not "the platform will promote it".
- Correction guidance tells you what to change; it does not re-render
  your video or prove the fix. Re-run the checker on the new export.
- Batch mode reports per file. Read the per-file results; a batch summary
  is not a PASS for every file in it.
- Compare mode shows how two versions differ on the measured checks. It
  cannot judge which version is creatively better.
- Probe and decode checks catch missing, truncated, and many corrupt
  files, but they cannot prove all corruption is absent. A file can
  probe clean and still glitch on a platform encoder.
- It complements watching the video once; it does not replace it. Hook
  quality, pacing, framing, and whether the joke lands are not measured.

## Three.js Short Scene

- Scenes load Three.js from a CDN. Without internet or a local copy of
  the library, the page does not render. It is not fully offline.
- The three example scenes are starting points with procedural geometry,
  not finished production assets, and they are not browser-tested in CI.
- Deterministic `seek(t)` proves a frame is reproducible. It does not
  prove the scene reads well at phone size; look at the capture.

## Multi-Agent Council

- The council utility supports seat checks and run records. It cannot
  give a member a wake-up route, persistent identity, or internet access
  the member does not have. A manual member stays manual.
- Council output is argument, not evidence. Member claims still need
  verification, and honest odds are estimates, not guarantees. No option
  a council ranks comes with promised income.

## The playbooks

11 of the 16 skills are Markdown playbooks. Their gates are instructions
an agent can ignore, not enforcement. A playbook can require an approval
step, a live re-check, or a verification checklist, but nothing in this
repo forces an agent to follow it. The executable checkers are the parts
with tests; see [testing](testing.md).

Playbook-specific limits are stated in each skill. The recurring ones:

- Platform rules, scheduler caps, marketplace eligibility, and provider
  plan limits change without notice. Verify live; this repo can be stale.
- Rights are yours to confirm: music, footage, voices, fonts, and
  third-party code. A workflow here does not clear them.
- Nothing here guarantees income, sales, sponsor replies, or platform
  approval. Where a skill gives odds, they are judgment, not data.
- Secret handling rules reduce risk; they do not make a leaked secret
  safe. Rotate anything that was exposed.

## Compatibility limits

Install discovery through `npx skills add` is tested. Each workflow
running end to end inside each agent is not. macOS and Windows are
covered by CI only, not by local use. Full detail in
[compatibility](compatibility.md).
