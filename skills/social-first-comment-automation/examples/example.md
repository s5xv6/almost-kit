# Example: Twice-daily shorts, a scheduler cap, and pinned first comments

> All names, numbers, times, and post IDs below are illustrative examples, not real accounts or posts.

## Scenario

A creator posts short videos twice a day (08:00 and 21:00 local time) to three platforms - a video platform (call it Platform A), a photo/video app (Platform B), and a short-video app (Platform C) - through a third-party scheduler on a free plan. Every post should get a short first comment in the creator's voice, pinned where the platform allows it. The free plan turns out to allow only **one post per channel per 24 hours on Platform C**, so the 21:00 slot there has been silently failing, and last night's 21:00 post went out late by hand with no comment at all.

## Exact prompt the user gives the agent

> "Schedule tomorrow's two videos (08:00 and 21:00 my time) on all three platforms with the usual pinned first comment. Also check why the 21:00 post on Platform C keeps failing, and last night's late post never got its comment."

## Step-by-step expected run

1. **Inventory before promising anything.** Check sign-in state per platform, which account is signed in, the scheduler's current queue, and the plan limits: total queued posts per channel *and* per-platform rolling caps. Do the cadence arithmetic: 2 posts/day into a 1-per-24-hours cap on Platform C breaks the second slot every day, even though the queue accepts both entries.

2. **Audit the whole queue, not just tomorrow.** Entries already queued days out can be set to fail when two posts land inside one rolling window. Report which entries are fine, which are doomed, and which are missing - a missing entry and a doomed entry need different fixes.

3. **Route only the overflow.** Keep the working 08:00 slot on Platform C in the scheduler untouched. Route only the 21:00 Platform C slot through that platform's native scheduler (or its official API). Verify the native entry exists and is scheduled first, *then* delete the scheduler duplicate, and record which route owns each slot so the next run does not requeue it.

4. **Verify first-comment and pin support per platform and surface** before asserting what will happen - app vs web vs API vs scheduler differ. Example findings: Platform A pins via API; Platform B pins via the scheduler's first-comment feature; Platform C accepts a comment but pinning is app-only. Report that ceiling plainly and offer the choices: comment-only, a manual pin tap in the app, or retry later. Do not call a posted comment a pinned comment.

5. **Stage media where the scheduler can reach it.** Upload both video files and finish the queue entries while the user's machine is online. A ready manifest on a PC that sleeps is not a scheduled post. If staging is impossible yet, say "not scheduled yet", name the blocker, and set a retry with a deadline well before the slot.

6. **Verify each queue entry per channel** after scheduling: post ID and due time in the user's timezone, reported per platform. Also read back visibility - an upload with a future publish time is private until then, however live the link looks; never start pinning against a private post.

7. **Catch up the off-slot post.** Last night's late manual post has no handled comment. Check its existing comments first (never post a second automated comment on a post already covered, and if the scheduler already posted a first comment, pin that one instead of posting another). Post the comment, pin where supported, and log it as handled so the next scheduled run does not duplicate it.

8. **Recheck after publish time on a ladder, not once.** For each slot, recheck at roughly +15 and +35 minutes, looking back at least a couple of hours, and cross-check the public channel page if the connector view shows nothing. Mark a slot covered only when the comment/pin is observed in place. Check existence per platform: a post can be live and pinned on two platforms while its entry on the third was never created - report never-created vs failed vs late as distinct states, prepare the catch-up without publishing, and let the user choose same-night vs next slot.

9. **Record the cap exception** in the publishing notes in the same turn: "Platform C 21:00 goes via native scheduler (free plan = 1 post/channel/24h); 08:00 stays in the main scheduler." An absolute "always use the scheduler" rule with no exception sends the next run straight back into the cap.

## Sample deliverable / report

> **Tomorrow scheduled; Platform C cap found and routed around. All times your timezone.**
>
> | Slot | Platform | Route | Entry ID (example) | First comment |
> |---|---|---|---|---|
> | 08:00 | A | Scheduler | `a_8f31` | Will post + pin via API |
> | 08:00 | B | Scheduler | `b_8f32` | Scheduler first comment, then pin |
> | 08:00 | C | Scheduler | `c_8f33` | Comment only - pin is app-only on C |
> | 21:00 | A | Scheduler | `a_9c04` | Will post + pin via API |
> | 21:00 | B | Scheduler | `b_9c05` | Scheduler first comment, then pin |
> | 21:00 | C | **Native scheduler** | `c_9c06` | Comment only - pin is app-only on C |
>
> - **Why 21:00 on C kept failing:** your free plan allows 1 post per channel per 24 hours on Platform C. The queue accepted both entries; the second was doomed at publish time. I audited the next 5 days: 4 more doomed 21:00 entries on C, now moved to the native scheduler; duplicates deleted after each native entry verified. All other slots untouched.
> - **Last night's late post:** comment posted and pinned on A and B; on C the comment is posted - pinning there needs one tap in the app: open the post, long-press the comment *"ok but which one are you picking?"*, tap Pin. Logged as handled, so automation won't duplicate it.
> - **Comment text used (all platforms, your format):** "ok but which one are you picking?"
> - **Rechecks set** for 08:15/08:35 and 21:15/21:35. A slot counts as covered only when I see the pin in place; if a post is missing on any platform I'll alert you rather than report success.
> - Queue runway: 9 of 10 free-plan slots used after tomorrow - refill point is tomorrow evening.

## QA / verification checklist

- [ ] Sign-in and account identity checked per platform before the run; primary account still signed in afterward.
- [ ] Scheduler limits checked both ways: total queue cap per channel and per-platform rolling-window caps, against the actual posting cadence.
- [ ] Whole existing queue audited for doomed entries, not only the next slot.
- [ ] Overflow routed only where needed; native entry verified before the scheduler duplicate was deleted; slot ownership recorded.
- [ ] First-comment/pin support verified per platform *and* surface; reported as posted vs pinned vs comment-only, exactly.
- [ ] Existing comments read before posting - no duplicate automated comment; scheduler-posted comment pinned rather than reposted.
- [ ] Media staged where the scheduler can reach it; "scheduled" claimed only with a verified entry ID and due time per channel.
- [ ] Visibility read back per channel (uploaded / private / scheduled / public are distinct states).
- [ ] Recheck ladder set after publish time; slot marked covered only when the pin is observed; missing post alerts instead of silent success.
- [ ] Off-slot/manual posts caught up and logged as handled.
- [ ] Cap exception written into the publishing notes in the same turn.

## Common failure / anti-pattern

**One check, a few minutes after the slot, reported as coverage.** The agent checks once at 21:05, the connector view has not surfaced the post yet (or the Platform C entry was never created), finds nothing, and reports "all covered" - so the post sits unpinned all night, or never existed at all. The fix is the recheck ladder (+15/+35 minutes, looking back hours, cross-checking the public page) and per-platform existence checks that distinguish never-created from failed from late. Closely related: calling a private scheduled upload "live" because the link opens, posting a second comment because nobody checked for the scheduler's own first comment, and migrating every slot to a new route when only one overflow slot was blocked.
