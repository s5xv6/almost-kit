# Testing

What is tested, what the evidence is, and the exact commands to reproduce
it. Claims here match measurement; anything untested is labelled.

## Proof table

| Claim | Evidence | Reproduce it |
|---|---|---|
| A broken export is caught with specific findings | 720x1280 / -48.8 LUFS fixture FAILs on width, height, and loudness, exit 1; corrected 1080x1920 / -14.1 LUFS fixture PASSes, exit 0 | `bash skills/shorts-qa/examples/make_demo.sh` |
| Checker behavior is tested, video tests cannot silently skip | Shorts QA test suite; CI sets `SHORTS_QA_REQUIRE_FFMPEG=1` so missing ffmpeg fails loudly instead of skipping to green | `SHORTS_QA_REQUIRE_FFMPEG=1 python3 -m unittest discover -s skills/shorts-qa/tests -v` |
| Storyboard validator works | Storyboard checker test suite | `python3 -m unittest discover -s skills/edu-explainer-storyboard/tools -p 'test_*.py' -v` |
| Council records validate and render | Council record test suite, plus the shipped real naming record and its rendered report | `python3 -m unittest discover -s skills/multi-agent-council/tools -p 'test_*.py' -v` |
| Correction mode fixes a broken export and revalidates it | Synthetic 720x1280 / 24 fps / -48.75 LUFS fixture FAILs with 4 errors and 1 warning; corrected file PASSes at 1080x1920 / 30 fps / -13.95 LUFS | [Case study](case-study.md#reproduce-it) |
| Repo structure, links, and secret formats are checked | Validator passes on all 16 skills | `python3 scripts/validate_skills.py` |
| Documentation links and anchors resolve | Link checker passes on README, docs, and top-level guides | `python3 scripts/check_doc_links.py` |
| Skills install through the standard route | `npx skills add s5xv6/almost-kit` discovers and installs 16/16 (install-format compatibility, not per-agent workflow testing) | `npx skills add s5xv6/almost-kit` |
| The Three.js example scenes render | Headless Chromium captures with deterministic `seek(t)` frames; three example scenes ship in this release | Open a scene from [examples](examples.md) |

CI runs a Linux, Windows, and macOS matrix (Python 3.12 on
every OS). Each job runs the validator, the doc link checker, and the
council, storyboard, and Shorts QA test suites, with ffmpeg installed per
OS (apt on Linux, Homebrew on macOS, Chocolatey on Windows) and
`SHORTS_QA_REQUIRE_FFMPEG=1` so video tests cannot skip silently. The
bash demo script runs on Linux and macOS only; Windows coverage is the
Python checker and its tests. All three jobs passed for the
v2.0.0 release commit; check the badge for the current state.

## What the demo proves

`make_demo.sh` generates two synthetic clips and gates both. The broken
fixture must FAIL with the specific findings (width 720, height 1280, a
loudness finding with measured LUFS below -30) and exit 1. The corrected
fixture must PASS in human and `--json` modes, with `ok` true, no errors,
and dimensions exactly 1080x1920. The script asserts the findings, so a
crash can never fake a rejection, and generation failure aborts instead
of reusing stale files. The demo refuses an output directory containing
anything but its own artifacts, so it can never delete your files. Note
the two runs are different: `make_demo.sh` is the two-fixture demo
above, while the README demo GIF shows the V2 correction case study
(broken fixture, `--fix --dry-run` plan, correction, revalidation),
with terminal lines abridged to findings. See the
[case study](case-study.md).

## Negative controls

A checker that only passes good files proves little. The launch gates in
[CONTRIBUTING.md](../CONTRIBUTING.md#launch-gates-no-false-pass) require
that a missing input file, a corrupt or truncated video, and
ffmpeg/ffprobe absent from PATH each produce a clear error and a
non-zero exit: never a PASS, and never a traceback presented as a
verdict. Where a check cannot run, the output says so; it does not imply
the check passed. The same rule applies to the new modes: a profile,
batch, or compare run that cannot measure a file reports that file as
not checked, not as passed.

## What is not tested

- Each playbook workflow running end to end inside each agent. Install
  discovery is tested; agent behavior is not.
- macOS and Windows beyond what the CI matrix exercises. Linux is the
  locally tested system, and the bash demo does not run on Windows; see
  [compatibility](compatibility.md).
- The Three.js scenes in CI. They were captured headless locally; CI has
  no browser step.
- Live platform behavior (scheduler caps, pin support, marketplace
  rules). Those change without notice, which is why the playbooks verify
  them live instead of trusting this repo.

The rule for the whole repo: delay rather than ship a false PASS. See
[limitations](limitations.md) for the checks no test here can make.
