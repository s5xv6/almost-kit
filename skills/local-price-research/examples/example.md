# Example: Local price for a phone screen replacement

> All prices, sellers, and figures below are illustrative examples in a generic local currency ("units"), not real listings.

## Scenario

A user's phone (a specific model, call it Model X) has a cracked screen. They want to know what a replacement costs **locally** before deciding repair vs replace. Prices they have seen online are foreign, in another currency, and mix part-only with installed. Local repair shops mostly post prices on their social pages and in a local buy/sell group rather than on a marketplace.

## Exact prompt the user gives the agent

> "How much is a screen replacement for a Model X around here? I keep seeing prices online but they're all foreign. Search locally first and tell me what I'd actually pay."

## Step-by-step expected run

1. **Pin down the exact item and scope.** Model X has two screen variants (original-grade and copy-grade) that differ a lot in price, and "replacement" can mean part-only, part + labor, or part + labor + warranty. The agent researches both grades, installed, and labels them separately instead of silently picking one. If the user had stated a price they already know ("my cousin paid 85 last month"), that figure anchors the set and outranks any estimate.

2. **Search in widening rings, local first.** Connected marketplace listings → local classified site → repair-shop pages and the local buy/sell group (where most shops actually post) → national retailers that ship locally. Foreign prices are a labelled fallback only, not the headline. Search terms use what local sellers write: the exact model name plus "screen", "display", and the local-language term for replacement.

3. **Collect listings, not impressions.** Each usable listing gets: source, post date, grade (original/copy), price as written, currency, scope (part-only vs installed, warranty), and a link. Target 3–5+ comparable listings per grade before naming a range.

4. **Normalize to one basis:** installed price, local currency, tax included as quoted. Part-only listings are listed separately (or converted only if a labor figure is stated). One listing priced in a foreign currency is converted at a stated rate and date, original figure kept visible. A price written as "45k" in a legacy unit is restated in full and flagged rather than guessed.

5. **Clean the set.** Exclude: a bait listing at 1 unit ("message for price"), the same shop's identical post mirrored on three sites (counts once), an 11-month-old post from before a currency slide (labelled stale, down-weighted), and a listing for the look-alike Model X Lite screen (wrong item - and worth warning the user about, since the confusion is common).

6. **Report a range with a typical value** (median of the cleaned set, with the count), the evidence table, what was excluded and why, and what would change the price. Date the research.

7. **Offer the shop-quote route** because two of the best local shops post no prices at all: with the user's approval, message at most a few shops with one complete question (exact model, grade, installed total, warranty, turnaround) and show the user the exact message first. Never commit to the repair on their behalf.

## Sample deliverable / report

> **Typical local price, installed: original-grade ~120 units (range 110–135, n=6 listings); copy-grade ~70 units (range 60–80, n=5). Checked today. Basis: part + labor, as quoted locally.**
>
> | Source | Grade / scope | Price as listed | Normalized (installed) | Date | Notes |
> |---|---|---|---|---|---|
> | Shop page A | Original, installed, 6-mo warranty | 120 | 120 | 3 days ago | Same-day repair |
> | Marketplace listing | Original, installed | 110 | 110 | 1 week ago | No warranty stated |
> | Shop page B | Original, installed, 3-mo warranty | 135 | 135 | 2 days ago | Includes screen protector |
> | Buy/sell group post | Original, part-only | 95 | - | 5 days ago | Labor not included; not in range |
> | Shop page C | Copy, installed, 1-mo warranty | 70 | 70 | 4 days ago | |
> | Classified listing | Copy, installed | 60 | 60 | 1 week ago | |
> | Shop page A | Copy, installed | 80 | 80 | 3 days ago | |
> | Foreign retailer | Original, part-only | 90 USD | ~128 + shipping/import | today | Estimate basis only - not a local price |
>
> **Excluded:** one bait listing at 1 unit ("message for price"); one 11-month-old post at 75 for original-grade (stale - predates the currency move); two listings for the Model X **Lite** screen, which does not fit your phone - check the model name on any quote.
>
> **What would change this:** warranty length (the 135 quote bundles 6 months + protector), and whether the frame is bent - two shops note frame straightening adds ~15.
>
> **Next step if you want certainty:** two well-reviewed local shops post no prices. With your OK I'll message both: *"Hi, what's your total installed price for a Model X screen replacement, original-grade, including warranty? And how long does it take?"* - I'll show you their replies before you decide anything.

## QA / verification checklist

- [ ] Exact item/variant and scope (part-only vs installed vs delivered, warranty, tax) pinned down before searching.
- [ ] Local sources searched first (marketplace, classifieds, shop pages/groups) in the local currency; foreign prices used only as a labelled estimate.
- [ ] At least 3–5 comparable listings per variant, or the shortfall stated plainly.
- [ ] Every price normalized to one basis; conversions show rate, date, and original figure; ambiguous units restated and flagged.
- [ ] Duplicates counted once; bait, stale, and wrong-variant listings excluded with reasons.
- [ ] Headline is a range + typical (median) value with listing count, traceable to the evidence table - no unsourced single number.
- [ ] Research dated; estimate figures labelled with their basis.
- [ ] User's own known local prices trusted over estimates and used as anchors.
- [ ] Shop messages only with approval, exact text shown first, no commitment made on the user's behalf.

## Common failure / anti-pattern

**Answering a request to search with an unsourced foreign estimate.** The agent skips local sources, converts a foreign part-only price, and announces "about 128" as the local price - wrong scope (labor excluded), wrong market (shipping/import ignored), and false precision. The user then walks into a shop expecting 128 installed and finds 120–135 for original-grade or 60–80 for copy-grade, neither of which the single number described. Related failures: averaging part-only and installed listings into one meaningless mean, letting a year-old post set today's low end, and counting one shop's mirrored post three times so a single price looks like a market consensus.
