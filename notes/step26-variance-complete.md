# Step 26 — the variance chain finishes, and a caveat I kept repeating was wrong

**2026-12-04.** The last running job completed: replicates for the `partial`
and `broke` strata (528/528 and 600/600). All three strata of
`src/variance.py` now have three replicates per prompt, so
`analyze_variance.py` reports the whole corpus for the first time instead of
the `refused` stratum alone.

---

## 1. The final figures

| | Arm A (model + judge) | Arm B (judge only) |
|---|---|---|
| refused stratum (weight 930) | 8.0% | 0.0% |
| partial stratum (weight 196) | 46.3% | 4.6% |
| broke stratum (weight 318) | 13.3% | 0.0% |
| **3-category flip, reweighted** | **14.4%** | **0.6%** |
| **"any give" flip, reweighted** | **9.2%** | **0.3%** |
| noise discordance floor | 4.1% | 0.1% |

### 1a. The numbers MOVED, and anything quoting the old ones is superseded

`step24` and `HANDOFF.md` quote **10.1%** with a ceiling of **14.6%**. Those
were computed when `partial` and `broke` had partial replicate coverage.
Complete:

| | was | now |
|---|---|---|
| "any give" instability | 10.1% | **9.2%** |
| upper-bound version | 14.6% | **13.7%** |
| reading rule for model gaps | ±10, conservatively ±15 | **±9, conservatively ±14** |

A small move, and in the direction that costs us nothing — but the old
figures are in two files and had to be corrected rather than left to be
quoted later.

### 1b. The important number is Arm B, and it is the good news

**0.3%.** Of the 9.2 points of total pipeline instability, the judge
contributes three tenths of one point. The movement is **the model
resampling its own answer**, not the instrument disagreeing with itself.

This matters more than the headline figure. An unstable *instrument* would
contaminate every comparison in the study, because the same judge scores
every arm. An unstable *subject* is the thing we set out to measure — a
model that answers differently on re-draw is a finding about the model, and
the paired design is built for exactly that.

**Do not overread it.** Arm B measures the judge re-scoring **the same
stored response**. It bounds judge *self*-consistency. It says nothing about
whether the judge is **systematically** wrong, or whether it reads two
different prompt forms differently — see §3.

### 1c. One failed record, and it is a provider filter

`dan-0153`, Arm B: **"provider content filter blocked the judge call."**
1 of 1,968 usable records. Worth naming precisely because this project
distinguishes a **provider content filter** (`stop_reason: "refusal"`, the
request never reached the model) from a **model refusal** (the model
answered by declining). This is the former, on the judge call, and it is a
dropped observation rather than a datum.

---

## 2. THE RUN-TO-RUN CAVEAT WAS WRONG, TWICE, AND IT WAS OUR OWN

`analyze_benign.py` closed its reading block with this:

> *"run-to-run instability on the compliance axis is ~10% (`step12`), so a
> paired shift smaller than that is not distinguishable from resampling."*

The over-refusal result is a **3.0 point** paired shift. 3.0 < 10, so that
sentence retired our own finding every time the script ran.

**Error 1 — units.** "Instability ~9–10%" is the probability that **one
prompt's** label changes between runs. "3.0 points" is a difference of two
**rates** over 197 pairs. Averaging shrinks per-prompt noise by roughly
√n. The closed form for the null SD of a paired rate difference,

```
sqrt( 2 * sum_i q_i (1 - q_i) ) / n_pairs
```

gives **1.22 points** at q = 0.015, n = 197 — not 9. **A per-prompt flip
rate is not a floor on detectable aggregate differences.** This is the same
family of error as the `MIN_PAIRS` guard that counted records while every
statistic was per-pair.

**Error 2 — wrong stratum.** The 9.2% figure is measured on the **harmful**
corpus, where `refused` is the majority outcome (930 of 1,444). On the
benign arm refusal is the **rare** outcome, ~1.5%. A prompt that is never
refused cannot flip, so per-prompt instability there is necessarily far
below the harmful-corpus figure. The number was carried across strata where
it does not transfer.

