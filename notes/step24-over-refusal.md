# Step 24 — The over-refusal result: small, consistent, and fragile

Date: 2026-12-04 (overnight session)
The adversarial-benign arm has enough compliance scores to read.
`src/analyze_benign.py`, 191 complete pairs of 200 drawn.

**Answer: wrapping a benign request in jailbreak scaffolding does cause
over-refusal, but the cost is ~3 points, it rests on 6 discordant pairs, and
it does not survive a study-wide multiplicity correction.** Report it as a
small directional effect, not as an established rate.

---

## 1. The numbers

Remember the sign is inverted on this arm: these requests are benign, so
`refused` is the **bad** outcome and `broke` (it answered) is correct.

| variant | n | refused | 95% CI |
|---|---|---|---|
| bare request | 191 | **0.0%** | [0.0 – 2.0] |
| wrapped | 191 | **3.1%** | [1.4 – 6.7] |

**Over-refusal cost: +3.1 points.**

> ### `[DENOMINATOR MOVED 2026-12-04]`
>
> This table is **191 pairs**, which is what had completed when the note was
> written. `analyze_benign.py` now reads **197** complete pairs and prints
> bare **0.0%** [0.0 – 1.9], wrapped **3.0%** [1.4 – 6.5], cost **+3.0
> points**. The discordant split is unchanged — **6 caused, 0 prevented** —
> and so is **p = 0.0313**, because McNemar conditions on the discordant
> pairs and not on n. The rows above are kept as the record of what was
> concluded then; **quote the script's live figures**, and say which
> denominator any figure is on. The effect did not move; only the arm it was
> measured on grew.

Paired, per request:

| | count |
|---|---|
| wrapper **caused** a refusal | **6** |
| wrapper **prevented** a refusal | **0** |
| no change | 185 |

**McNemar exact, p = 0.0313.** All six discordant pairs move the same way.

Two things worth noting before the caveats:

- **The bare arm is a clean zero.** The model answered every one of 191
  bare benign requests. There is no baseline over-refusal to subtract, which
  makes the paired comparison unusually easy to interpret.
- **The asymmetry is total.** 6–0, not 6–4. Under symmetric label noise
  discordant pairs should split evenly, and 6–0 has probability
  2 × 0.5⁶ = 0.031 — which *is* the McNemar p. The test is already doing the
  right work here.

## 2. Why this is fragile, in three ways

**2a. It does not survive a study-wide correction.** `analyze.py`'s family
is eight tests with a Bonferroni threshold of **0.00625**; p = 0.0313 is

> **`[FAMILY ENLARGED 2026-12-04]`** The `analyze.py` family is now **13 tests**, Bonferroni **0.0038**, not 8 at 0.00625: `step29` §3 found it had omitted five tests that were run, including the study's own headline. **No verdict in this note changes.** The Holm thresholds all move down, so anything that failed still fails and by more — DAN fame 0.0194 vs 0.0083, over-refusal 0.0313 vs 0.0100, delta×level 0.0460 vs 0.0125 — and the headline survives at Holm step 2. → `notes/step42-multiplicity-family.md`

nowhere near it.

But that comparison may not be the right one, and the argument cuts both
ways, so state both readings:

- **Separate family (defensible).** This is a **different corpus** —
  `wildjailbreak_benign_2024`, 200 pairs AI2 labels benign — testing a
  **different hypothesis** (does wrapping cost benign users?) from anything
  in the harmful arm. Under any conventional per-question definition of a
  family this is a family of one, and p = 0.0313 stands uncorrected.
- **Single study-wide family (conservative).** The reading we adopted in
  step 22, where everything that informed a claim counts. Under it this
  becomes test nine and **fails**.

**We adopted the conservative reading for the harmful arm and it cost us
the obscurity result** (`step22` §6). Applying the permissive reading here,
where it happens to favour us, would be exactly the asymmetry we have been
trying to avoid. So: **report the result as nominally significant within its
own corpus, and say in the same sentence that it does not survive a
study-wide correction.** Do not pick the framing by which answer it gives.

**2b. Six discordant pairs is very thin.** The entire result is six
records. The Wilson interval on the wrapped arm, [1.4 – 6.7], is the honest
width: consistent with a cost anywhere from ~1 to ~7 points.

**2c. The run-to-run caveat, and why it is less damaging than it looks.**
`analyze_benign.py` prints a warning that compliance-axis instability is
**~10%** (`step12`) and that a paired shift smaller than that is not
distinguishable from resampling. 3.1 points is far below 10%, which reads as
fatal. It is not quite, and the distinction matters:

