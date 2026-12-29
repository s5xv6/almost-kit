---
name: site-api-credentials-setup
description: Guide a user through obtaining API keys and OAuth tokens, publishing the OAuth app so tokens stop expiring, filling a local or hosted env file for a self-hosted site or dashboard, and verifying the running app actually loaded them, without secret values ever passing through chat.
---

# Site API Credentials Setup

Guide the user through obtaining API keys and OAuth tokens for a self-hosted site or dashboard, filling the env file the deployed app actually reads, and proving the running app loaded the values. Secret values never pass through chat.

## Inputs and outputs

- Inputs: the variables the site code reads, the provider accounts, and which settings surface the deployed app reads.
- Outputs: a complete fill-in pack, verified harmless reads per account, and rotation and revocation steps per credential.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Separate the instructions from the values

- Treat explaining how to obtain a credential for the user's own account as ordinary setup help. The values themselves never pass through chat, notes, code or screenshots, and that boundary is what makes the guidance safe to give in full.

- Give the complete step-by-step route for obtaining each variable the user named, in the order they will do it, instead of a one-line summary they have to ask you to expand. When they ask how to get each one, answer that question directly for every variable.

- Never answer this request with a generic refusal or a repeated apology. When one step genuinely cannot be done, name that exact step and why, and still deliver every other step, so the user is never left asking why you cannot help.

- Keep each secret's destination explicit, such as the hosting provider's private environment settings, and warn against pasting values into production notes, repositories, prompts for another agent, or a local env file the deployed site does not read. Confirm which settings surface the deployed site actually reads before the user pastes anything.

- After giving that complete route, walk the user through consoles one exact step at a time when they are clicking it themselves, naming the link, the button or field, where it sits, and which named value goes there or is copied from there. Never say copy that or paste those without naming the thing, and warn them to crop secrets out before sending a screenshot. The full pack first and exact steps during the clicking are complements, and either one delivered as vague one-liners leaves them asking where and what at every screen.

## Get each credential the least-privilege way

- Read the provider's current official documentation for the console path, required APIs to enable, and scopes, rather than reciting remembered menu names. Console layouts and scope names change, and a wrong scope means redoing the authorization.

- Request only the scopes the site needs, preferring read-only access for dashboards and analytics. Name each scope in plain words so the user knows what they are granting.

- Use a separate credential per account or channel when the site reads more than one, and label each variable with the account it belongs to. Authorizing the wrong account is the common failure, so have the user confirm the account name on the consent screen before approving.

- For third-party actors, scrapers or plugins, verify the exact identifier format and the input fields it accepts against its current listing, and state what each run costs or consumes. A refresh that runs paid actors on a schedule needs its charge named before it is wired up.

- Tell the user which values the provider treats as public identifiers and which are secrets, since client IDs and client secrets sit side by side in the same console and read alike.

## Fill a local env file in one complete pack

- Give the whole fill-in pack in the first answer, not one variable at a time. Include the exact file path on the machine that runs the site, an editor command that works in the user's terminal with a fallback for terminal type errors, the exact line format, which variables are required and which are optional or left blank, and the restart command that makes the app load the new values.

- State the format with a worked example using a dummy value, such as one name, an equals sign and the value with no quotes and no spaces, unless the app code genuinely requires quotes. Users ask about quotes and spaces when the first answer leaves the format to guesswork.

- Give exact non-secret values outright, such as actor, plugin or model identifiers, instead of making the user hunt for them. For a self-generated key, give the generation command, where the output goes, and warn when it must be generated once and never changed because stored data is encrypted with it.

- When the user starts asking sequential micro questions about format, generation or one variable at a time, treat that as a sign the pack was incomplete. Answer the question and restate the remaining checklist in full, so the next question is already answered.

- Ask which lines are empty or what length a value is, never what the value says, and check presence and length from the server side where you have access.

## Place, verify and recover

- Match every variable name character for character against what the site code reads, and check for values pasted into the wrong surface, such as a local env file instead of the host's settings, before debugging the code.

- Verify with a harmless read against the intended account after the values are placed, and report which account answered. A successful call against the wrong channel is a failure that looks like success.

- Verify the running app or container actually received the values, by presence and length only, never by printing them. An edited env file proves nothing when the container was not recreated, the compose env or secrets path points at the wrong folder, or the app reads a different surface than the one edited.

- When every integration fails at once after a local deploy, check env delivery and the container TLS basics, such as missing CA certificates, before blaming the tokens. All providers failing together points at the shared layer, and guessing at value format or padding wastes the user's time when the values never reached the app.

- Check the login cookie against how the site is actually served. A secure session cookie will not stick over plain HTTP, so a password gate on a private-network-only HTTP address can accept the password and still never sign in. Either serve HTTPS, or leave the site password empty only after verifying the bind really is private, and say which choice was made.

- When verification fails, check the variable names, the settings surface, enabled APIs and scopes before asking the user to regenerate anything. Regenerating a working credential creates a second problem.

- When OAuth tokens for several accounts die together after about a week, check the app's publishing status before reauthorizing anything. An app left in testing mode issues short-lived refresh tokens, so publish it to production first where the provider allows it, then reauthorize each account once and verify each with a harmless read. Reauthorizing into the same testing app only schedules the same failure again.

- Explain rotation and revocation for each credential, including where to revoke it if it ever leaks and what breaks until the replacement is placed. A refresh token or API key with no revocation plan is unfinished setup.

## Alternatives for better results

- Check whether a connected service already supplies the data before wiring a new credential, since an existing connector removes the token, the scopes and the rotation burden at once.

- Prefer an official API with read-only scopes over a paid scraper actor when both reach the same data, and reserve scrapers for data the official API does not expose.

## Failure handling

- Every integration fails at once after a deploy: check env delivery and container TLS basics before blaming tokens.
- Tokens for several accounts die after about a week: check whether the OAuth app is still in testing mode before reauthorizing.
- A secure cookie will not stick over plain HTTP: serve HTTPS, or leave the password empty only on a verified private bind.

## Verification checklist

- [ ] Variable names matched character for character against the site code.
- [ ] Least-privilege scopes requested; public identifiers separated from secrets.
- [ ] Running app or container checked for presence and length only, never values.
- [ ] Harmless read proves the intended account answered, per account.

## Limitations

- Provider console layouts and scope names change; verify in current official docs.
- Guidance covers the user's own accounts; it does not make a leaked secret safe. Rotate exposed values.
- A saved token file proves a credential was saved, not that the integration works.

## Requirements

Accounts with each API/OAuth provider and access to the env/settings surface the deployed app actually reads. Secret values stay out of chat; provider scopes and console layouts change - verify in current docs.

## Example

See [examples/example.md](examples/example.md) for a worked run: wiring a self-hosted dashboard to two video-platform accounts, filling its env file in one pack, and verifying each account answered.
