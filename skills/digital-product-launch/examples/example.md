# Example: Launching a Template Pack on a Digital Storefront

> Illustrative example only. Every product name, price, fee, threshold, and
> count below is invented to show the shape of a good run. Verify the real
> store's current fees, payout minimums, identity rules, and prohibited
> categories on the live site before acting.

## Scenario

A creator has a finished bundle in `~/products/freelance-invoice-kit/`:
a spreadsheet invoice template, a PDF quickstart, 6 worked example files,
and a README. They want to sell it for $19 on a digital-download storefront,
but they have never sold there, are unsure whether they can receive payouts
in their country, and the folder was copied from their working directory, so
it may contain personal file paths and a screenshot showing their email.

The job is not "make a listing." The job is: confirm the exact bundle and a
working payout route, audit the exact file buyers will download, build the
listing with real proof, publish only after approval, and report the state
exactly (draft vs. live vs. blocked).

## Exact prompt the user gives the agent

```text
Sell my freelance invoice kit. The folder is ~/products/freelance-invoice-kit/
and I want $19 for it on a download storefront. I have a bank account but I
have never checked whether this store pays out to my country, and I do not
want to upload government ID anywhere. Audit the bundle before anything goes
up, show me the final listing text and cover before publishing, and tell me
how many sales I need before I can actually withdraw money.
```

## Step-by-step expected run

1. **Confirm the exact artifact.** List the folder contents back to the user
   (file names, count, total size) and confirm this folder - not an older
   `freelance-invoice-kit-v1.zip` sitting next to it - is the one to sell.
   Ask the distinguishing question if two similar bundles exist.
2. **Check payout and identity rules before listing work.** On the live store
   site, verify: payout methods for the user's country, minimum payout,
   hold period, and whether identity verification (government ID, selfie,
   payout KYC) is required at signup, at first payout, or never. The user
   said no government ID, so if this store demands it at payout, stop at an
   unpublished draft and rank no-ID alternatives by real traffic, not only
   by the ID rule.
3. **Do the first-payout math out loud.** At the example numbers below,
   state how many sales must happen before any money can move, so the user
   hears it before spending an evening on gallery images.
4. **Check live account state.** If the browser is already signed in and the
   account shows payout-connected, continue from there instead of sending a
   fresh login prompt.
5. **Inventory and audit the bundle.** List every file including binaries
   (the screenshot, the PDF). Scan all text for tokens, keys, environment
   values, email addresses, real names, handles, and local paths such as
   `/home/<user>/...`. Check rights on fonts/images in the PDF. Read any
   license file and flag if a permissive license would let a buyer repost
   the paid bundle for free. Report what was scanned and removed without
   ever printing a secret value that was found.
6. **Make it worth $19.** Confirm the README has install/open steps, a
   quickstart, and explicit "included / not included" lists. Unzip the
   cleaned bundle fresh in a temp folder and open the main template the way
   a buyer would; fix anything that only worked in the working directory
   (absolute paths, missing example files).
7. **Rebuild and re-scan the final zip.** The uploaded file must be the
   audited file: give its exact name, size, and location, and name older
   zips that must not be uploaded. Scan the finished zip itself, not just
   the source folder.
8. **Build the listing with real proof.** Research 3–5 strong listings in
   the same category, then make one cover set: designed graphic with a
   cropped view of the actual template worked into it. Never upload a raw
   full screenshot (sidebars, account lists, private names). Check required
   dimensions, view the set at thumbnail size and in buyer preview.
9. **Hand over one paste-ready pack.** Name, URL slug, description, summary,
   feature callouts as label/value pairs, call-to-action, price, refund
   policy, fine print, receipt/thank-you message, and exactly which single
   file to upload as the content. Copy in the user's voice; if they supplied
   a draft, fix spelling/prices/structure only. State exclusions honestly
   (for example: "spreadsheet app required, not included").
10. **Publish only on approval.** Show final text, cover, and price; publish
    only after the user approves that exact version. Preview as a buyer and
    confirm the download file name matches the audited zip.
11. **Agree the review date.** Set a reminder (example: 30 days) to review
    sales; agree the no-sales pivot now (for example, release a smaller free
    version, keep premium parts private) while the listing is fresh.
12. **Report the state exactly.** Separate draft / ready / pending review /
    live / blocked, per store, with payout connection named. Warn that
    fresh listings attract scam messages (off-platform payment, urgent
    links) and triage the inbox accordingly.

## Sample deliverable / report (example numbers)

```text
State: LIVE on <storefront> (buyer preview checked), payout connected.
Bundle uploaded: freelance-invoice-kit-v2.zip (example: 4.2 MB, 11 files)
  - Do NOT upload freelance-invoice-kit-v1.zip (pre-audit, contains a
    screenshot showing an email address).
Audit: 11 files inventoried incl. PDF + 1 image. Text scan found 3 local
  paths and 1 email address; all removed, zip rebuilt and re-scanned clean.
  No tokens/keys found. Fonts in the PDF are open-licensed. No license file
  in the bundle, so buyers get no redistribution rights by default.
Price: $19 list, no pay-what-you-want minimum.
First-payout math (example figures, verify live): store fee 10% + payment
  processing ~$0.90/sale leaves ~$16.20 per sale. Minimum payout $50 with
  a 14-day hold, so sale #4 is the first withdrawable money, roughly
  2 weeks after that sale. Identity check on this store: none at signup;
  payout KYC is bank-account ownership only (no government ID upload),
  which matches your boundary.
Listing: cover set of 3 images at required dimensions, thumbnail-checked;
  description and refund policy are the exact text you approved.
Review date: 30 days from launch. If 0 sales, pivot agreed: publish the
  single-invoice template free, keep the 6 worked examples paid.
Watch for: scam buyer messages asking to pay off-platform. Send me any
  inbox message before replying.
```

## QA / verification checklist

- [ ] Exact bundle confirmed by distinguishing detail; older zips named as do-not-upload.
- [ ] Payout method, minimum, hold period, and identity/KYC demands verified on the live store for the user's country - at payout, not only signup.
- [ ] User's ID boundary asked and honored; if the store violates it, stopped at draft and alternatives ranked by traffic.
- [ ] First-payout math stated in sales count and time, before listing work.
- [ ] Every file inventoried, including binaries; text scanned for secrets, emails, names, handles, local paths.
- [ ] Rights checked for voices, music, images, fonts, third-party code; license file read and redistribution risk flagged.
- [ ] Final zip rebuilt after cleaning and scanned itself; exact name/size/location reported.
- [ ] Fresh-unzip buyer test passed (main piece opens/runs outside the working folder).
- [ ] Cover set matches in style, shows real cropped proof, no raw screenshots or private data, correct dimensions, checked at thumbnail size.
- [ ] Paste-ready pack covers every field; final text shown and approved before publishing.
- [ ] Buyer preview checked: title, cover, price, description, download file name.
- [ ] State reported exactly (draft/ready/pending/live/blocked) with payout status per store; review date and no-sales pivot set.

## Common failure / anti-pattern

**Polishing the listing first, discovering the payout blocker last.** The
agent spends an hour on covers and copy, publishes, gets a first sale - and
only then learns the store requires government ID at payout, or does not pay
out to the user's country, or the minimum payout needs 40 sales at that
price. The money sits trapped and the user blames the product. The fix is
ordering: exact artifact, payout route, identity boundary, and first-payout
math all come before any gallery or form work. Related anti-patterns:
auditing the source folder but uploading an older zip; calling a saved draft
"live"; resubmitting a denied gig unchanged (or disguising a prohibited
service with safer wording, or opening an alt account); treating a scam
inbox message as a first client.
