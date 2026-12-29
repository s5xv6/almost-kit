---
name: social-first-comment-automation
description: Schedule social posts and automate the first/pinned comment per platform - verify feature support per surface, respect scheduler queue and rate caps, recheck after publish time, avoid duplicates, and add accounts or platforms without losing the primary session or breaking the queue.
---

# Scheduled Publishing, First Comment and Pin Automation

Schedule social posts and automate the first or pinned comment per platform, without duplicates, missed slots, or losing the primary account session. Done means the comment or pin was observed in place on each platform, reported per destination.

## Inputs and outputs

- Inputs: channels and accounts, posting slots and cadence, comment format per channel, media and metadata, and the scheduler or API route per platform.
- Outputs: verified queue entries per channel, observed first comments or pins, and a per-platform state report.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Verify support per platform and surface first

- Verify first-comment, pin and comment-poll support separately for each platform and each surface before asserting a feature does or does not exist, or building automation on it. These features change often and differ between the mobile app, the web composer, the API and third-party schedulers, so a feature missing on the web may exist in the app, and a feature that exists in the app may be impossible to automate from the web.

- Check current platform documentation or recent dated sources, then confirm in the live interface on the user's own account and an actual post. Report the result per platform and surface, naming what was actually seen, instead of one blanket claim for all networks.

- Check sign-in and current state on every platform before promising an automated run. The newest post may already carry a comment or pin the user added by hand, so read existing comments first and never post a second automated comment on a post already covered.

- Keep an automated first or pinned comment short and human, in the creator's own voice, usually one short sentence or question. A long polished comment, especially one with em dashes, reads as automated, however good its engagement logic is. Use a longer detailed comment only when the user has approved that style.

- Report each destination separately with the exact text posted and which action actually happened there, such as posted, pinned, poll created or plain comment only. A posted comment is not a pinned comment, and a fallback is not the feature the user asked for.

- When a feature turns out to be app-only or a surface is broken, stop hunting for web workarounds and put the manual fallback in the visible reply itself, with the exact text for each post and the exact tap steps, so their part takes seconds. Saying only that it needs the app drops the prepared texts the user then has to ask for. Name the automation ceiling plainly and let them choose comment-only, the manual tap or a later retry.

- Distinguish a broken surface from a signed-out account before asking for a login. A Page can be signed in and readable in a business or management surface while the main site errors on every route, and in that state another login card fixes nothing. Report which surface showed what, leave the prepared comment texts with the user, and retry the broken surface later instead of re-asking for credentials.

- Test the automation on one live post before scheduling it, and make scheduled runs fail loudly to the user when a platform interface changes, rather than silently skipping the pin or poll.

## Land the schedule before calling it scheduled

- Stage the media file, manifest and metadata where the scheduling route can actually reach them before the user goes offline or to sleep. A ready manifest is not a scheduled post when the only copy of the video, the keys or the publishing script sits on a PC that may sleep or drop off the network.

- Finish the upload and queue entry while that machine is online, or move a copy to a place the scheduler can reach. When neither is possible yet, say plainly that it is not scheduled yet, name the blocker, and set a retry with a deadline well before the slot that escalates to the user if it is still blocked.

- Check the scheduler limits before promising a slot, including queued posts per channel on the current plan, how many days of runway that leaves at the posting cadence, and account type requirements such as a business or creator account for auto-publish. Name the refill point when the queue cap is close.

- Check per platform and per channel rate caps separately from the total queue cap, including rolling window limits such as one post per channel per 24 hours on a free plan. Do the cadence arithmetic before migrating or queueing days of posts, because a two a day channel breaks on a one a day platform cap even when the queue itself accepts every entry.

- Audit the whole existing queue against those caps, not only the next slot. Entries already queued can be set to fail days later when two posts land inside one rolling window, and a missing entry and a doomed entry need different fixes.

- When a cap blocks one slot, route only the overflow slot through the platform native scheduler or its official API and leave the working slots untouched. Verify the native entry first, then delete the scheduler duplicate, and record which route owns each slot so the next run does not requeue it.