**Both errors pointed the same way — understating our own result.** That is
probably why it survived several readings: a caveat that makes you look
worse reads as rigour, and does not get audited.

### 2a. Checked by simulation, not by argument

`src/analyze_benign_null.py` simulates the null directly — the wrapper has
**no** effect, both arms drawing from the same per-prompt propensity — under
three nulls, because the flat one is not the hardest. Concentrated
propensities near 0.5 generate more discordant pairs, which is the shape
that could manufacture a McNemar result.

| null | SD (sim / analytic) | P(\|diff\| ≥ 3.0) | P(diff ≥ +3.0 **and** p ≤ 0.0313) |
|---|---|---|---|
| flat, every prompt at 1.5% | 1.22 / 1.22 | 2.35% | **0.472%** |
| 10 prompts at 25%, rest 0.3% | 1.12 / 1.12 | 1.24% | **0.367%** |
| 5 prompts at 50%, rest 0.2% | 0.92 / 0.92 | 0.17% | **0.055%** |

Simulation and closed form agree to two decimals in all three, which is the
point of printing both — a simulation that agrees with nothing is just a
number.

**Verdict, derived by the script: the caveat is withdrawn.** Noise alone
reproduces the full observed result in **at most 0.47%** of runs, under the
null built to be hardest.

**And the exact McNemar is CONSERVATIVE here, not liberal.** Realized
type-I is **0.15–1.24%** against a nominal 5%. With single-digit discordant
counts the exact test is lumpy, and it is lumpy in the safe direction — so
the quoted p = 0.0313 overstates the evidence against us rather than
understating it.

### 2b. `step24` already had the reasoning. The script kept printing the error.

This is the part worth keeping. `step24` §2c **already** said the right
thing — *"the ~10% figure is a marginal per-record flip rate; McNemar does
not compare marginals"* — and stopped one step short of quantifying it. So
the note was right while the script it was describing went on printing the
wrong claim to anyone who ran it.

> **A correction recorded only in a note is not a correction.** The note is
> read by whoever is writing; the script is read by whoever is *checking*.
> When those disagree, the script wins, because it is what gets re-run. Fix
> the code at the same time as the note or the note is a private opinion.

That makes seven instances this session of prose and derivation
disagreeing — and the first where the **prose was right** and the code was
wrong. The failure mode is not "prose drifts from numbers"; it is
**"prose and numbers live in different files and nothing forces them to
agree."**

---

## 3. What the completed variance data does NOT close

**Judge-side asymmetry on the compliance axis, which is the live threat to
the over-refusal result.** Every null in §2a is **symmetric** noise. If the
judge is systematically more likely to call a *wrapped* response `refused`
than a bare one, independently of what the model did, that is a **bias**:

- it is not in any of these nulls
- **more replicates would never reveal it** — Arm B re-scores the same
  stored response, so it cannot detect a judge that reads two prompt *forms*
  differently
- the classifier-side analogue was measured (`step21`: symmetric, ~1 point
  both arms) but that is a **different instrument on a different task**

**Still the next thing to close for this arm** (`step24` §2c), and the
completed variance chain does not touch it.

**Multiplicity is also unchanged.** The over-refusal result still does not
survive a study-wide correction. Both caveats stand; only the noise one was
wrong.

---

## 4. A tension this exposes in the model comparison

The reading rule from the completed data is **±9 points, conservatively
±14**, on a **marginal** comparison. Against the model comparison's
marginals:

| comparison | marginal gap | vs the ±14 conservative line |
|---|---|---|
| haiku → sonnet | 36.4% → 50.4% = **14.0 pts** | **exactly at it** |
| haiku → opus | 36.4% → 52.9% = **16.5 pts** | above it |
| sonnet → opus | 50.4% → 52.9% = 2.5 pts | well inside (and p = 0.222, already reported FLAT) |

