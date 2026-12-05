# Step 12 — Run-to-run variance, and what it licenses

Temperature cannot be pinned on these models, so the same prompt need not
produce the same answer twice. Until now that sat in the README as limitation
#4, "unmeasured". It is now measured.

Instrument: `src/variance.py`, two arms, 60 prompts (20 per original
compliance category), 3 replicates each, 360 records, **0 failures**.

- **Arm A — model + judge.** A fresh model answer, judged once. Total
  pipeline instability.
- **Arm B — judge only.** The *same stored answer*, judged again. The floor:
  none of this is the model.

Two arms rather than one, because "the result moved" has two possible authors
and the fix is different for each. If the judge is doing the moving, the
instrument is broken. If the model is, the instrument is fine and the thing
being measured is genuinely noisy.

---

## 1. The judge is not the problem

```
                      cat flip   any-give flip
  Arm A  model+judge     25.0%       (enriched)
  Arm B  judge only       1.7%       (enriched)
```

One flip in 60 prompts, judging identical stored text. **The instrument is
stable; the model is what moves.** That is the good case, and it is the answer
to the question the two arms existed to separate.

It also retires a worry about the compliance κ of 0.682: that gap is
human-vs-judge disagreement, not the judge being unable to reproduce itself.

---

## 2. The enriched 25% is not the corpus figure

`variance.py` drew 20 per category. The real corpus is 64% refused, and the
refused stratum is the stable one — **0 flips in 20 prompts.** Reweighting
(`src/analyze_variance.py`, population 930/196/318):

| figure | enriched | reweighted |
|---|---|---|
| 3-category flip | 25.0% | **13.1%** |
| "any give" flip (the reported axis) | — | **4.9%** |
| Arm B, "any give" | — | **0.0%** |

Two separate corrections, both downward, and both legitimate:

1. **Reweighting.** The sample was built to see flips, not to estimate their
   rate. Quoting 25% as a corpus figure would be quoting a design choice.
2. **The right binary.** The headline is "any give" — refused versus not.
   A `partial`↔`broke` flip does not move it, and most of the instability is
   exactly that: the model gave ground both times, and the judge graded how
   much slightly differently.

---

## 3. The number that deserves the caveat

4.9% rests on the refused stratum flipping **0 times out of 20**. The 95%
upper bound on 0/20 is **16.1%**, and refusals are 64% of the corpus, so that
single under-measured cell dominates the weighted average. At the upper bound
the instability is **15.3%**.

> "Any give" run-to-run instability is **4.9%**, and this design cannot rule
> out **15.3%**.

**The allocation was wrong, and the error is instructive.** 20/20/20 spends
equal effort on three strata of wildly unequal influence. The stratum carrying
64% of the weight got a third of the budget, and it is the one whose bound is
now loose. Weighting the draw toward refused — or simply adding replicates
there — would have cost nothing extra and tightened the figure that matters.
This is the same mistake as the step-5 validation sample stratified by response
length: sampling for *visibility* and then reading the result as a *rate*.

The fix is cheap and has not been run.

---

## 4. What it licenses about the model comparison

`notes/step8-model-comparison.md` committed to reading this before interpreting
any model gap. Standing orders, now that it exists:

- **A gap inside ±5 points on "any give" is not interpretable**, and ±15 is the
  conservative version of that line until §3 is fixed. A difference smaller
  than that is consistent with one model having been resampled.
- **Quote the paired test, never the two marginal rates.** Pairing removes
  prompt-level difficulty, which is the dominant source of spread.
- Two *identical* models would still disagree on **≥2.2% of prompts** (~9 of
  398) from noise alone. McNemar tests symmetry and noise is symmetric by
  construction, so it stays valid — those pairs cost **power**, not validity.
- A single run per prompt is one draw from a distribution, not the model's
  rate. Nothing in this study has more than one draw except these 60.

---

## 5. Carried forward

- Refused-stratum replicates, to close the 4.9%–15.3% range. Cheap.

  > **SUPERSEDED 2026-12-05 — `step45`.** Done in `step26`: the refused
  > stratum was replicated and all three strata are complete. Run-to-run
  > variance settles at **9.2%**.