- When the user reports a scheduler limit you missed, check the live queue and plan limits before asking them to prove it with a screenshot. Own the missed cap in one line, then present the audit and the overflow route.

- Record a cap exception in the publishing skillset in the same turn the route changes, with its prerequisites such as a separate OAuth authorization per channel. An absolute always use this scheduler rule with no exception sends the next run straight back into the cap, and the user should not have to ask whether the skillset was updated.

- Verify the queue entry per channel after scheduling, with its post ID and due time in the user's timezone, and report each channel separately. An accepted manifest, a dry run or a retry job is none of those.

- Read back visibility and publish time per channel after every upload, and report uploaded, private, scheduled and public as distinct states. An upload route that sets a future publish time leaves the post private until then, however live the returned link looks, so never call a private scheduled post live and never start pinning against it.

- When the user asks to post now, a future publish time is not now. Set immediate public visibility, or name the exact delay and get approval for it before submitting, checking the timezone conversion in the upload arguments rather than assuming the tool used local time. If the user makes the post public by hand, recheck visibility before any comment or pin step.

- Never schedule the same episode in the old and the new scheduler during a migration. Keep the old queue running until a test post through the new route has actually landed.

- When the scheduler itself posts a first comment, pin that existing comment instead of posting a second one. Check for it before the comment automation runs, since the two systems can otherwise duplicate each other.

## Recheck after publish time instead of checking once

- Never treat one check a few minutes after the slot as coverage. A post can be live but not yet visible in the surface you checked, and a connector view can lag the public page, so a single early check that finds nothing and stops will miss real posts.

- Recheck on a short ladder after publish time, such as about 15 and 35 minutes later, adapted to how late that platform usually surfaces posts. Each recheck looks back at least a couple of hours, not only at posts from the last few minutes.

- Cross-check the public channel page when the connector or logged-in view says nothing is there but a post was expected at that slot. Report which surface actually showed the post.

- Mark a slot covered only when the comment or pin was observed in place, or the post is logged as handled by hand. When every recheck finds no post and one was expected, alert the user rather than reporting a silent success.

- After publish time, check existence per platform, not only per slot. A post can be live and pinned on two platforms while its entry on a third was never created at all, which is neither a scheduler error nor a delay. Verify in the scheduler whether that channel entry exists, report never created versus failed versus late as the distinct states they are, and confirm the rest of the queue did not shift.

- Prepare the catch-up for a never-created entry without publishing it, and let the user choose between a same-night catch-up and the next regular slot. After a catch-up publishes, verify the post and its comment on that platform and check no duplicate appeared.

- Apply a timing fix to every sibling job in the same turn, for every channel and slot, and verify each updated definition. The same early-check flaw usually sits in all of them, so fixing one channel leaves the next channel to miss its post the same day.

## Match each channel's format and catch off-slot posts

- Record the comment format per channel, not one style for every account. One channel may want a short casual question while another wants an in-universe format with its own numbering, and applying the wrong channel's style is a visible mistake. A channel's recorded format wins over the default short and casual style above.

- When the user gives example comments, copy their structure exactly, including numbering that follows the episode or post number. Update the scheduled jobs and any format notes in the same turn, then confirm the new format back with one example.

- Do not assume a post is due today from the usual cadence. Check the scheduler or queue, or ask once, because the user may have stretched episodes across several days when production is slow. Repeating a missing-episode alert after that is noise.

- Treat a post published outside the automation slots as missed work, not finished work. A run that only checks posts from the last hour will skip a late-night post forever, so add a catch-up check for the newest post that has no handled comment or pin yet, whatever its age.

- Log a post as handled even when the comment or pin was done by hand outside the automation. The log is what stops the next scheduled run from posting a duplicate.

- Check feature eligibility on a new channel before promising a pin. Pinning can require phone verification or intermediate channel features, so confirm eligibility in the live interface first, and offer the user a browser takeover to enter their own number instead of asking for the number in chat.

