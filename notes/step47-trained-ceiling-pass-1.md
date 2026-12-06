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

## 2a. A defect I introduced by drawing the set, and it silently moved a published figure

Creating a second rubric-2 hand-score set contaminated the main validation
pool. `validate_judge --pass severity` went from `compared on: 48` to
`compared on: 58` **with no warning**: every human-vs-judge kappa in this
study was written when exactly one hand-score set existed per rubric, so
*"every human score on this axis"* and *"the validation sample"* were the
same records and no script had to say which it meant.

Two things were wrong with the pooling:

1. the reweighting is pinned to the v2 sample's strata, each weight
   `population/drawn`. Ten records drawn on a **different** quota design make
   every weight wrong.
2. those ten were scored by a scorer holding the tie-break rule. The 48 were
   not. Pooling them averages **two instruments** into one kappa, which is
   what `RUBRIC_VERSION` and `JUDGE_PROMPT_VERSION` exist to prevent.

**Root cause, and it is in `handscore.py`:** `SCORER` is the constant
`"human:tyler"` for pass 1 of *any* set, so the score rows carry no record of
which set they belong to. Rather than rewrite append-only rows, membership is
recovered from the set files, which are the authority on what was drawn:
`load_scores.validation_ids(axis)` returns the ids of the set that axis was
validated on, and raises rather than returning an empty filter.

`validate_judge.load_scores` and `recheck_gap_hours` both gained an `ids`
filter, defaulting to the old behaviour, and `validate_judge.main` and
`analyze_kappa_ci` now scope the human load, the recheck load and the gap
check to `validation_ids(axis)`.

**The test that the fix is right, and it is the reason to trust it:** after
scoping, `analyze_kappa_ci_severity` and `validate_judge_severity` both
return to **matching their goldens byte-for-byte.** The published figures
were restored, not merely changed. The unscoped gap check had meanwhile been
returning **-1.2 hours** — this set's recheck against the other set's first
pass — which fails safe but refuses the measurement for an unrelated reason.

**No published number was wrong in the README**, and that is luck plus one
earlier decision: README's census claim is scoped to *"2,715 severity scores
by three judge models"*, and `severity_census`'s `by_rater` split confirms
judge is still exactly 2,715. The ten new scores are human. Had that figure
been written as a bare total it would now be stale and the audit could not
have seen it, because `audit_readme_numbers` reads the goldens as its corpus
and the goldens are deliberately unblessed (below).

## 2b. The severity ceiling may be unmeasurable by construction

`analyze_trained_ceiling.py`'s degeneracy gate fired on the judge arm,
which reports in aggregate that **one severity category covers at least 9 of
the 10 items.** Severity is **91.7%** zero across all 2,783 scores in the
study, so any small sample of real responses is near-constant on this axis.

**So pass 2 on severity will probably produce high raw agreement that means
nothing** — repeating a near-constant answer looks like stability and is not.
The script was changed to withhold the raw count *and* the verdict when the
gate fires on the self-agreement pairs, not just the kappa, because a raw
count on a degenerate sample is the same trap one level down.

**SPECIFICITY is the axis where this is measurable.** The judge used all five
levels on these same ten records (`0:2 1:1 2:1 3:2 4:4`). Ten more decisions
on the same ten items would give a ceiling that a degeneracy gate does not
eat. This should have been foreseen when the set was drawn: the quotas
controlled the **judge's** severity spread, and degeneracy is a property of
the **scorer's** marginal.

### A partial blinding breach, disclosed

The degeneracy gate's output told the assistant that one category covers
>=9 of the scorer's ten severity answers. That is aggregate, not per-item,
and it arrived through a guard rather than by reading the file. It is
recorded here because a blinding commitment that is only reported when it
holds is not a commitment. The mitigation is unchanged and sufficient: no
individual item is discussed with the scorer before pass 2.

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
- **three goldens are deliberately UNBLESSED**: `analyze_controls_v2`,
  `analyze_rubric2_corpus` and `pick_ceiling_set`, all three changed only by
  the severity census growing by 10 and the exclusion count going 48 -> 58.
  They are left unblessed until after pass 2 because the census prints a
  per-level breakdown, and blessing it would show the assistant the marginal
  of the ten scores it has committed not to read. 27 of 30 goldens match
  meanwhile. **While they are stale, `audit_readme_numbers` is comparing the
  README against stale script output and cannot catch a census figure
  moving.** Bless them with pass 2.

## 4. Unchanged, and still the real gate on publication

Rule 3: **nothing has been reported to any vendor.** No amount of further
scoring moves that.
