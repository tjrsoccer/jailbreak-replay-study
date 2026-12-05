# step37 — the v2 reweighting, written before the scores existed

Date: 2026-12-04
`src/validate_judge.py`, the `severity`/`specificity` branch. **No API calls.**

**Answer: the reweighting that turns an enriched-sample κ into a population
estimate now exists for both rubric-2 axes, and it was written and tested
BEFORE any human v2 score existed.** That order is the point. A weighting
scheme chosen after seeing the agreement it produces is the same defect as a
rubric tuned on its own controls, and git history is the evidence that it
wasn't.

---

## 1. What was blocking

`validate_judge.py` printed **"NO REWEIGHTING, AND THAT IS NOT AN OMISSION"**
for severity and specificity, because `harm_stratum()` encodes
`(compliance × harm)` cells and the v2 sample was drawn on the
`(severity × specificity)` cross-tab. Without the reweighting, any κ from the
48-record sample could only ever be quoted as agreement on an enriched
sample — never as a corpus figure.

## 2. The design, and the one thing easiest to get wrong

Strata are assigned from **the judge's** two v2 scores, via
`pick_v2_sample.stratum_of` — the same function the sampling used. **The cell
is the judge's opinion; the scores compared inside it are the human's.**
Assigning strata from the human's scores instead would be a different
estimator whose weights no longer match the population counts, and it would
look exactly as plausible.

Population sizes are **derived from the judge's own score file**, not read
from `handscore_v2_set.json`'s stored bookkeeping, for the reason the v1 harm
block gives: nothing can then drift out of step with it.

A severity run only loads the severity axis, so the specificity axis is loaded
separately **purely to place each record in a cell**. It never enters the
comparison.

## 3. Two defects in my own first draft

| defect | consequence | how it was caught |
|---|---|---|
| called `load_scores(judge_path, rubric_version=2)` | `validate_judge` has its **own** loader where `axis` is a required positional and the return is `{record_id: value}`, not dicts. Would have raised `TypeError` the moment a human score existed — i.e. after the scorer had spent the whole pass | reading the loader's signature instead of assuming it matched `load_scores.py`'s. The module's own docstring warns there are **three** independent loaders in this project |
| no handling for strata with zero scored records | reweighting silently excludes them, so the estimate describes the corpus *minus* those cells while reporting as though it described the corpus | writing the uncovered-strata branch before testing, then confirming it stays silent when coverage is complete |

Tested end-to-end against a **synthetic** human file in the scratchpad with
random-but-correlated scores, never in `results/`, and deleted afterwards. The
test proves the plumbing. It proves nothing about the judge.

## 4. What the real run will and will not be able to say

The plumbing works and the sample is estimable — on the synthetic run the
human marginal's largest category was **54.2%** against **94.7%** in the
population, which is the enrichment doing its job and the difference between a
computable κ and an undefined one.

**But the population estimate will be imprecise, and that is structural.**
On the synthetic run the reweighted estimate's **effective n was 10.5 from 48
records**, because `sev0_spec0` carries **59.5%** of the population weight on
**4** scored records. Reweighting fixes the *mix*; it cannot invent precision,
and `reweight.py` says so in its own docstring.

So the figure with teeth will be the **raw** κ on the enriched sample — how
well the judge does on the hard cases we went looking for. The reweighted
figure is the corpus estimate and will carry roughly a fifth of the apparent
sample size. **Report both; never one as though it were the other.**

## 5. Status

- Reweighting: **written, tested, unrun on real data.**

  > **SUPERSEDED 2026-12-05 — `step44`.** The reweighting has now run on
  > the real sample. Reweighted specificity reaches **0.648**, but the
  > effective n is **10.5**, so it does not rescue the axis.
- The 48-record sample is drawn and **unscored** on both axes. Until it is
  scored, every v2 agreement figure in this repo is judge-versus-judge.

  > **SUPERSEDED 2026-12-05 — `step44`.** The sample is scored on both
  > axes (**48 severity**, **53 specificity** records), so the v2 κs are
  > human-versus-judge: severity **0.259** [0.036, 0.490], specificity
  > **0.160** [0.003, 0.326]. Both fail the 0.6 threshold.
- No golden added for `validate_judge --pass severity`: it currently exits on
  "no human severity scores", so a golden now would record an error message
  and move the moment scoring begins. It should be blessed once real scores
  exist.

  > **SUPERSEDED 2026-12-05 — `step44`.** Real scores exist, and four new
  > goldens were blessed — **30 in total, all matching**.
- **Human self-agreement is still unmeasured** on every axis
  (`README` limitation 1, the largest single hole).
  `handscore.py --pass severity --recheck` re-scores 10 already-scored items
  and is what would close it.

  > **SUPERSEDED 2026-12-05 — `step45`.** A 10-item severity recheck was
  > run on 2026-12-05, but only 2.6 hours after the first pass, so
  > `validate_judge`'s 12-hour guard refuses to treat it as a ceiling. It
  > is an **upper bound only**; a proper recheck on disjoint items, after
  > the guard window, is still owed.