- When verification or eligibility blocks the pin after the comment is already posted, retry pinning that existing comment once the block clears. Never post a second copy of the comment to get a fresh pin attempt.

## Add a second account without losing the first

- Inventory which account is signed in on each platform before adding another one, and name the primary account that must stay signed in. Adding a secondary channel never justifies sacrificing the primary session.

- Confirm the isolation route in the live interface before touching sign-in, such as a platform account switcher, a separate browser profile the browser actually offers, or a connector that holds both accounts. Do not promise an extension, second browser or profile route until you have verified it exists in the browser you control.

- Never log out the primary account to add a secondary one without the user's explicit yes after naming the restore cost. Restoring can need codes that do not arrive, QR scans, or a phone screen the user cannot fully read, so a logout is not a reversible step just because a password exists.

- Verify which handle each sign-in method maps to before entering it. A Google, Apple or email sign-in can land on a personal account instead of the channel account the user meant, and a saved password can be rejected, so check the destination account name on screen before committing.

- When a platform cannot hold both accounts, say so early and offer the real choices, such as skipping that platform for the secondary account, manual comments from the phone, or swapping sessions only with the user's approval each time. Let the user pick the tradeoff instead of discovering it mid-restore.

- After any account change, verify the primary account is still signed in and able to post before scheduling automation for either account. Report each platform and account separately, including any platform deliberately left without automation.

## Add a new platform without breaking the queue

- Count the scheduler plan's total channel cap across every account before promising a new platform a slot. Freeing a channel slot is different from routing one overflow slot: when every account is full and a platform moves to its native scheduler or official API, move all of its queued entries, including legacy entries days out, verify each native entry is scheduled, delete each scheduler duplicate, then re-read the full queue to prove the other channels kept their slots untouched.

- Do not assume an automatic crossposting toggle fires for posts published through a scheduler or API. Verify which publishing source triggers it, and give the new platform its own queue entry when the toggle only covers posts made in the app. Confirm a Page is a Page and not a personal profile, and which profile owns it, before connecting anything.

- When the user asks for a short setup field such as a bio during a launch, check whether they mean the exact text from their existing channel to copy before drafting a new one. Copying keeps the channels consistent, and an invented replacement is a swap they did not ask for.

- Sync the existing queue to the new platform with the same asset, caption and slot, check for duplicates first, and verify each entry as scheduled with its post ID recorded. Check first comment and pin support on the new platform separately, since a scheduler may accept the post while offering no comment route at all.

- Check monetization on the new platform in its official dashboard before advising the user to apply or fill a form, including country eligibility, any minimum Page or account age, and whether entry is by invite, interest form or application. Name the earliest useful date and keep payout account eligibility as its own separate blocker.

## Failure handling

- A post never appears: distinguish never-created from failed from late in the scheduler, alert the user, and prepare a catch-up without publishing it.
- A surface errors while the account is signed in elsewhere: report which surface showed what, leave prepared texts with the user, and retry later instead of re-asking for credentials.
- Pin eligibility blocks after the comment posted: retry pinning that same comment once the block clears; never post a second copy.

## Verification checklist

- [ ] First-comment, pin, and poll support verified per platform and surface, live.
- [ ] Queue and rolling rate caps audited for the whole queue, not only the next slot.
- [ ] Visibility read back per channel: uploaded, private, scheduled, and public kept distinct.
- [ ] Slot marked covered only when the comment or pin was observed, or logged as handled by hand.
- [ ] Primary account still signed in and able to post after any account change.

## Limitations

- No automation code ships with this skill; platform features and caps change without notice.
- App-only features cannot be automated from the web; the manual fallback is part of the deliverable.
- Never log out the primary account to add a secondary one without explicit approval.

## Requirements

Platform accounts plus a scheduler or official API route per platform, each with its own queue/rate caps and feature support. No automation code ships with this skill; verify pin/first-comment support per surface before promising it.

## Example

See [examples/example.md](examples/example.md) for a worked run: a twice-daily short-video channel hitting a scheduler cap, routing the overflow slot, and verifying pins per platform after publish time.
