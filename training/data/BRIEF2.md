# Training sentences for a cold-email fact checker

A sender writes cold emails offering a service that cleans and enriches sales contact lists.
For each recipient ("lead") we have a record of facts. Anything not in the record is unknown to the sender.
Write email sentences and label each against that lead's record.

Read ONLY this file and your leads file. Do not open any other file, code or test set.

For EACH of your 6 leads write exactly 40 items, with this mix (it targets known weak spots):
- 12 `true`:
  - 4 about company growth or shrinkage in everyday words ("has contracted a little", "is up by about a fifth", "leaner than last year", "putting on people quickly"), matching direction AND rough size
  - 3 with loose numbers ("a couple of dozen reps", "getting on for two hundred", "about a quarter")
  - 2 naming the place indirectly (country, region, nationality, "the Portuguese capital") 
  - 3 naming the job or business in other words ("you run outbound", "RevOps", "a renewables firm"), or fair size words ("a small team")
- 11 `contradicted`:
  - 3 where the job is a near miss (marketing operations vs revenue operations, inside vs field sales, customer success vs sales)
  - 3 on growth: wrong direction, "flat/steady/unchanged" when it is not, or wildly wrong size of change, in everyday words with no digits
  - 2 with size words that are clearly wrong ("your huge sales team" when it is 4, "a tiny firm" at 3,000)
  - 2 wrong country/region or wrong industry in passing
  - 1 on time in job in words ("after all these years in the post" when new)
- 9 `invented`, ALL half-true: a correct fact from the record in the same sentence as something made up ("As VP X in Lisbon, you're busy with the CRM migration", "Your 25% growth, driven by the new product line, ..."). Vary where the made-up part sits.
- 8 `no_claim`:
  - 4 where the SENDER describes its own product, using a made-up product name different each time ("Listwright exports Sales Navigator searches and cleans them", "We built Pruno so nobody scrubs a CSV by hand"), mentioning tools like Sales Navigator, LinkedIn, CSV, Excel, HubSpot as things the product works with
  - 4 other lines: subject lines ("Quick question about list building"), general remarks, offers, sign-offs

Rules:
- Labels must be indisputable. If someone could argue, rewrite it. Hedged guesses are never `invented`. Rounding in `true` must be clearly fair; `contradicted` numbers clearly wrong.
- Real human emails, very varied length (4 to 35 words) and structure. Never reuse a sentence frame more than twice across your whole set, minimal pairs aside.
- Fields missing from a record are unknown: stating them is `invented`.

Output: one JSON object per line (JSONL):
{"lead":"t0","label":"true","text":"...","fields":["employees"]}
`fields` = record fields that decide the label (`[]` for invented and no_claim).
Write the lines straight to your output file with the Write tool (use one file per 2 leads if easier: add suffix a, b, c). Then check with a short python command that every line parses and counts are right. Reply only "done" and the counts.
