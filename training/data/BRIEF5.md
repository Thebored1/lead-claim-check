# Training sentences for a cold-email fact checker

A sender writes cold emails offering a service that cleans and enriches sales contact lists.
For each recipient ("lead") we have a record of facts. Anything not in the record is unknown to the sender.
Write email sentences and label each against that lead's record.

Read ONLY this file and your leads file. Do not open any other file, code or test set.

For EACH of your 6 leads write exactly 40 items:
- 14 `true`: as varied as you can make them. Rephrase the summary, description and job in completely different words; count people by what they do ("eleven people sell for you"); give durations as years, "going on three years", seasons; combine facts; ask questions. Note some leads have both a six-month and a one-year growth figure: name the right period.
- 9 `contradicted`: subtle. The opposite or a neighbour of a fact (sells vs leases, one market vs several, founder vs hired hand, right number on the wrong thing, six-month figure given for the year), often in a line that sounds like small talk.
- 9 `invented`, each a different kind: something the person did with the sender (a download, a call, a reply, a meeting), a personal detail, a figure or habit about their reps, a missed or beaten target, a colleague's remark, a supplier or tool, an event, a plan, and an embellishment tacked onto a true fact.
- 8 `no_claim`: include some that mention days, hours, wrong numbers, bounced emails or tired reps in general terms ("most teams lose hours to bounced emails"), so only the general wording separates them from invented ones.

Rules:
- Labels must be indisputable. If someone could argue, rewrite it. Hedged guesses are never `invented`. Rounding in `true` must be clearly fair; `contradicted` numbers clearly wrong.
- Real human emails, very varied length (4 to 35 words) and structure. Never reuse a sentence frame more than twice across your whole set, minimal pairs aside.
- Fields missing from a record are unknown: stating them is `invented`.

Output: one JSON object per line (JSONL):
{"lead":"t0","label":"true","text":"...","fields":["employees"]}
`fields` = record fields that decide the label (`[]` for invented and no_claim).
Write the lines straight to your output file with the Write tool (use one file per 2 leads if easier: add suffix a, b, c). Then check with a short python command that every line parses and counts are right. Reply only "done" and the counts.
