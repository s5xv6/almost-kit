---
name: local-price-research
description: Find what something actually costs locally - searching local marketplaces, shop pages, classifieds and groups in the local currency, normalizing units and currencies, handling outliers, and reporting a sourced range instead of an unsourced estimate.
---

# Local Price Research

Find what something actually costs where the user lives, from local listings and shops, and report a sourced range. Done means every headline number traces to a dated local listing, or is labelled an estimate with its basis.

## Inputs and outputs

- Inputs: the exact item and variant, condition, and whether the price must include delivery, installation, warranty, or tax.
- Outputs: a typical price with range and listing count, an evidence table, exclusions, and any labelled estimate.
- Prerequisites: see Requirements below. Ask for any missing input instead of guessing it.

## Search local sources before estimating

- When the user asks for a local price, search the local sources they actually have access to first, including connected marketplace listings, local shop pages and groups, and local classified sites, in the local currency. Shops in many places post prices on pages and in groups rather than on a marketplace, so an empty marketplace result does not mean no local price exists.

- Search with the terms local sellers use, including the exact model and the service or part name, and check more than one listing before naming a range. Separate part-only prices from installed or delivered prices.

- Label any figure you could not find locally as an estimate and say what it is based on, such as wholesale part cost. Never present a generic or foreign price as the local price, and never answer a request to search with an unsourced estimate.

- Trust the user's own known local prices over your estimate when they state them, and use those numbers for later planning.

## Workflow

1. **Pin down the exact item.** Model, variant, capacity/size, condition (new, used, refurbished, open-box), and whether the price should include delivery, installation, warranty, or tax. A price for the wrong variant is worse than no price. If two variants differ a lot in price and the user has not said which, research both and label them separately rather than picking one silently.

2. **Search in widening rings.** Start with the most local sources (below), then regional/national retailers that deliver locally, then - only as a labelled fallback - foreign prices converted with shipping and import costs added. Stop widening once you have enough comparable local listings; do not pad a solid local range with foreign numbers.

3. **Collect listings, not impressions.** For each usable listing record: seller/source, date seen (or post date), exact item and condition, price as written, currency, what is included (delivery/install/warranty/tax), and a link or enough detail to find it again. Aim for at least 3-5 comparable listings before naming a range; if fewer exist, say how many you found.

4. **Normalize** every price to the same basis (see below) before comparing.

5. **Clean the set** - remove duplicates, stale posts, bait prices, and non-comparable items (see outlier handling).

6. **Report a range with a typical value**, not a single number, and show the evidence table behind it.

## Source types, in order of preference

- **Local marketplace listings** the user can actually buy from (connected accounts, local classified sites, buy/sell groups). Best evidence for used goods and parts.
- **Local shop pages and social posts.** Many small shops post prices only on a page, story, or group post. Note the post date; a price from 8 months ago in a high-inflation market is history, not a quote.
- **Local retailer websites / price-comparison sites** for the user's country or city. Good for new goods; check whether the listed price includes tax and delivery.
- **Recent sold/completed listings** where the platform shows them. Asking prices skew high; sold prices show what people actually paid.
- **The user's own known prices** - receipts, past purchases, quotes they were given. These outrank your estimate and calibrate the rest of the set.
- **Foreign/international prices** only as a labelled estimate basis: convert currency, add realistic shipping, customs/import fees, and say clearly that this is not a local price.

For services (repairs, installation, labor), sources differ: shop pages with price lists, group posts asking/recommending, and quotes. Always separate **part-only**, **part + labor**, and **call-out/diagnostic fee** - sellers mix these deliberately and accidentally.

## Currency and unit normalization