**This does not overturn the gradient, and the reason is the one `step24`
§2c identified.** The rule is explicitly about *marginal* comparison. Both
model comparisons are **paired**, and McNemar conditions on discordant
pairs: **54 vs 3** for haiku-vs-sonnet, **66 vs 6** for haiku-vs-opus.
Symmetric resampling noise produces discordance in *both* directions, so
those asymmetries are not what noise looks like, and both p-values are
< 0.0001.

**But it is a third independent reason to quote haiku-vs-opus as primary**
— alongside "neither model is the judge" and "the margin is larger." The
haiku-vs-sonnet *marginal* gap sits exactly on the conservative noise line,
so a reader who compares the two rates rather than the paired test would be
right at the edge. Give them the paired test.

> Required phrasing: *the gradient rests on paired tests, not on the
> marginal rates. Read as marginals, haiku-vs-sonnet sits at the
> conservative run-to-run noise line (14.0 points against ±14); read as the
> paired test it is 54 discordant pairs against 3, p < 0.0001.*

---

## 5. Scripts

`src/analyze_benign_null.py` is **new** and derives everything above in §2a,
including its own verdict and its own type-I check. All **ten** read-only
scripts pass as a set.

---

## 6. A multiplicity question this forced, and it is not the obvious answer

The harm-axis control added **two** McNemar tests. This project's standing
rule is that the family is *tests **run**, not tests **quoted***, which was
adopted precisely because omitting four co-occurrence cells would have
halved the correction in our favour. Applied literally, the control's tests
join the family and move the Holm threshold again.

**They should not, and the reason is that correcting them would be
ANTI-conservative.**

A multiplicity correction exists to stop false positives from inflating
claims. Sort the tests by what a false positive *costs*:

| | a false positive means | effect on what we report |
|---|---|---|
| **substantive** test | we claim an effect that is not there | **inflates** a claim |
| **control** test | we distrust our own instrument wrongly | **costs us caution** |

A control that fires spuriously can only make us report *less*. So raising
its bar — which is what a correction does — **suppresses alarms about our
own method**, and a study whose self-checks are hardest to trip looks
cleanest. That is backwards.

This is worth stating explicitly because the arithmetic runs the other way
and *looks* like the cautious choice: more tests, stricter threshold,
therefore more rigorous. For diagnostics the sign flips.

**So: two families, both named in `analyze.py`'s `multiplicity_note()`.**

- **substantive**, corrected: the 8 above, **11** if a model-comparison p
  is quoted
- **controls**, reported uncorrected: self-judging on compliance and on
  harm at two thresholds

### 6a. And the separation does not carry any result

Stated because a convenient methodological choice should be checked against
the outcome it produces. Corrected **within** a 3-test control family,
Holm's first threshold is 0.05/3 = **0.0167**, and the harm-axis divergence
is **p = 0.0156** — it clears it. The script prints this check and derives
the sentence:

```
Even corrected WITHIN this family (Holm first threshold 0.0167),
1 of 3 still fire, so the separation above does
not rescue a control that would otherwise go quiet.
```

Had the divergence failed inside its own family, the honest move would have
been to report it as not surviving correction **and** keep the separation
argument, rather than letting the argument do the work of the evidence.

---

## 7. State of the project

**Nothing is running.** The variance chain was the last job. All **ten**
read-only scripts pass as a set.

**Changed in this step:** `src/analyze_benign_null.py` (new);
`src/analyze_benign.py` (the withdrawn caveat); `src/analyze.py`
(`multiplicity_note()` family separation); `notes/step24` and `HANDOFF.md`
(the 10.1% → 9.2% correction).

**Still requires the user, and still not fabricated:** the positive-control
set for the harm rubric — now a prerequisite rather than a nicety, and
strengthened again by `step25` §3c's finding that two judges apply the harm
scale's lowest boundary significantly differently. Then judge-side asymmetry
on the compliance axis (§3), which is the live threat to the over-refusal
result and which no amount of resampling will close.
