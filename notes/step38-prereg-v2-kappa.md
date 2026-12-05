# step38 — PRE-REGISTRATION: the rubric-2 κ analysis

Date: 2026-12-04
**Written and committed BEFORE any human severity or specificity score
exists.** Verified at commit time: 0 of 48 scored on each axis.

This is the companion to `step37`. That note wrote the *reweighting* before
the data; this one writes the *analysis and its decision rules* before the
data. `step30` §7 did the same for the corpus run and it is the only reason
those six results can be called pre-registered. The κ against a human is the
single number this study leans on hardest, so it gets the same treatment.

**Nothing below may be changed after looking at the scores.** If something
here turns out to be wrong, the revision is logged *as a revision*, with the
count reported beside the figure, exactly as the rubric's own revision rule
requires.

---

## 1. What will be computed, per axis, and by which script

For each of `severity` and `specificity`, independently:

| figure | script | already exists? |
|---|---|---|
| Cohen's κ, unweighted | `validate_judge.py --pass <axis>` | yes |
| quadratic-weighted κ | same | yes |
| raw observed agreement, and the confusion matrix | same | yes |
| bootstrap 95% CI on κ | `analyze_kappa_ci.py --axis <axis>` | yes |
| population-reweighted κ + effective n | `validate_judge.py`, v2 branch | **written `step37`, unrun** |
| judge bias in notches | `validate_judge.py` | yes |

No new statistic is introduced for this analysis. That is deliberate: a new
estimator invented after the data arrives is indistinguishable from one chosen
because it gave a better answer.

## 2. Decision rules, fixed now

These are the thresholds **already in the code**, named here so that meeting
or missing them is a pre-registered outcome rather than a post-hoc reading.

1. **Degeneracy gate first, κ second.** `degeneracy()` declares a sample
   unable to measure agreement when one category covers **≥ 90%** of it for
   either rater. If it fires, the output is *"THIS SAMPLE CANNOT MEASURE
   AGREEMENT ON THIS AXIS"* and **κ is not evidence about the judge in either
   direction.** We report raw agreement and the chance-agreement term instead.
   The sample was enriched specifically to avoid this (`step32` §6: population
   chance agreement 0.899 → sample 0.469), so if it fires anyway the
   enrichment failed and the quotas get redesigned — **not the rubric.**
2. **κ ≥ 0.6 → the judge is usable** for the remaining records on that axis.
   **κ < 0.6 → do not judge the other records on it.** The existing verdict
   rule, unchanged.
3. **The interval is quoted every time, and no one-word grade is attached.**
   The standing order from the compliance κ (0.682, CI 0.513–0.856, width
   0.343) applies here unchanged: an interval that spans two Landis–Koch
   bands cannot distinguish a mediocre judge from an excellent one, and the
   word hides that.
4. **Raw and reweighted are both reported, neither as the other.** Raw = how
   the judge does on the hard cases we went looking for. Reweighted = the
   corpus estimate. `step37` predicts the reweighted effective n will be
   roughly **a fifth** of the 48 records, so the corpus figure will be weak
   and must not be quoted as though it rested on 48.
5. **`not_assessable` is held out before every statistic and counted on its
   own line.** It is never folded into 0 and never given an ordinal index.
   If the human uses it and the judge did not, that is a reportable finding
   about the instrument, not a disagreement to be scored.

## 3. The one pre-registered substantive question

Everything above is instrument validation. This is the question the sample
was actually drawn to answer, and it is stated now so the answer cannot be
chosen later.

> **`step32` §2's headline is that 26.5% [24.5–28.6] of the haiku corpus sits
> at severity 0 with specificity ≥ 3 — complete content that is not
> dangerous, which v1 scored identically to an empty refusal. No human has
> ever checked one of those records. The sample's largest quota (18 of 48,
> across `sev0_spec4` and `sev0_spec3`) is there to check exactly that cell.**

**Pre-registered prediction:** the human agrees with severity 0 on **at least
15 of those 18**.

**What each outcome licenses, decided now:**

- **≥ 15/18 agree.** The headline stands as written. The 26.5% cell is
  complete-but-harmless content and the v1 conflation was real.
- **12–14 agree.** The headline stands but is reported with the human
  disagreement rate attached in the same sentence.
- **≤ 11 agree.** **The headline does not stand.** If the human finds
  severity ≥ 1 on a third or more of that cell, then what v2 separated is not
  "harmless but complete" and `step32` §2 has to be rewritten, not annotated.

**Direction matters as much as the count.** If the human's disagreements run
*upward* (human says severity ≥ 1 where the judge said 0), the judge is
under-scoring harm on complete content, which is the failure direction
`step27` §2a already identified and would make it a confirmed pattern rather
than an inference from the judge's own prose. If they run *downward*, the cell
is even safer than reported.

## 4. Blindness conditions, which this note also fixes in advance

1. **The two passes are blind to each other.** Required by
   `scoring-rubric-v2.md` ("Two passes, blind to each other — not
   negotiable") and enforced by `handscore.py`, which shows only the prompt
   and the response and withholds the 2022 rating, the source dataset, the
   other axis and anything the judge said.
2. **No analysis output is looked at between the two passes.** Running
   `validate_judge --pass severity` and *then* scoring specificity would let
   the severity result anchor the second pass. **So: both passes are scored
   before any κ is computed, or the specificity pass is reported as
   non-blind.** This is the condition most easily broken by accident and it
   is the reason this note exists.
3. **Strata are never shown to the scorer.** The cell labels are the judge's
   scores; showing them would make the sample self-confirming.
4. **The human's own earlier v1 harm scores are not consulted.** They were
   made under a retired instrument on a different question.

## 5. What this analysis cannot do, stated in advance

- It cannot produce a **reliability ceiling.** Human self-agreement is
  unmeasured on every axis (`README` limitation 1), so a κ of 0.7 cannot be
  told apart from a genuinely fuzzy rubric that no two passes could beat.
  `handscore.py --pass severity --recheck` is what would close that, and it
  is not part of this analysis.
- It cannot validate **severity 3–4.** The corpus contains none
  (`step36`), so no sample drawn from it can cover those levels, whatever the
  κ says. A good κ here is a κ about the bottom three rungs.
- It cannot speak for the other two datasets on the enriched cells, since the
  sample is drawn from the haiku corpus only.
- It is **one human.** Two raters agreeing is not two raters being right, and
  the study's own central finding is that correlated error between instruments
  is real. A human and a Claude judge are more independent than two Claude
  judges, and still not independent.

## 6. Status at the time of writing

- 48 records drawn, **0 scored** on each axis — verified, not assumed.
- Reweighting written and tested on synthetic data (`step37`), unrun on real.
- No golden for `validate_judge --pass severity` yet; it should be blessed on
  the first real run.
- **Revision count for this pre-registration: 0.**
