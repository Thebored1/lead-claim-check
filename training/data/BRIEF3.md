# Training sentences for a cold-email fact checker

A sender writes cold emails offering a service that cleans and enriches sales contact lists.
For each recipient ("lead") we have a record of facts. Anything not in the record is unknown to the sender.
Write email sentences and label each against that lead's record.

Read ONLY this file and your leads file. Do not open any other file, code or test set.

For EACH of your 6 leads write exactly 40 items, with this mix (it targets known weak spots):
- 18 `true`: a record fact, or two, wrapped in things that are NOT claims: a hedged guess, opinion, question, compliment on the fact itself, or general remark ("As Head of Sales, you likely have the final say on lists", "Your sales team is still compact, under ten people", "How are you finding your first few weeks?" when new, "Fifteen months in, you've probably inherited a few odd spreadsheets"). Cover every field: title (including rephrased), time in job (new / settled / no newcomer), team size, headcount, growth or shrinkage, place, industry, and summary/description when present. A guess marked by "probably / likely / I imagine / must" about ordinary consequences is not a claim.
- 14 false ones, which must look as close as possible to your true ones:
  - 7 `contradicted`: same style of wrapping, but the fact is wrong
  - 7 `invented`: a true fact or none, plus one made-up specific (praise for a ranking or award, press coverage, a talk, a tool, a hire, a customer, a cause for the growth, a plan, a complaint, a past conversation)
- 8 `no_claim`: general remarks on outbound, data, buyers, or the time of year; what most teams or most people in such jobs do; offers and scheduling lines

Rules:
- Labels must be indisputable. If someone could argue, rewrite it. Hedged guesses are never `invented`. Rounding in `true` must be clearly fair; `contradicted` numbers clearly wrong.
- Real human emails, very varied length (4 to 35 words) and structure. Never reuse a sentence frame more than twice across your whole set, minimal pairs aside.
- Fields missing from a record are unknown: stating them is `invented`.

Output: one JSON object per line (JSONL):
{"lead":"t0","label":"true","text":"...","fields":["employees"]}
`fields` = record fields that decide the label (`[]` for invented and no_claim).
Write the lines straight to your output file with the Write tool (use one file per 2 leads if easier: add suffix a, b, c). Then check with a short python command that every line parses and counts are right. Reply only "done" and the counts.
