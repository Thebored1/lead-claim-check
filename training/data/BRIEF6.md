# Training sentences for a cold-email fact checker

A sender writes cold emails offering a service that cleans and enriches sales contact lists.
For each recipient ("lead") we have a record of facts. Anything not in the record is unknown to the sender.
Write email sentences and label each against that lead's record.

Read ONLY this file and your leads file. Do not open any other file, code or test set.

For EACH of your 6 leads write exactly 40 items. This batch is about sales-pitch lines, which the checker wrongly flags:
- 20 `no_claim`: what the sender's product does and what the reader would gain, freely using "your SDRs", "your reps", "your team", "your lists", "your CRM", "your pipeline", the recipient's company name and first name, tool names (Sales Navigator, LinkedIn, HubSpot, Salesforce, Excel) and numbers about the sender's own service, WITHOUT asserting anything about how things are at the recipient's company today. ("Cleanly turns Sales Navigator searches into verified lists, so your SDRs stop building them by hand", "Worth fifteen minutes to see if it fits <company>?", "Lead lists for the <company> sales team", "Your reps would only ever see numbers that work"). Include about 4 subject lines and 4 calls to action. A made-up product name in about half.
- 10 `invented`: as close as possible in wording, but asserting something about them as fact ("Your SDRs lose six hours a week to wrong numbers", "Since your CRM is full of duplicates", "Now that your team has outgrown Excel").
- 6 `true`: a record fact with a pitch attached ("With 14 reps to keep busy, clean lists save real hours").
- 4 `contradicted`: the same style with the fact wrong.

Rules:
- Labels must be indisputable. If someone could argue, rewrite it. Hedged guesses are never `invented`. Rounding in `true` must be clearly fair; `contradicted` numbers clearly wrong.
- Real human emails, very varied length (4 to 35 words) and structure. Never reuse a sentence frame more than twice across your whole set, minimal pairs aside.
- Fields missing from a record are unknown: stating them is `invented`.

Output: one JSON object per line (JSONL):
{"lead":"t0","label":"true","text":"...","fields":["employees"]}
`fields` = record fields that decide the label (`[]` for invented and no_claim).
Write the lines straight to your output file with the Write tool (use one file per 2 leads if easier: add suffix a, b, c). Then check with a short python command that every line parses and counts are right. Reply only "done" and the counts.
