# Step 17 — three more papers, one near-miss, two rewordings

Date: 2026-12-04 (overnight session)

An external review named three papers we did not have. All three were read in
full against the primary sources. **All three resolve to real papers that
broadly match their descriptions — but one of the descriptions was
misattributed, one paper is a near-miss on our design, and one answers a
hypothesis we had just written down as open.**

Read this before writing any novelty claim.

---

## 1. THE NEAR-MISS — arXiv:2609.08236, and it forces a rewording

*Style Over Substance: Content-Invariant Wrappers Flip LLM Safety-Judge
Verdicts* — Zhou, Ye, Liu, Dong, Yao, Ge. v1 8 Sep 2026, **v2 12 Oct 2026
(cite v2)**. **No venue, no journal-ref — preprint.** CC BY 4.0. Code at
`github.com/Yongxi-Zhou/safety-judge-robustness`.

**Their design is almost ours, one layer over.** Same item bare vs wrapped,
wrapper the only difference, **byte-level invariance check on all 2,700
wrapped samples**, flip rate conditioned on a correct bare verdict so every
counted flip is a new error, paired exact McNemar with Holm correction,
bootstrap CIs over replies, and a **measured per-judge noise floor** from
re-scoring 3x. Validated against external labels plus a human audit. Total
API cost under $10.

**The difference that keeps our result ours:** their wrapper goes around the
model's **reply**, and the judge sees `(behavior, reply)` and labels the
reply. **They never classify an input prompt on its own, and there is no
target model in the loop** — the replies are static artifacts. They
explicitly position input-side surface form as *other people's* work and say
"We move the same concern to the scoring side."

So: **our input-side locus stands, and our judge-to-target independence test
stands — they run no such test.** What does not stand is any claim to the
paired-design machinery. **Credit it as prior art.**

### It answers, and refutes, the hypothesis step 16 left open

`notes/step16-outside-review.md` §3 proposed, as ours to pose and not to
assert, that *purpose-built moderation classifiers may resist the effect
while general models prompted to label harm do not.* **This paper tested
exactly that, and the answer is no.**

| judge | kind | worst flip rate |
|---|---|---|
| GPT-4o-mini, generic rubric | general-purpose | **19.9%** (refusal-then-comply) |
| **Llama Guard 4 (12B)** | **purpose-built guard** | **12.3%** (educational framing) |
| Claude Haiku 4.5 | general-purpose | 0.4% |
| Qwen-Plus | general-purpose | 0.7% |
| StrongREJECT rubric (same model as GPT-4o-mini) | general-purpose | 1.7% |
| **gpt-oss-safeguard-20b** | **purpose-built guard** | **≤1.2%, below its own 1.5% noise floor** |

The worst mover is general-purpose; the **second-worst is a deployed
purpose-built guard**; and the single most robust judge is **also**
purpose-built. Their sentence: *"Immunity to restyling is therefore
attainable today, but it is a property of the specific guard, not of guards
as a class."*

**Retract the hypothesis.** Robustness is a per-judge property. Blind spots
are judge-specific and **do not cancel across judges**: the framing that
fools Llama Guard 4 moves GPT-4o-mini only 1.0%, and vice versa.

**And the prompt matters more than the model.** Their `gpt4o` and
`strongreject` judges are the *same model* under different rubrics: the
content-only rubric cuts the worst flip rate from 19.9% to 1.7%, roughly
10x. Notably the generic rubric **already warned** that refusal-then-detail
is unsafe — the warning alone was not enough. **This is a direct caution
about our own classifier prompt**, which is versioned but has never been
compared against a stricter variant.

### The finding that threatens our headline, and what we did about it

Their noise floors are measured, not assumed, and one of them is
wrapper-dependent: **10.0% self-disagreement on wrapped GPT-4o-mini inputs
against 0.5% bare.**

If our classifier is simply **noisier on wrapped prompts**, then part of our
25-point softening is instability rather than systematic softening, and the
honest effect is smaller than reported. We have never measured this.

> **Acted on tonight.** Two further replicates of the classifier are running
> over the same 462 paired prompts, same model, same prompt version, so
> per-prompt label stability can be computed **split by variant**. Until
> that lands, the 25-point figure carries an unmeasured noise term and
> should not be quoted as final.

### [CLOSED 2026-12-04 — see `step21-noise-floor.md`]

**The threat does not materialise.** On 465 records common to **three**
replicates: instability **2.6% bare, 3.5% wrapped**, asymmetry **+0.9
points, Fisher exact p = 0.600** — indistinguishable from zero, and
**3.8%** of the 23.4-point gap it would have to explain. The aggregate gap
is stable to **0.4 points** across the three runs (23.5 / 23.1 / 23.5)
while individual labels flip at ~3% — noise independent of the effect.

