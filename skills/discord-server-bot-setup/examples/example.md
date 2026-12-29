# Example: Private Community Server With a Custom Bot

> Illustrative example only. Server, channel, and role names, member counts,
> and timings below are invented. Secrets are placeholders - real tokens and
> webhook URLs never appear in chat, examples, or handover docs.

## Scenario

A small study community (example: 1 member today, invite-only) wants a
Discord server with a fixed structure the owner already designed on paper,
plus a custom bot hosted on a machine the owner controls. The bot should
post a daily announcement, run a support-ticket flow, track activity XP with
rank roles, and let members self-assign notification roles. The owner is
strict about three things: the exact names/order they specified, the server
staying private (no discovery, no public invites), and bot messages never
revealing their city or local timezone - recurring times show in one neutral
public timezone.

## Exact prompt the user gives the agent

```text
Set up my Discord server exactly like this and do not add anything:
Categories: Reception, Study Hall, Staff Only.
Channels: #welcome and #announcements under Reception; #general,
#resources, #tickets under Study Hall; #mod-log under Staff Only.
Roles in this order: Admin, Moderator, Helper, Member, plus XP ranks
Bronze/Silver/Gold and ping roles Study Pings and Event Pings.
Build onboarding that explains every channel and role, set up the bot on my
home server for daily posts, tickets, and XP ranks, and test everything
live before you tell me it works. Keep it private and never put my city or
local time in any bot message.
```

## Step-by-step expected run

1. **Confirm the exact server first.** Name, icon, member count. A similarly
   named server is the wrong server until the user confirms. Nothing changes
   before this.
2. **Build the exact structure, nothing more.** Categories, channels, and
   roles with the user's exact names, capitalization, order, and hierarchy.
   No discovery, no extra channels, no public invite links. Report progress
   unprompted during long browser work (what is built, what is running) so
   the user does not have to poll.
3. **Classify every role before wiring it.** XP ranks (Bronze/Silver/Gold):
   zero moderation permissions, earned by activity, never self-picked.
   Ping roles: mentionable only by staff and the bot. Staff roles: only the
   permissions they need. Audit the finished permission bits and mentionable
   flags - a role can look cosmetic while quietly granting power.
4. **Build onboarding as a guide, not a role picker.** Walk a new member
   channel by channel (what #resources is for, where to open a ticket, where
   to go first), then offer role choices with a plain explanation of what
   each role actually does.
5. **Handle secrets without exposing them.** The user creates/resets the bot
   token in the Discord Developer Portal on their own computer and pastes it
   straight into the env file on the host (`DISCORD_BOT_TOKEN=<placeholder>`
   in docs). The agent collects every channel/role ID, fills all non-secret
   config values, and verifies only presence/length of secrets. Never leave
   a token visible on a page handed back; navigate away first, and treat a
   secret that sat visible as exposed until rotation is confirmed.
6. **Check bot placement before setup panels.** Bot role high enough in the
   hierarchy, and the bot can see every channel it must post in, including
   #mod-log. A bot that is online but cannot see a channel fails there, not
   at startup.
7. **Configure features with the content rules baked in.** Daily post
   template shows the neutral public timezone only; scrub templates and
   scheduled generators, not just one message, and search for the city name
   and offset variants. Ban-appeal route must be reachable after a ban
   (pre-ban DM flow or an approved external form) - an in-server panel is
   unreachable for a banned user, so do not present it as an appeal system.
8. **Verify live behavior from a counted checklist.** Bot online proves
   nothing. Exercise each feature as a regular member would: trigger the
   daily post, open → claim → close a ticket and check the transcript,
   run a rank lookup, purge test messages, check a ping role cannot be
   mentioned by a regular member. Give every command a timeout; read bot
   logs when one hangs and report the cause in plain words.
9. **Re-run setup idempotently.** Run the reconcile routine a second time
   and confirm nothing moved: channel placement preserved, overwrites did
   not hide a channel from regular members while staff still see it.
10. **Replace hand-posted messages safely.** Post and verify bot/webhook
    replacements first, then delete the old messages and confirm only the
    new ones remain.
11. **Hand over one living document.** Features, channels and categories,
    roles and what each does, onboarding, permissions, placeholders that are
    not real integrations yet, and what was tested. Update that same doc
    after every fix. Present extra feature ideas as a short numbered
    shortlist filtered to this server, not a hundred-item list.

## Sample deliverable / report (example numbers)

```text
Server confirmed: the invite-only server you named (example: 1 member).
Built exactly as specified: 3 categories, 6 channels, 9 roles in your
order. Nothing added; discovery off, no public invite created.

Roles audited: Bronze/Silver/Gold have 0 moderation permissions and are
granted by XP only (not in onboarding). Study Pings / Event Pings are
mentionable by staff + bot only. Helper cannot ban or manage channels.

Bot: running on your home server (it must stay on for the bot to stay up).
Token lives only in the host env file; I verified presence/length, never
saw the value. Config IDs filled for all 6 channels and 9 roles.

Live test checklist: 12/12 passed
  - Daily post rendered with neutral timezone, no city/local time (searched
    templates + generators for both)
  - Ticket open -> claim -> close, transcript posted to #mod-log
  - Rank lookup, XP grant, purge of 5 test messages
  - Regular member cannot mention ping roles; cannot see #mod-log
  - Setup re-run: no channels moved, no visibility changes
Ban appeals: pre-ban DM flow (an in-server panel would be unreachable).
Placeholder, not a real integration yet: event RSVP button (no calendar
behind it). Handover doc updated; pick next features by number from the
shortlist inside it.
```

## QA / verification checklist

- [ ] Exact server confirmed by name/icon/member count before any change.
- [ ] Structure matches the spec exactly: names, capitalization, order, hierarchy; nothing added; private stays private.
- [ ] Every role classified (staff / XP rank / ping / cosmetic / earned) and permission bits + mentionable flags audited after setup.
- [ ] Onboarding explains each channel and what each role does, not just role names.
- [ ] No secret passed through chat or left visible on a handed-back page; agent verified presence/length only; exposed secrets treated as needing rotation.
- [ ] Bot role hierarchy and channel visibility (including private channels) checked before setup panels ran.
- [ ] Public/bot text free of owner's city and local timezone; templates and generators scrubbed and searched, not just one message.
- [ ] Ban-appeal route reachable by a banned user, and described honestly.
- [ ] Counted live checklist exercised end to end as a regular member; per-feature results reported; smoke tests labeled as smoke tests.
- [ ] Setup/reconcile re-run is idempotent: placement, overwrites, and member visibility unchanged.
- [ ] Replaced messages: new verified before old deleted; only new remain.
- [ ] Handover doc current, placeholders named, feature shortlist offered by number.

## Common failure / anti-pattern

**"Bot is online, setup done."** The agent creates channels, invites the
bot, sees a green dot, and reports success - while the bot cannot see the
private log channel, the XP rank role quietly carries moderation
permissions, regular members can mention the ping roles, and the daily post
template still contains the owner's city and local time. Each failure is
invisible from the admin view and obvious to the first real member. The fix
is verifying from the member's seat: counted feature checklist, permission
audit, template search, and an idempotent re-run. Related anti-patterns:
asking the user to paste the token into chat "just to check"; relocating a
channel to a category that looks more logical; presenting an in-server
panel as a ban-appeal system; going silent during long browser work so the
user has to poll for status.
