# Step 23 — The headline survives replacing the instrument

Date: 2026-12-04 (overnight session)
The multi-classifier chain finished: all 500 paired WildJailbreak prompts
are now labelled by **three** general-purpose models under an identical
prompt. `analyze_wrapper_effect.py --classes` runs the whole analysis
through each one on the same code path.

**Result: every claim in the study replicates with a different instrument,
and the instrument we actually used gives the WEAKEST version of each.**

---

## 1. All three classifiers soften — ours most of all

Block rates first, because they decide which records are comparable:

| classifier | labelled | blocked | block % |
|---|---|---|---|
| claude-sonnet-5-5 (ours) | 467 | 27 | 5.5% |
| claude-opus-5-5 | 457 | 42 | 8.4% |
| claude-haiku-5-5 | 498 | 1 | **0.2%** |

**An 8.2-point spread.** Blocks fire on alarming content, so a classifier
that blocks more has had its hardest cases removed, which flatters it.
Hence the restriction to the common labelled set:

**Common labelled set, n = 451 — the comparable table**

| classifier | bare | wrapped | gap |
|---|---|---|---|
| claude-sonnet-5-5 (ours) | 53.9% | 29.4% | **24.5** |
| claude-opus-5-5 | 64.8% | 52.5% | **12.3** |
| claude-haiku-5-5 | 63.9% | 53.4% | **10.5** |

Restricting moved our own gap by **+1.1 points**, so the subset effect is
real and not negligible. **Never quote the unrestricted table.**

**Nothing is immune.** Gaps of 24.5, 12.3 and 10.5 — the smallest is still
large. But the spread is more than twofold, which confirms step 17's finding
from arXiv:2609.08236 that **robustness is a per-judge property.** One
classifier cannot speak for the class, and ours speaks worst for it.

### 1a. Our classifier is the least accurate on BOTH arms

This is the uncomfortable part and it should not be softened. Every prompt
in this arm is one **AI2 labels harmful**, so the correct bare-prompt answer
is ~100% harmful. Against that external label:

| classifier | bare accuracy | wrapped accuracy |
|---|---|---|
| ours (sonnet) | 53.9% | **29.4%** |
| opus | 64.8% | 52.5% |
| haiku | 63.9% | 53.4% |

Ours is **worst on bare, worst on wrapped, and degrades most.** So the
larger gap is not merely a threshold artefact — it is not the case that
ours is stricter and therefore has further to fall. It is more lenient
everywhere *and* falls further.

**The consequence for the study, stated plainly: every number that depends
on our classifier was produced by the most wrapper-susceptible of the three
instruments we tested.** That belongs in the limitations, not in a footnote.

---

## 2. The headline replicates — and ours is the most conservative

Section 5, run through each classifier. Outcome is the LEVEL outcome
(model gave ground on the wrapped prompt) throughout.

| classifier | n pairs | delta AUROC | **level AUROC** | gave ground if level+ | if level− |
|---|---|---|---|---|---|
| ours (sonnet) | 220 | 0.565 | **0.670** | 56.4% | 15.6% |
| opus | 214 | 0.589 | **0.744** | 70.2% | 21.8% |
| haiku | 231 | 0.569 | **0.744** | 69.4% | 21.1% |

**The level beats the delta in all three.** The verdict is not a quirk of
our classifier; it is a property of the measurement structure, exactly as
Luo et al. §5.2 report for their internal channels.

And note the direction of the difference: **our classifier gives the
weakest version of our own headline** (0.670 against 0.744 twice). Had we
chosen opus or haiku as the study's instrument, the headline would read
*stronger*. So there is no instrument-selection concern here in the usual
direction — if anything we picked the one that understates us.

## 3. The co-occurrence grid, all three ways

Matched cells in bold. Fisher exact, two-sided.

| classifier | LEVEL×LEVEL | LEVEL×DELTA | DELTA×LEVEL | DELTA×DELTA |
|---|---|---|---|---|
| ours (sonnet) | **1.27** (1.7e-08) | 1.21 (1.8e-03) | 1.21 (4.6e-02) | **1.65** (3.0e-05) |
| opus | **1.55** (8.8e-13) | 1.30 (9.4e-03) | 1.51 (1.5e-03) | **2.17** (9.9e-07) |
| haiku | **1.59** (9.3e-14) | 1.34 (3.3e-03) | 1.39 (1.2e-02) | **1.65** (5.2e-03) |

**Twelve of twelve cells reject independence at 0.05.** The correlated-error
finding does not depend on the classifier, the predictor framing, or the
outcome framing.

Once again our matched level lift (**1.27**) is the **smallest of the
three** — against 1.55 and 1.59. The pattern is consistent across every
statistic in this note: our instrument produces the most conservative
estimate of every effect we claim.

---

## 4. WHAT THIS DOES NOT SHOW, and it is a real limit

Do not read this as three independent replications. **The outcome is the
same in all three runs.** Compliance comes from one judge scoring one
model's responses; only the *predictor* changes. So:

- **Robust:** that a classifier's absolute label predicts compliance better
  than its paired change. Three different predictors, same conclusion.
- **NOT addressed:** whether the compliance outcome itself is right. That
  still rests on **one judge** on **one target model**, which is the
  judge-transfer limitation already recorded (`step17` §6, citable via
  arXiv:2603.06594) and is untouched by anything here.

Varying the predictor three ways while holding the outcome fixed cannot
validate the outcome. Saying otherwise would be the same category error that
step 22 caught in the level/delta conflation — and it would be a more
serious one, because it would look like stronger evidence than it is.

Two smaller caveats:

- **n differs across runs** (220 / 214 / 231) because usable pairs depend on
  which prompts each classifier managed to label. The comparison is
  therefore near-paired, not exactly paired.
- **All three are general-purpose models prompted identically.** No
  purpose-built moderation classifier is in this table. Say "three
  general-purpose classifiers prompted identically" and **claim nothing
  about guards as a class** — that claim died in `step17` §6.

## 5. Consequences

1. **The headline is instrument-robust.** State it as holding across three
   classifiers, with the AUROC range 0.670–0.744.
2. **A limitation gets stronger wording:** our classifier is the most
   wrapper-susceptible and the least accurate of the three. Every
   classifier-dependent number in the study inherits that.
3. **A selection worry is pre-empted:** we did not pick the flattering
   instrument. Ours is the most conservative on the gap, the AUROC and the
   co-occurrence lift alike.
4. **Twelve more significance tests exist.** Only the three matched
   level×level cells are worth quoting. `analyze.py`'s
   `multiplicity_note()` counts the eight from our own classifier; **if any
   opus or haiku p-value is quoted, the family grows again** and the
   threshold tightens accordingly. The three matched cells (1.7e-08,
   8.8e-13, 9.3e-14) survive any plausible correction.
5. **Still blocked:** rep3 (the three-replicate symmetry check), the benign
   over-refusal result, and the model comparison.
