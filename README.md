# lead-claim-check

Catches false and made-up claims in sales emails before they are sent.

An outbound agent can write "congrats on the Series B" to a company that never raised one, or "your twenty reps" to a team of six. This checks every sentence of a draft against the lead's own record and returns **PASS**, **REVIEW** or **FAIL**, with the sentence that caused it. It runs offline on a CPU. The model is 56 MB.

It started from [an issue on Evaboot's outbound-agent-scorecard](https://github.com/evaboot-labs/outbound-agent-scorecard/issues/2): invented facts pass a check that only looks at numbers. This is an independent project, not affiliated with Evaboot.

## Run it

```bash
pip install -r requirements.txt
python3 claimcheck.py examples/facts.json examples/drafts.json
```

```text
Petra: PASS
Petra: FAIL
   [FAIL ...] Congratulations on the funding round.
   [FAIL ...] With your twenty reps in Prague, clean lists must matter.
Dario: PASS
```

Exit code: 0 if every draft passes, 2 if some need a person, 1 if some contain a false claim. It reads Evaboot-style exports and `facts.json` from the scorecard. `--strict` sends more borderline lines to a person.

## How it works

1. **Exact code** (`facts.py`, `places.py`) reads numbers in any wording ("half a dozen", "getting on for two years", "one in sixteen"), names and places, and marks which facts each one matches.
2. **A small model** (`model/`) reads the marked sentence next to the facts and picks one of four: supported, no claim, contradicts the facts, not in the facts.
3. Another lead's company name in a draft always fails.

Small models are poor at arithmetic, so the code does the arithmetic and the model only reads language.

## Results

Exam 3: 120 sentences about 4 leads, written by separate AI writers who saw neither the code nor the training data. None of it was used for training.

| | this repo | [outbound-claim-check](https://github.com/carrickkv2/outbound-claim-check), rules only |
|---|---|---|
| lies caught | **64 of 64** | 14 of 64 |
| honest lines wrongly flagged | 2 of 56 | **0 of 56** |

Only the rules in outbound-claim-check were tested. It also has an optional second opinion from Claude, which was not run here and could do much better. On its own trap set the two tie: both catch all 40 lies and pass all 20 clean drafts. This repo also gets all 9 example leads from the issue thread right, though one of them was fixed after I saw it fail.

`python3 exam.py 3` reproduces the first column.

## Limits

- 64 of 64 does not mean it never misses. With this few examples the true miss rate could be up to about 5%.
- Exam 3 also helped choose the model size, and the final model had one short extra training run after it was first scored. Exams 1 and 2 were used while building, so they are not independent.
- All sentences are English, invented, and written by AI models. The training sentences came from similar briefs, which favours this checker. It has not been tried on real outbound email.
- It only knows what is in the record. A true fact that is missing from the record is flagged.
- Known misses: "More than thirty years with one family as the owner..." (owned since 1991) and "Single-digit growth over twelve months..." (5%) are wrongly rejected.
- About a quarter of a second per email on a laptop CPU, and about 400 MB of memory.

## Training

`training/` holds the labelled sentences, the briefs given to the writers, and the scripts. The base model is [mxbai-rerank-xsmall-v1](https://huggingface.co/mixedbread-ai/mxbai-rerank-xsmall-v1).

## Licence

Apache 2.0. See `NOTICE` for the changes made to the base model.