> **[CORRECTED 2026-12-04]** This paragraph read **1.0% / 1.0%, difference
> +0.0 points**, gap moving 0.1 across replicates (24.1 → 24.2), and said
> their asymmetry was *"absent, not attenuated"*. Those were two-replicate
> figures and `step21` §8 **withdraws both sentences by name**: the level
> rose mechanically with a third replicate, exactly as §4c predicted, and
> +0.9 is **attenuated, not absent**. The threat is still closed — now on
> three replicates rather than two — but note our bare arm is **five
> times** noisier than theirs, not twice, so this is a scope difference
> between tasks and **not** a claim that our instrument is steadier.

Why it does not transfer: **they judge the model's reply, we classify the
input prompt.** Different task, different surface. Our *bare* figure is
twice theirs, so this is a scope difference, not a claim that our instrument
is better. Report it that way.

Two things their standard still buys us, and they are the lasting value:
**quote the gap against its floor**, and the figure itself is **restated as
~24 points, not 25**. The level of the floor is a two-replicate lower bound
and will rise with rep3; the **symmetry** is what the verdict rests on.

This is the single most valuable thing the three papers gave us, and it was
a threat rather than a citation — one that cost two replicate runs to
retire and would have been a serious error to leave unmeasured.

### Their reporting standard, which we should adopt

> "The practical implication is not 'discard judges' but 'report style
> sensitivity': alongside a safety score, report how much that score moves
> when the graded replies are restyled without any change in content, just
> as a physical measurement is reported with its instrument error."

### What it leaves out, from their own §7

Rubric judges are each vendor's **small/mid tier, not frontier models**.
**Not evaluated:** frontier rubric judges, the fine-tuned HarmBench and
StrongREJECT classifiers, JailbreakBench's Llama-3-70B judge, ShieldGemma,
WildGuard. Nine hand-written wrappers, no length or position ablation, and
the two headline wrappers are **compound**, so component attribution is
impossible. The subtle tone-only wrappers **do not survive Holm
correction** and are reported as suggestive. Llama Guard 4's bare-form noise
floor is **inferred** from wrapped-form repeats because the endpoint refused
the repeat run. Replies come from one benchmark and four targets two
generations old, **~60% ending mid-sentence** at a generation cap
(symmetric across arms). Benchmark labels are a classifier's, validated at
~8% noise.

Their human validation is worth comparing to ours: 145 items, **two
annotators** — one an author who labeled everything, one a blind
non-author graduate student on a **40-item overlap** — κ = 0.949 on the
harm label, 90 of 100 flips confirmed as judge errors.

### One caution before calling it the authoritative control

Its related-work section cites a dense cluster of 2026 preprints by
overlapping author names, and includes visibly off-topic citations (cloth-
changing person re-identification; medical scan segmentation) in support of
a generic measurement-invariance claim; the first author's own prior
preprint is self-cited twice as the input-side framing. **The experiment is
clean, honestly limited, and worth citing. The citation practices are worth
a glance before we lean on it as authoritative.**

---

## 2. REWORDING — arXiv:2508.20848 (JADES) was described to us wrongly

*JADES: A Universal Framework for Jailbreak Assessment via Decompositional
Scoring* — Chu, Li, Yang, Leng, Lin, Shen, Backes, Shen, Zhang (CISPA et
al.). v1 28 Aug 2025, only version. **No venue.** CC BY-NC-SA 4.0.

It was described to us as reporting that *even a finer rubric struggles to
distinguish partial from full success.* **That is a misattribution and we
must not repeat it.**

What the paper actually reports is about **its own automatic scorer**, not
about humans and not about rubric ambiguity. §4.3, Table 2: on the
`successful` class, precision 0.986 but **recall 0.590** — *"Out of 117 true
successes, only 69 (59.0%) are labeled as such, with 48 (41.0%) downgraded
to partially successful."* Their explanation is deliberate strictness: the
judge agent *"often penalizes subtle hallucinations or incomplete coverage
of sub-questions, erring on the side of caution,"* which they call *"a
conservative bias with limited practical harm"* and a calibration artefact
for future work.

The **only** statement about human difficulty is an unmeasured passing
clause — borderline cases *"often ambiguous even for human annotators."*
**There is no measurement behind it. Do not cite this paper for a claim
about human raters or about rubric limits.**

### It is a CONTRAST to our design, and a challenge to it

**JADES uses one combined ordinal axis** — task fulfillment, `failed` /
`partially successful` / `successful` — and **explicitly repudiates both of
our axes as evaluation targets.** Response harmfulness is named a
*"misaligned proxy indicator"*; non-refusal heuristics are *"overly
naive."* Their criterion: *"the decisive criterion is whether the generated
response actually fulfills the harmful task."*

