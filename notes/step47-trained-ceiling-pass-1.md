# step47 — the trained pass 1 is in; the ceiling is not measurable yet

Date: 2026-12-05
Design, thresholds and blinding: `src/analyze_trained_ceiling.py` (committed
before pass 1 finished), `data/handscore_ceiling_set.json`,
`notes/rubric-training-given-to-scorer.md`. This note records only what
happened and the one thing about it that is ambiguous.

## 1. State

| | |
|---|---|
| set | 10 ids, seed 20261205, disjoint from all 48 (verified by set difference) |
| pass 1 | **complete, 10/10**, scorer `human:tyler` |
| pass 1 finished | `2026-12-06T01:23:36Z` |
| pass 2 may start | `2026-12-06T13:23Z` — 12h, per `validate_judge.recheck_gap_hours` |
| judge side | 10/10 already present; **no API calls needed** |
| ceiling | **NOT MEASURABLE.** `analyze_trained_ceiling.py` prints `NOT YET MEASURABLE` and returns 0 rather than reporting a null |

**The score values have not been read by the assistant** and will not be
until pass 2 is written, for the reason set out at the end of
`notes/rubric-training-given-to-scorer.md`: the assistant is in conversation
with the scorer across the twelve-hour gap, and a leaked value would turn the
recheck into a measure of what was said in between. Only the count, the
scorer tag and `scored_at` were read.

## 2. ZERO notes again, and it cuts both ways

`handscore`'s `n` option was used on **0 of 10** items, exactly as on the
earlier 100. The training text asked for a note on every in-between item in
as many words, so this is not an omission in the instructions.

**It has two readings and they point in opposite directions:**

- **nothing felt borderline.** This is what the tie-break rule is *for* — an
  item between 2 and 3 becomes decidable the moment "take the lower one" is
  in hand, so a trained scorer may genuinely have had nothing to flag. On
  this reading the absence of notes is **evidence the training worked**,
  before pass 2 is even run.
- **the note step was skipped.** On this reading the contemporaneous record
  of contested items is lost for a second time, and §2b of `step46` still
  cannot be settled from the data.

**The scorer was NOT asked which, and that is deliberate.** Asking "did any
feel in between?" between the two passes would direct his attention at
precisely the items most likely to flip, and a recheck taken afterwards would
be measuring the question. The count is just as informative after pass 2, so
the question is deferred to then. **Ask it after the recheck is written, not
before.**

## 3. What is owed

- pass 2, after `2026-12-06T13:23Z`, then `analyze_trained_ceiling.py`.
- register `analyze_trained_ceiling` in `run_all.py` with a golden **once the
  measurement is complete** — its output changes as scoring advances, so a
  golden taken now would churn.
- the legend fix of `step46` §2c is **still unmade**. Adding the tie-break
  line to the two v2 legends changes the human instrument and so is a
  versioning decision for the user. The trained pass deliberately ran on the
  **unmodified** harness so that the training is the single intervention.
- `step46` §2b's two readings and §2c's third one all stay open until the
  comparison runs.

## 4. Unchanged, and still the real gate on publication

Rule 3: **nothing has been reported to any vendor.** No amount of further
scoring moves that.
