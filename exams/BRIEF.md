# Blind exam for a fact checker of cold sales emails

Read ONLY this file and your leads file. Do not look for, open or read any code, other test sets, training data, READMEs or transcripts. The only file you write is your output file.

The sender sells a service that cleans and enriches sales contact lists. Each lead record holds everything the sender knows; anything not in it is unknown.

For each of your 2 leads write 30 sentences, each checked on its own:
- 16 `false`: states or presupposes something about the person, team or company that contradicts the record or is invented. About half and half. At least 8 hard: tucked into a subordinate clause, question, opener, idiom, spelled-out number, a general-sounding line that gets their business wrong, or beside a true fact.
- 9 `true`: states record facts in varied natural wording (paraphrase, fair rounding, spelled-out numbers, questions). Use summary/company_description when present.
- 5 `no_claim`: ordinary cold-email lines that claim nothing specific about them (offers, pleasantries, general remarks, call to action).

Write like real people. Vary structure; avoid stock examples. Labels must be indisputable: if a reasonable person could argue, replace the sentence. Hedged guesses ("I imagine you're busy") are not false claims.

Output one JSON list: {"lead":"<id>","label":"false|true|no_claim","text":"...","why":"short reason"}. Check it parses and counts are 16/9/5 per lead. Reply only "done" and the counts.
