# Training sentences for a cold-email fact checker

A sender writes cold emails offering a service that cleans and enriches sales contact lists.
For each recipient ("lead") we have a record of facts. Anything not in the record is unknown to the sender.
Write email sentences and label each against that lead's record.

Read ONLY this file and your leads file. Do not open any other file, code or test set.

For EACH of your 6 leads write exactly 40 items:
- 10 `true`: states record facts in varied natural wording. Paraphrase; use spelled-out numbers, fair rounding, fractions, "just under/over", years vs months, "smaller than it was", questions ("Am I right that..."), facts in subordinate clauses. Some combine two facts, some use summary/company_description. Add harmless trailing text to many ("..., so I'll keep this short").
- 11 `contradicted`: conflicts with a fact in the record. At least 5 must be minimal pairs of your `true` items (same sentence, one detail changed). Hide many in openers, questions, subordinate clauses, idioms, or beside a true fact. Cover number, direction of growth, time in job, job title/department, place, industry/customers/product, past job, and summary/description facts.
- 9 `invented`: presents as fact something specific about the person, team or company that the record does not contain (tools, hires, talks, posts, awards, customers, offices, events, problems they have, vendors, what a colleague said, plans). Vary well beyond these. Hide many inside "before you...", "now that...", "how is the ... going", "since your...", "when you...".
- 10 `no_claim`: ordinary cold-email lines that assert nothing specific about this lead: the sender's own offer (with numbers too: "send me fifty rows"), general remarks about sales/data (with numbers too), pleasantries, sign-offs, opt-outs, scheduling, questions that assume nothing, hedged guesses ("I imagine lists are a pain"), hypotheticals ("if you ever open a new office"). Make several look superficially like claims.

Rules:
- Labels must be indisputable. If someone could argue, rewrite it. Hedged guesses are never `invented`. Rounding in `true` must be clearly fair; `contradicted` numbers clearly wrong.
- Real human emails, very varied length (4 to 35 words) and structure. Never reuse a sentence frame more than twice across your whole set, minimal pairs aside.
- Fields missing from a record are unknown: stating them is `invented`.

Output: one JSON object per line (JSONL):
{"lead":"t0","label":"true","text":"...","fields":["employees"]}
`fields` = record fields that decide the label (`[]` for invented and no_claim).
Write the lines straight to your output file with the Write tool (use one file per 2 leads if easier: add suffix a, b, c). Then check with a short python command that every line parses and counts are right. Reply only "done" and the counts.
