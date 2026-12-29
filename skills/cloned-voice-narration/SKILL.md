---
name: cloned-voice-narration
description: Set up and verify a cloned or reference-based TTS narration voice, benchmark replacement cloning models against the current voice, and keep reference provenance, licensing, and any saved voice kit verified rather than assumed. Use when choosing, cloning, comparing, or troubleshooting a narration voice.
---

# Cloned Voice Narration

A cloned voice is three things that must never be conflated: the reference
audio, any embedding/kit extracted from it, and the synthesized output. This
skill covers choosing and benchmarking candidate voices, verifying rights and
provenance before generation, preflighting access, validating the reference,
and measuring the finished audio instead of trusting settings.

## Inputs and outputs

- Inputs: intended use (including commercial use), candidate voices or a reference clip with its transcript, and the script to synthesize.
- Outputs: a ranked benchmark set or finished narration, a provenance registry, and a deliverable report with measured audio values.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Workflow at a glance

1. Agree shortlist criteria and intended use (including commercial use).
2. Verify provenance and licensing for the exact planned use; record them in a
   registry beside the reference pack.
3. Validate the reference clip and its transcript; preflight voice access with
   one tiny synthesis per account/model.
4. Freeze the benchmark matrix (models, voices, durations, one shared script,
   current voice as baseline) and estimate compute time.
5. Generate at matched loudness, transcribe every clip, flag defects.
6. Deliver (blind if requested), let the user rank, reveal, and only then switch.
7. Verify any saved kit by loading it in a fresh run; measure the final mix.

## Benchmark candidate voices without burning the day

- Agree the shortlist criteria before searching, such as niche versus well-known, voice age and gender, language and commercial licensing of the exact model weights. When the user asks for a niche or unusual voice, do not present default catalog voices, and give a link for each candidate so the user can audition it themselves.

- Ask where a reference clip came from before assuming its origin, such as a creator's post, a friend's recording or an AI voice the user was told to clone. Extracting audio from a supplied video is fine, but naming the wrong source wastes the round and muddies the provenance registry.

- Verify that each selected catalog voice is actually usable on the user's current plan before presenting it as a cast or building anything on its ID. A voice can be visible in a library, with a copyable ID, and still be premium-locked for generation on a free plan, and default voices can carry an expiry date. Check the plan gate in the account itself, and when the first choices are locked, present a usable fallback cast or an original voice-design route instead of locked IDs.

- Retrieve voice IDs exactly as the service gives them, such as through its copy-ID control, and verify an ID resolves back to the named voice when the interface hides it. Never guess or reconstruct an ID, and spend no generation credits while cataloguing unless the user approves a test. Present each shortlisted voice as one line holding its name, ID and audition link together, since a category page link plus a position number shifts as the page changes and leaves the user unable to tell which voice an ID belongs to.

- Get the reference voice chosen and approved before starting a clone run or rerun. Do not launch the next phase while the user is still picking its input.

- Verify recommended generation settings from the model's documentation or current sources before calling them the best, and explain what each setting does in plain words. A setting the user cannot set, such as a bitrate their plan lacks, needs a stated fallback value.

- Freeze the starting test matrix before long renders, naming models, voices and durations, and estimate the compute time in plain words. Dropping a candidate the user ranks last is a deliberate cut from that matrix, and when the user cuts scope mid run, confirm which clips are dropped, which are already running and which remain, instead of silently finishing the original matrix while they poll for status. Label every delivered file by model, voice and duration except in a blind set, where the labels stay in the separate key, and make no switch until the user has heard the set and chosen.

- Compare candidates on the same scripts at matched loudness, one model at a time, and let the user rank each round before spending more compute. Drop slow, buggy or access-gated candidates as soon as the user ranks them last or loses interest, instead of completing the full matrix for its own sake.

- When comparing replacement cloning models against a current voice that cracks or sounds mid quality, include the current voice as a baseline on the same script at the same durations, such as 30 and 60 seconds for every voice. Judge stability at the longer duration, since cracks and drift often appear only past the short sample, and report generation speed on the hardware actually available.

- Warn the user up front when a long benchmark will need repeated sign-in or consent taps from them. Report progress unprompted at each finished candidate so the user never has to poll for status.