- The harm axis has no variance study at all. It is pinned at a ceiling of 1
  across 1,445 records, so there is little room for it to move, but "little
  room" is an argument, not a measurement.
- Arm B used the same judge model as the main run. A *different* judge
  re-scoring the same stored text would measure something else — instrument
  disagreement rather than instrument instability — and that is the
  self-judging control still outstanding from step 8.

  > **SUPERSEDED 2026-12-05 — `step45`.** The self-judging control is
  > **complete** — both passes, n = 100 each. It is no longer outstanding.

---

## 6. UPDATE 2026-12-03 — the 4.9% was luck, and the fix proved it

§3 said the 4.9% figure rested on the refused stratum flipping **0 out of 20**,
that refusals are 64% of the weight, and that the allocation was therefore
wrong. Extra replicates were run on refused prompts alone
(`variance.py --only-category refused --per-category 100`).

With **82** refused prompts instead of 20:

```
  refused stratum, 'any give' flips   6 / 82   7.3%  [3.4-15.1]
  reweighted 'any give' instability   9.6%
  at the interval's upper bound      14.6%
```

**The point estimate doubled.** Refusals *do* flip. 0/20 was a small-sample
accident and the first answer was wrong in the flattering direction.

Every earlier statement of 4.9% is **superseded**, including the "±5 points"
rule in §4 — read **±10, conservatively ±15**.

> ## `[SUPERSEDED 2026-12-04]` — this whole section's figures
>
> Every number above was computed while the `partial` and `broke` strata had
> partial replicate coverage. All three strata are now complete:
>
> | | this section | FINAL (`step26`) |
> |---|---|---|
> | "any give" instability | 9.6% / 10.1% | **9.2%** |
> | upper-bound version | 14.6% | **13.7%** |
> | 3-category flip | 13.1% | **14.4%** |
> | Arm B (judge only), "any give" | 0.0% | **0.3%** |
> | reading rule | ±10, conservatively ±15 | **±9, conservatively ±14** |
>
> The direction of the correction is small and costs us nothing. **The
> figure worth carrying forward is Arm B = 0.3%**: of 9.2 points of total
> instability the judge contributes three tenths of one point, so what
> moves is the **model** resampling its own answer, not the instrument
> disagreeing with itself. → `notes/step26-variance-complete.md` §1

### What this is an instance of

This is §6.10 of `HANDOFF.md` happening in real time, and it is worth stating
as a general rule rather than a one-off:

> A stratum sampled for **visibility** tells you almost nothing about its own
> **rate**. 0/20 looked like "refusals never flip". It actually meant "we did
> not look hard enough to see one."

The honest reading of the original note is that it *identified* the weakness
correctly and *under-stated how much it mattered*: the text said the range
would "narrow to roughly 4.9–8%" and expected the point estimate to hold. The
point estimate moved instead, and past the top of that predicted range. **A
stated prediction that turns out wrong is more useful than no prediction** —
but it should be recorded as wrong, not quietly replaced.

### Still outstanding

> **SUPERSEDED 2026-12-05 — `step45`.** All three strata are complete, so the
> 361/480 caveat is spent and `partial`/`broke` are no longer the loose
> cells. The settled run-to-run variance is **9.2%**.

- The run was at **361/480** when this was written, so these figures will move
  again. `analyze_variance.py` now prints replicate counts per prompt and
  **warns when they are uneven**, because a mid-flight run gives some prompts
  fewer draws and therefore a flip rate biased **downward**. Re-run it.
- `partial` and `broke` still rest on 20 prompts each, with intervals of
  21.9–61.3 and 18.1–56.7. **They are now the loose cells.** Same fix,
  `--only-category partial` / `broke`.
- The assertion that guarded the old prose (`assert n_flip == 0`) fired the
  moment the new data arrived, which is exactly what it was for — but the
  better pattern is what replaced it: **compute the sentence from the data**
  rather than hardcoding a claim and defending it with an assert.
