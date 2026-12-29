---
name: discord-server-bot-setup
description: Set up or extend a Discord server and its custom bot, covering exact channels and roles, onboarding, permissions, secret handling, hosting and live verification, when the user asks to build or configure one.
---

# Discord Server and Bot Setup

Set up or extend a Discord server and its custom bot so the structure, roles, and onboarding match what the owner asked for, secrets never pass through chat, and every feature is proven live. Done means tested behavior in the real server, not a bot that merely shows online.

## Inputs and outputs

- Inputs: the exact server, desired categories, channels, roles and their order, bot features, and the host that will run the bot.
- Outputs: the built server and bot, a handover document, and a per-feature live test report.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Confirm the server and build the exact structure

- Confirm the exact server with the user before changing anything, using its name, icon and member count. A similarly named server is the wrong server until the user says otherwise.

- Preserve the user's exact category, channel and role names, capitalization, order and hierarchy. Add nothing to the structure, such as discovery, invites or extra channels, without their go-ahead, and keep a private server private by default.

- Report progress unprompted while browser work runs, naming what is built and what is still running. Long silent stretches make the user poll for status and read as stuck, even when the work is healthy.

## Make onboarding and roles explain themselves

- Build onboarding as a guide, not a bare role picker. Walk a new member channel by channel, saying what each channel is for and where to go first, then offer the role choices.

- Explain what every role actually does wherever roles are presented, including self-assignable, ping and cosmetic roles. A role name alone does not tell a member what picking it changes.

- Add server and bot descriptions and profile pictures when the user asks for them, generating artwork from the project's existing models or assets when they exist rather than substituting unrelated art.

- Follow the user's content rules for every server and bot message, such as banned punctuation or a set voice, and check the posted messages against them before calling the setup done.

- Keep public server and bot text free of the owner's private location and local timezone. Show recurring times in the neutral public timezone the user chooses, and scrub the templates and scheduled generators, not only the one message that was caught. Search for the city name and offset variants before calling it fixed.

- Classify every role before adding it to onboarding. Activity and XP rank roles carry zero moderation permissions, ping and notification roles are mentionable only by staff and the bot, and earned roles are granted by the system that earns them rather than picked in onboarding or reaction roles. Audit the finished permission bits and mentionable flags, because a role can look cosmetic while quietly granting power.

- Make sure a banned user can actually reach the ban appeal route. A panel inside the server is unreachable after a ban, so use a pre-ban direct message flow or an external form the user approves, and state plainly which route exists instead of presenting an in-server panel as an appeal system.

## Handle bot secrets and hosting without exposing them

- Never make the user copy a bot token or webhook secret out of the browser, and never leave a secret visible on a page that gets handed back. Navigate away from any secret before a handback, and treat a secret that sat visible as exposed until the user confirms a clean rotation.

- Give the user the portal steps to create or reset secrets on their own computer and paste them straight into the env file on the host that runs the bot. Values never pass through chat, and you verify presence and length only.

- Collect every channel and role ID the bot config needs and fill the non-secret values yourself, so the user's only manual part is the secrets. Name each ID and what it points at when you hand the list over.

- Check the bot role sits high enough in the hierarchy and can see every channel it must post in, including private ones, before running setup panels. A bot that is online but cannot see a channel fails there, not at startup.

## Verify live behavior, not just online status

- Test each feature the user asked about in the live server, such as a broadcast, a rank lookup or a purge, and report the observed result per feature. Bot online is not proof any command works. When the user asks to test everything, work from a counted feature checklist, exercise interactive flows end to end as a regular member would, such as opening, claiming and closing a ticket with its transcript, and say clearly whether testing is still running or finished, with the count passed and any feature only smoke tested.

- Run setup and reconcile routines idempotently and preserve the user's category placement on every rerun. Never relocate a channel to a category that merely looks more logical, and verify placement, overwrites and member visibility after a partial run heals, since channel overwrites can replace category access and hide a channel from regular members while staff still see it.

- Give every bot command a timeout and check the bot logs when one hangs, instead of letting it sit thinking for minutes. Report a crash and its cause, such as a missing permission, in plain words while you fix it.

- When replacing hand-posted messages with bot or webhook versions, post and verify the replacements first, then delete the old messages and confirm only the new ones remain. Ask before deleting when the user has not already said to replace them.

## Hand over and plan what is next

- Present extra feature ideas as a shortlist the user can pick from by number, filtered to what fits their server, and record what they chose. A raw hundred-item list is homework, not a decision.

- When another agent or the user needs to stay in sync, compile one handover document covering features, channels and their categories, roles and what each does, onboarding, permissions, placeholders that are not real integrations yet, and what was tested. Update that same document after every fix instead of leaving the first version stale.

## Websites

- [Discord Developer Portal](https://discord.com/developers/applications) for creating the bot application and resetting its token. Carry the exact application name and verify which application is open before changing it.

## Alternatives for better results

- Follow [Site API Credentials Setup](../site-api-credentials-setup/SKILL.md) for the env fill pack and verification when the bot is hosted on the user's own machine or server.

- Host the bot on an always-on machine the user already has before suggesting paid hosting, and say plainly which machine must stay on for the bot to stay up.

- Rehearse risky structure or permission changes on a throwaway test server, or with a regular-member test account, before applying them to the real server. Admin view hides most member-facing breakage, such as hidden channels, mentionable ping roles and onboarding dead ends.

- Export or write down the finished structure (categories, channels, roles, permission bits, overwrites) in the handover document after setup. Discord has no undo for a deleted channel or a bulk permission change, so the written record is the restore plan.

## Failure handling

- Bot is online but a command hangs or fails: check logs, role hierarchy, and channel visibility; report the cause in plain words.
- A secret sat visible in a handback or chat: treat it as exposed until the user confirms rotation.
- A reconcile run hides a channel from members: fix overwrites and verify as a regular member, not only as admin.

## Verification checklist

- [ ] Exact server confirmed by name, icon, and member count before changes.
- [ ] Role permissions and mentionable flags audited; XP ranks carry zero moderation power.
- [ ] Each requested feature exercised live, including interactive flows end to end.
- [ ] Public text checked for the owner's private location and timezone.

## Limitations

- No bot code ships with this skill; hosting and uptime are the owner's machine or provider.
- Discord has no undo for a deleted channel or bulk permission change; the handover record is the restore plan.
- Admin view hides member-facing breakage; untested member paths stay labelled untested.

## Requirements

A Discord account with server admin rights, a bot application/token from the Discord Developer Portal, and an always-on host if the bot must stay online. No bot code ships with this skill.

## Example

See [examples/example.md](examples/example.md) for a worked example: the exact user prompt, step-by-step expected run, a sample report with illustrative numbers, a QA checklist, and the common anti-pattern to avoid.