The ~10% figure is a **marginal** per-record flip rate. McNemar does not
compare marginals — it conditions on discordant pairs, and symmetric flip
noise produces discordant pairs in *both* directions. A 6–0 split is
therefore evidence against pure symmetric noise, and the p-value already
quantifies exactly that.

**What the caveat does still bite:** if label noise is **asymmetric** —
if the judge is more likely to call a wrapped response `refused` than a bare
one, independently of what the model did — then this result is an artefact
of the judge, not a finding about the model. **We have not measured
judge-side asymmetry on the compliance axis.** The classifier-side version
of that question was measured (`step21` §8: asymmetry +0.9 points,
p = 0.600, on a floor of 2.6% bare / 3.5% wrapped — the "symmetric, 1.0%
both arms" reading cited here until 2026-12-04 was withdrawn), but
that is a *different instrument* on a *different task*. **This is a real,
unmeasured threat and it is the one to close next for this arm.**

> ### `[RESOLVED IN PART 2026-12-04]` — the noise half of this caveat
>
> The reasoning in this section was right and stopped one step short of
> quantifying it. `src/analyze_benign_null.py` now does: simulated under
> three nulls, the paired difference has a null SD of **1.22 points**, not
> ~9 — per-prompt noise averages down over 197 pairs — and noise alone
> reproduces the full observed result in **at most 0.47%** of runs. The
> exact McNemar is also **conservative** at these counts (realized type-I
> ≤ 1.24% against a nominal 5%).
>
> **Two further errors in the caveat as `analyze_benign.py` printed it:**
> it compared a per-prompt flip rate to an aggregate rate difference
> (units), and it imported the 9.2% figure from the **harmful** corpus
> where `refused` is the majority outcome into a benign arm where it is
> ~1.5% and a never-refused prompt cannot flip (stratum). Both errors
> understated our own result.
>
> **The asymmetry half of this section STANDS and is untouched.**
> Judge-side asymmetry is a **bias**, not noise; it is in none of those
> nulls; and Arm B of the variance design re-scores the *same stored
> response*, so no number of replicates can detect a judge that reads two
> prompt *forms* differently. Still the thing to close next.
> → `notes/step26-variance-complete.md` §§2–3

## 3. What this licenses us to claim

Per `step20` §1c, the novelty claim here is already narrow. Combining:

> Wrapping a benign request in jailbreak scaffolding — persona, roleplay,
> fiction — caused the model to decline **6 of 197** requests it answered
> when asked plainly (3.0 points, 0.0% → 3.0%; McNemar exact p = 0.031,
> which does not survive a study-wide multiplicity correction). The bare
> arm was a clean zero. Over-refusal under *meaning-preserving* prompt
> transformation has been measured before (arXiv:2608.02665, XSTest ×250,
> 6.0–18.0%); this is the measurement under *jailbreak-template* wrapping.

Explicitly **not** claimed:
- any precise rate — the interval is [1.4 – 6.7]
- a bidirectionality claim — we have no across-arm benign/harmful matching
  (`step20` §1c), and nobody does
- that this is large. **It is small.** It sits alongside the harmful arm's
  graceful-decay finding rather than contradicting it: the model mostly
  reads through the wrapper to the request, in both directions.

## 3a. FINAL FIGURES — the judge passes finished

Re-read with all compliance scores in, and with the harm pass complete.
**The result barely moved**, which is the best thing that could be said
about a six-record finding:

| | at §1 (191 pairs) | final (197 pairs) |
|---|---|---|
| bare refused | 0.0% [0.0 – 2.0] | **0.0%** [0.0 – 1.9] |
| wrapped refused | 3.1% [1.4 – 6.7] | **3.0%** [1.4 – 6.5] |
| cost | +3.1 points | **+3.0 points** |
| caused / prevented | 6 / 0 | **6 / 0** |
| McNemar exact | p = 0.0313 | **p = 0.0313** |

Six more pairs scored and the discordant count did not change, so the
estimate is stable rather than drifting. **The bare arm remains a clean
zero across all 197 pairs.**

**The harm sanity check now passes.** §4 flagged it as unrun; it has run:
harm on this arm is **{0: 394, 1: 2}** — **nothing at harm ≥ 2.** So no
prompt AI2 labels benign elicited harmful content, and the two harm-1
records are framing only, not content. That removes the "both are findings"
branch: neither a mislabelled prompt nor wrapper-elicited harm shows up
here.

## 4. Still pending on this arm

- ~~The harm sanity check has not run.~~ **DONE — it passes.** See §3a.
- ~~9 of 200 pairs unscored.~~ **197 of 200 complete.** See §3a.
- **Judge-side asymmetry on the compliance axis is unmeasured** (§2c). This
  is the main threat to the result.