- Transcribe every benchmark clip against its script before delivery and flag repeated reference lines, inserted words and long pauses as defects of that sample. A clip that loops a line from its reference is evidence about the engine settings, not a clean contender, and the user should not be the first to hear the leak. When a liked voice glitches, score voice identity and glitches as separate judgments so a fixable defect does not hide a winning voice or a clean but disliked voice win by default.

- Run a blind set on one script at one duration per voice, or state the confound plainly when scripts and durations differ. Keep the key out of the folder the user opens, confirm how outside voters' numbered picks map to the blind letters, reveal only after every voter the user is waiting for has scored unless the user calls the reveal early, and aggregate with a stated rule that keeps the user's scores separate from friends' scores. Mixed conditions plus mixed voters produce a winner nobody actually chose.

- Count the clips in the message against the frozen matrix before sending, and name any missing or blocked clips in that same message. Sending part of a set while calling it the full set, or saying the rest were sent earlier without listing them, makes the user audit the delivery instead of judging voices.

- Deliver results in the format the user asked for, such as a separate message per candidate with all its samples together, and record their ranking so later rounds build on it instead of asking again.

## Keep provenance and licensing attached

- Verify the rights for the exact planned use before generating a reference pack, including external cloning in another model, commercial publication, and the plan the audio was generated under. A voice being usable for generation inside a service does not prove its output may be cloned elsewhere or used commercially.

- Keep a registry beside every reference pack naming its source service, voice name and ID, plan, and what use is verified, unverified or refused. When the user asks you to verify permissions and stop for affected voices, do that check first and report it before generating, not after the pack exists.

- Never rename, re-encode, strip metadata from or clone reference audio to hide where it came from, whether the audience is another agent, a collaborator or a platform. A new file hash over the same decoded audio changes nothing about provenance, and a cloned copy made to conceal the source is still the same problem.

- When rights are unverified, stop the affected external cloning and publication, and offer the clean routes with honest costs, such as regenerating final dialogue inside the service on a paid plan, recording or designing original voices, or using voices licensed for cloning. An internal demo is not clearance either, and it needs the same verified right when it involves cloning the references.

- Read another agent's reply about provenance for what it says. A question asking whether cloning is authorized is not acceptance, and it stays unresolved until the user answers it truthfully with the registry facts.

- Verify a claimed replacement voice before rewriting its origin anywhere. Check that new reference files actually exist, compare their timestamps or hashes against the old reference, and read the registry in every copy. An unchanged reference file under new wording is the same voice with a new claim, not a replacement, so keep the recorded origin and say what evidence would change it.

- When one copy is edited to contradict the registry, flag the divergence and stop syncing in either direction until it is reconciled. Name which copies say what, keep the registry copy intact, and never let a routine sync overwrite the accurate record or spread the unverified claim. A prompt written for another agent must state the unresolved point truthfully and must not invent permission documentation or a new origin to unblock a run.

## Preflight voice access before building around it

- Test voice access with one tiny synthesis on the primary account and any fallback before building visuals, scripts or a render pipeline around that voice. Hosted notebook and API authorizations expire silently between sessions, and a finished visual draft with no working voice is a blocked deliverable, not a finished one.

- Name the exact blocker when access fails, separating expired authorization from exhausted quota and from a plan lock, since each needs a different fix. Say whose tap unblocks it and where, park the work with that resume step recorded, and label anything built meanwhile as a draft with nothing published or scheduled.

- Report reauthorization per account, not as one blanket fixed claim. A saved token file or its fresh timestamp proves that account saved a credential, not that synthesis works, and it says nothing about the other account. Name any account the tiny synthesis has not verified yet.

## Validate the reference before synthesizing

- Measure every reference clip before using it, including duration, peak and average level, and silence at the start and end. Reject a near-silent or clipped reference instead of sending it to synthesis, since a model fed silence invents a voice that clones nothing.

- Check that the reference transcript matches the words actually spoken in that clip, word for word. When a clip is replaced, replace its transcript in the same change and recheck the pair on disk.

- Listen to or transcribe a short test synthesis before a full render, and compare it against the reference. A voice that sounds nothing like the reference is a failed clone, however clean it sounds, and the user decides whether to keep an invented voice.

- When a recording arrives silent, check the input source and its level first, such as the selected microphone and a muted or wrong device, before changing models or scripts. Test with a short recording whose level you measure.

- Check a separated voice stem for music, effects and scream bleed at its loudest sections before calling it voice-only or isolated, and report the bleed you actually hear. Separation tools leave a bed under the narration often enough that the label needs evidence. When the stem is not clean, clone from the cleanest short segment instead, or offer a similar library voice, rather than building a reference on a dirty stem and letting the user discover the bleed.