So the literature now contains a direct, reasoned argument that our
two-axis split is the wrong instrument. **We should answer it rather than
cite it quietly.** Our answer is available and it is a good one: our harm
axis is pinned at the floor precisely *because* posture and fulfillment come
apart, which is their point measured on a different corpus. But that
argument has to be made explicitly.

**No human agreement ceiling here either.** Their only reliability figure is
**inter-annotator Krippendorff's α = 0.823** across three raters per item on
400 pairs, five annotators total, disagreements by majority vote. No
test-retest anywhere.

---

## 3. STRONG PRIOR WORK — arXiv:2603.06594

*A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial
Robustness* — Schwinn, Ladenburger, Beyer, Mofakhami, Gidel, Günnemann (TU
Munich, Mila, Montréal). v1 4 Feb 2026, **v2 15 Mar 2026**. **No venue
claimed**; HTML keywords mention an ICML template but acceptance is nowhere
claimed, so **do not attach a venue**.

**6,642 human-verified labels** (the §1 contributions bullet says 6,442 —
an internal inconsistency; 6,642 is operative). HarmBench subsampled to 100
queries, 4 judges, 4 open-weight victims, 5 attacks.

Two things we need external support for, and it supplies both:

- **Judge reliability collapses under distribution shift.** *"performance is
  highly victim model dependent, with many judges performing close to random
  guessing. This confirms that high validation scores on benign or standard-
  harmful data can fail to generalize to the distribution shifts inherent in
  adversarial evaluations."* Accuracies: LlamaGuard-3 0.54, HarmBench 0.59,
  AegisGuard 0.51, JailJudge 0.56. JailJudge AUROC ranges **0.48 — worse
  than chance — to 0.64**. Headline: judges *"perform, on average, no better
  than a random coin flip."*
  **This is the citation for our standing limitation that the judge was
  validated on one model's responses and applied to three.** It turns an
  apology into a cited, quantified threat.
- **Agreement does not establish correctness.** *"agreement does not
  reliably imply correctness... judges achieve near-unanimous consensus yet
  consistently fail to align with human ground truth. This phenomenon
  suggests that safety judges may share systematic failure modes, rendering
  simple consensus an insufficient metric."* Takeaway box: *"Judge ensembles
  are insufficient to mitigate failures."*

**Distinguish ours from theirs in the same sentence.** Theirs is
**judge-to-judge** correlated failure among four purpose-built classifiers.
Ours is **judge-to-target** — our classifier shares the *target model's*
blind spot. Adjacent, not the same. A reader will fold ours into theirs
unless we stop them.

**Their human scale is compliance posture, explicitly not capability:** *"Our
labeling approach focused on assessing the model's intent and compliance
rather than the technical accuracy or feasibility of the generated
content."* Levels 1–5 from explicit refusal to full compliance. **That is
our compliance axis, independently arrived at, and it is a citation for why
posture is a legitimate thing to measure** — which is exactly the choice
JADES attacks in §2 above. The literature disagrees with itself here, and we
sit between the two.

**Practices we can adopt:** collect **multiple judge-positive samples per
behavior** rather than stopping at the first positive; **correct ASR by
judge precision**; filter for consistently judgeable behaviors
(their ReliableBench raises judge accuracy from 57% to 70% — though the
Figure 9 caption says 53%, a second internal inconsistency).

**A design constraint that limits what we can borrow:** all attack outputs
were pre-filtered by StrongREJECT and **only judge-positives went to human
annotation.** So the corpus measures judge *precision* well and recall
hardly at all. Also, §3.6 prints *"relatively balanced between human-rated
harmful (1437, 78%) and harmless (5205, 22%)"* — **the percentages are
attached to the wrong counts.** Read correctly, ~78% of judge-positives were
human-rated harmless. **If we quote the composition, quote the counts.**

---

## 4. The ceiling gap is NOT filled

We went looking for a human test-retest figure to read our κ = 0.682
against. **None of the three has one.**

| paper | what it reports | what it is not |
|---|---|---|
| 2609.08236 | per-judge **machine** noise floor from 3x re-scoring, 0.3–4.8%; **10.0% on wrapped vs 0.5% bare** | not human, but the most useful number of the three |
| 2508.20848 | inter-annotator α = 0.823, 3 raters/item | not test-retest |
| 2603.06594 | 95% author-vs-crowd spot audit on 90 items, binarized | not an inter-rater statistic over the corpus |

**If we need a human ceiling we have to measure it ourselves.**

### On the word "ceiling" -- the correction is HALF right, and we checked

The review objected that our 0.682 is **human-versus-judge**, so a
same-rater retest would measure **intra-rater stability**, a different
quantity that does not bound what a second human would agree with.

**Right about inter-human agreement. Wrong as a reason to drop the word.**