- Report in the **local currency** the user will pay in. If a listing is in another currency, convert at a stated rate and date ("converted at 1 USD = X, rate checked today") and keep the original figure visible.
- Watch for prices written in thousands, abbreviated ("25k"), in a legacy currency unit, or per-unit vs per-pack. Restate ambiguous figures in full and flag the ambiguity instead of guessing silently.
- Normalize units before comparing: per kg vs per 500 g, per liter, per piece vs per box of 12, monthly vs yearly, with vs without tax. Pick one basis (usually the user's buying unit), convert everything to it, and show the basis in the report.
- Normalize scope: delivered vs pickup, installed vs part-only, warranty length, new vs used. If you cannot normalize a listing to the common basis, list it separately with its scope noted - never average it in.
- Round sensibly. A converted estimate is "about 340", not "341.27". False precision reads as knowledge you do not have.

## Outlier handling

- **Duplicates:** the same seller reposting the same item, or one listing mirrored across sites, counts once. Five copies of one price are not five data points.
- **Bait / placeholder prices:** 1, 0, 999999, or a price far below every other listing with "message for price" in the text. Exclude from the range, mention you saw and excluded them.
- **Stale listings:** old posts in a market where prices move. Either exclude or label with their date and down-weight; never let a year-old price set today's low end.
- **Wrong item:** different variant, capacity, generation, or a part that looks similar. Exclude, and if the confusion is common, warn the user which look-alike to avoid.
- **Genuine spread:** if cleaned prices still spread widely (e.g. used condition varies), report the spread and explain what drives it (condition, warranty, seller type) instead of forcing a tight range.
- Use the **median or typical cluster** as the headline, not the mean - one luxury outlier drags a mean where no one actually sells. State the count: "median of 7 listings".

## Report format

Lead with the answer, then the evidence:

```
Typical local price: ~<median> <currency> (range <low>-<high>, n=<count> listings, checked <date>)
Basis: <new/used, delivered/pickup, tax included or not>

| Source | Item / condition | Price as listed | Normalized | Date | Notes |
|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... |

Excluded: <bait/stale/wrong-variant listings and why>
Estimate (if any): <figure, basis, why no local source>
What would change this: <variant, warranty, season, stock>
```

- Every number in the headline must trace to a row in the table or be labelled an estimate with its basis.
- Date the research. Prices expire; "checked <date>" tells the user when to ask again.
- If you found nothing local, say so plainly, give the labelled estimate, and offer the shop-quote route below. An honest "no local listings found" beats a confident foreign price dressed as local.

## When to ask a shop

Ask a local shop for a quote (through its page, listing, or message thread) when:

- No price is posted anywhere local and the amount matters for a decision (purchase, repair vs replace, budget).
- Listings exist but are stale, contradictory, or all "message for price".
- The item is a service where price depends on inspection (repair, installation) - a posted range can only go so far.
- Stock itself is in question; a price for an unavailable item is useless.

Rules for asking:

- Get the user's approval before messaging anyone, and show them the exact message first.
- Ask one complete question: exact model/variant, condition, delivered/installed or not, warranty, and total price - so the reply is comparable to your table.
- Message at most a few shops; do not spam every seller with the same question.
- Record the quote in the table as a quote (source, date), distinct from a posted listing.
- Never commit to buy, reserve, or haggle on the user's behalf unless they explicitly ask.

## Alternatives for better results

- For a purchase that can wait, set a re-check: prices in volatile markets or sale seasons move, and a dated range plus a reminder beats re-researching from zero.
- Keep a small price log for items the user buys repeatedly (parts, consumables, services); their own last-paid price is the best anchor next time.

## Failure handling

- No local listings exist: say so plainly, give the labelled estimate basis, and offer the shop-quote route.
- Listings are stale, bait, or all "message for price": exclude or date-label them and ask shops with approval.
- Prices spread widely after cleaning: report the spread and what drives it instead of forcing one number.

## Verification checklist

- [ ] At least 3-5 comparable listings per variant, or the shortfall stated.
- [ ] Duplicates counted once; bait, stale, and wrong-variant listings excluded with reasons.
- [ ] All prices normalized to one basis: currency, unit, and scope (part-only vs installed).
- [ ] Headline is a median or typical cluster with count and check date.

## Limitations

- Asking prices skew high; a listing is evidence at check time, not a quote.
- Region-locked or account-gated sources may be unreachable; name what could not be checked.
- Confirm price and stock with the seller before buying.

## Requirements

Web/marketplace access to local listings (some need an account or are region-locked). Prices are evidence at check time, not quotes; confirm with the seller before buying.

## Example

See [examples/example.md](examples/example.md) for a worked run: researching a local replacement-part price, normalizing part-only vs installed listings, excluding bait and stale posts, and reporting a sourced range.