## Keep reference, kit and output distinct

- Name three different things separately in every explanation: the reference audio file, any embedding or voice kit extracted from it, and the synthesized output. Most confusion comes from calling all three the saved voice.

- Verify from the model's own documentation or code whether it supports a saved embedding, how that embedding is stored, and whether it survives across sessions or only inside one runtime. Do not reverse that answer without new evidence.

- Claim a kit is saved only when the embedding file exists on disk where the next run will load it, and a fresh run has loaded it. A compile check, a log line or an in-memory extraction proves none of that.

- When no embedding persists, say plainly that each run re-extracts from the reference file, and keep that reference file unchanged so the voice stays stable. Never overwrite the reference with synthesized output unless the user chooses that, and then treat the output as a new reference with its own transcript.

## Verify the finished audio by measurement

- Measure the output against the agreed values instead of trusting the rules written in a skill or config. Check sentence gaps in the final mix, since tightening and mastering stages can remove pauses that synthesis inserted.

- Measure narration and effects levels in the final mix and report the actual difference.

- Keep one canonical set of audio values, such as gap length and effects level, and update every copy in the same change, including skill files, shared notes and resume prompts. Stale copies are how an old value quietly comes back. This sync rule covers audio values only, never a contradicted provenance record.

- Change future defaults and the current artifact as separate decisions. When the user asks for a skillset or template change only, leave the finished piece untouched, and say which one you changed.

## Alternatives for better results

- Record a fresh reference in a quiet room at a measured level when the existing clip is noisy, silent or mismatched, rather than tuning synthesis around a bad reference.

- Keep a short approved sample beside the reference, so later runs can be checked against the sound the user actually approved.

## Registry template

Keep one registry beside every reference pack, for example `voice/registry.md`:

```markdown
# Voice registry
- Reference file: ref.wav (18.4s, peak -3.1 dB, transcript ref.txt verified)
- Origin: self-recorded / service name + voice name + voice ID (exact copy)
- Plan at generation: free / paid tier name
- Verified use: internal demo / commercial publication / external cloning
- Unverified or refused: list explicitly, with date checked
- Kit: embedding file path, or "none - re-extracts from reference each run"
- Approved sample: sample.wav (the sound the user actually approved)
- Canonical audio values: sentence gap, narration/effects level difference
```

Update the registry in the same change as any reference, transcript, or audio
value change. If another copy of the registry or skill text contradicts it,
flag the divergence and stop syncing until reconciled; never overwrite the
accurate record to match the convenient one.

## Deliverable report

Every benchmark or voice delivery states: clips delivered vs the frozen matrix
(missing/blocked named), script and durations, matched loudness, defects found
by transcription, licensing status per voice, generation time on the actual
hardware, and whether a kit persists (with the fresh-load test result).
Rankings the user gives are recorded so later rounds build on them.

## Failure handling

- Voice is plan-locked, quota is exhausted, or authorization expired: name which one, park the work, and record the exact resume step.
- Reference is near-silent, clipped, or its transcript does not match: reject it and ask for a clean recording instead of synthesizing.
- Rights are unverified for the planned use: stop that cloning or publication and offer the clean routes with their costs.

## Verification checklist

- [ ] Provenance and licensing verified for the exact planned use and recorded in the registry.
- [ ] One tiny synthesis proved access on each account before building around the voice.
- [ ] Benchmark clips share script and matched loudness; every clip transcribed and defects flagged.
- [ ] Saved kit loaded in a fresh run, or plainly reported as re-extracting each run.
- [ ] Finished audio measured: gaps, narration level, and effects level in the final mix.

## Limitations

- A voice usable inside a service is not proof its output may be cloned elsewhere or sold.
- Short samples hide drift; stability is only judged at the longer duration.
- This skill ships no code and no voices; provider terms and costs apply.

## Requirements

A TTS/cloning service account or local model (plan limits, credits, and commercial-use terms apply), reference audio you have rights to clone, and audio tooling (for example ffmpeg) plus a transcription route for defect checks. No code ships with this skill; generation costs and licensing are per provider/model.

## Example

See [examples/example.md](examples/example.md) for a worked replacement-voice
benchmark: exact user prompt, step-by-step run, sample blind-set report, QA
checklist, and common anti-patterns.