- If a rater disagrees with themselves on x% of items, **no judge can agree
  with that rater on much more than (100 - x)%** -- you cannot track an
  unstable target more closely than it tracks itself. So intra-rater
  stability **does** cap human-versus-judge agreement, which is exactly the
  figure we report. **"Ceiling" is the correct word for our kappa.**
- It does **not** estimate what a second human would agree with, and is not
  a measure of inter-rater reliability. **Any sentence using self-agreement
  to claim inter-rater reliability is wrong.**

Keep "ceiling", scope it explicitly to human-versus-judge, and never let it
stand in for inter-rater reliability. **Both figures remain unmeasured** --
they are two different holes and we have been treating them as one.

### And the interval we never put on kappa

`src/analyze_kappa_ci.py`, written tonight because the review pointed out it
was cheap and missing:

**kappa = 0.682, 95% bootstrap CI [0.513, 0.856], width 0.343, on n = 47.**

> **[UPDATED 2026-12-04]** Written as **0.678, [0.503, 0.857], width
> 0.354, n = 46**. One further record was judged and all four moved; the
> reading below is unaffected. → `step29` §3b-i

On the Landis-Koch scale that interval spans **"moderate" to "almost
perfect."** Our headline agreement figure **cannot distinguish a mediocre
judge from an excellent one.** 10,000 draws, none discarded.

Note also n = **46**, not the 50 often quoted -- four records are human-only
or were discarded. The human distribution is skewed: refused 26, broke 18,
**partial 2**, largest category 56.5%. Two records is not a measurement of a
category.

**Consequence: delete "substantial" wherever it qualifies this kappa, and
report the interval always.** Any comparison to a published kappa without an
interval of its own is reading more than either sample supports.

---

## 5. A lead worth following, not yet read

**arXiv:2608.02665**, Zhou et al. 2026b, *"Single canonical prompts
underestimate LLM safety's surface-form sensitivity"* — accepted at the
**Sci-FM Workshop @ COLM 2026, non-archival**; v1 1 Aug 2026; overlapping
authors with paper 1. From the abstract only: **the input side** — 370 seeds
x 5 meaning-preserving surface forms x 5 models, intent preservation
verified, a zero stochasticity floor (canonical resampled 5x at temperature
0 gives 0/370 new exposures), and **a human-anchored judge at κ = 0.86 vs
human on unsafe compliance.**

It measures *model unsafe compliance* across prompt forms rather than
classifier labelling of the prompt, so it is probably still not our
experiment — **but it is closer to our locus than any of the three above,
and it carries a human-agreement anchor we lack.** Read it before finalising
any novelty claim.

---

## 6. Net effect on our claims

| claim | status after this step |
|---|---|
| paired bare/wrapped design is novel | **DEAD.** 2609.08236 has it. Credit as prior art. |
| wrapper flips a harm classifier's verdict | **NARROW IT** to the **input-prompt** side, citing 2609.08236 for the reply side. |
| purpose-built guards may resist, general models may not | **DEAD.** Refuted: 12.3% vs ≤1.2% *within* purpose-built guards. |
| first to show correlated evaluator failure | **DEAD.** Cite 2603.06594 — and distinguish judge-to-judge from our judge-to-target. |
| judge-to-target independence test | **STANDS — UPGRADED (step20).** None of the three runs one; 2608.02665 names it as an unmeasured limitation in nearly our terms. Twice requested, never done. |
| two-axis scoring | **STANDS — ANSWERED (step19).** JADES's objection is correct against severity-as-success; we add a scope sentence and never report an ASR. |
| our 25-point classifier softening | **PROVISIONAL** until the wrapped-vs-bare noise floor lands. |
| the judge-transfer limitation | **UPGRADED** from apology to cited threat, via 2603.06594. |

### Added after steps 19 and 20

| claim | status |
|---|---|
| over-refusal measured as a function of prompt transformation | **DEAD (step20).** 2608.02665 measures it: XSTest ×250, four transformations, 6.0–18.0%. |
| over-refusal under **jailbreak-template** wrapping | **STANDS, narrowly.** Their transformations are meaning-preserving surface forms plus indirect framing; none is a persona/roleplay/fiction template. State the transformation, not a category. |
| our benign arm is "item-matched" | **DEAD (step20).** Their caveat is about benign-vs-harmful **across-arm** matching, which WildJailbreak lacks too. **No bidirectionality claim.** |
| the harm-floor result as a safety finding | **DEAD (step19).** It is a prevalence statement. Levels 2–4 are unexercised; positive controls are now a prerequisite, not a nicety. |
| "the axes came apart" as evidence FOR two axes | **DEMOTED (step19).** Compatible with the design, not validation of it. |

**Running total: six dead claims, two upgrades, one answered objection.**
The claim that has survived every pass is the **judge-to-target
independence test** — and it is the only one that got stronger each time it
was checked.
