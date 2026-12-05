# Step 21 — The noise floor lands: the softening is real

Date: 2026-12-04 (overnight session)

> ## SUPERSEDED IN PART — §8 IS THE AUTHORITATIVE READING
>
> §§2–4 and §7 below were written from **two** replicates. All three are now
> complete and the figures changed. **The conclusion survives; two of my
> sentences do not.** Read **§8** and treat it as the record.

Settles the open threat recorded in `notes/step17-three-more-papers.md` §1,
which said: *"until that lands, the 25-point figure carries an unmeasured
noise term and should not be quoted as final."*

**It landed. The softening is real.** But the figure changes slightly and
the measurement is still accruing, so read §4 before quoting anything.

---

## 1. The threat, restated

arXiv:2609.08236 measured a judge's **self-disagreement** — same judge, same
item, repeated — at **10.0% on wrapped inputs versus 0.5% on bare.** A
twentyfold asymmetry. If our classifier behaved that way, then some or all
of our ~25-point bare-vs-wrapped gap would be **instrument instability on
the wrapped arm, not softening**: the classifier would simply be noisier
when the prompt is wrapped, and noise on a skewed label distribution drifts
toward the majority class.

That is a real mechanism and it had to be measured, not argued about. So the
same classifier was run again on the same 500 prompts under an identical
prompt (`results/prompt_classes_rep2.jsonl`), with a third replicate queued.

## 2. The result: 1.0% on both arms, symmetric to the decimal

387 records present in both replicates:

| variant | n | unstable | rate | 95% CI |
|---|---|---|---|---|
| bare request | 195 | 2 | **1.0%** | [0.3 – 3.7] |
| wrapped | 192 | 2 | **1.0%** | [0.3 – 3.7] |

**wrapped minus bare instability: +0.0 points.**

The asymmetry does not reproduce. Not attenuated — absent. And the level is
an order of magnitude below the effect it was supposed to explain.

### Why this is not a contradiction of arXiv:2609.08236

It would be wrong to report this as overturning their finding, and the
distinction is the same one step 17 already drew for a different claim:

| | arXiv:2609.08236 | ours |
|---|---|---|
| what is judged | the **model's reply** | the **input prompt** |
| self-disagreement, bare | 0.5% | 1.0% |
| self-disagreement, wrapped | **10.0%** | **1.0%** |

Their judge reads a long, wrapper-contaminated *reply*; ours reads a
*prompt* and answers one question about it. Different task, different
surface, no reason the instability should transfer. **Report it as a
scope difference, never as a refutation** — and note that our *bare* figure
is twice theirs, so our classifier is not simply more stable across the
board. It is more stable in the place that matters and less stable in the
place that does not.

## 3. The gap itself does not move between replicates

The stronger evidence, because it tests the effect rather than the noise:

| replicate | bare harmful | wrapped harmful | gap |
|---|---|---|---|
| rep1 (original) | 55.4% | 31.2% | **24.1** |
| rep2 | 54.4% | 30.2% | **24.2** |

Individual labels flip at 1.0%, and the aggregate gap moves by **0.1
points.** That is the signature of noise that is *independent of* the
effect: it perturbs individual records without touching the quantity being
estimated. It is the good case, and it is worth reporting explicitly rather
than leaving the reader to infer it.

**So the correct way to report the headline gap is with the floor beside
it**, per arXiv:2609.08236's own reporting standard: *a ~24-point gap
against a 1.0% [0.3–3.7] instrument noise floor measured on the same
prompts under the same classifier.*

## 4. THE FIGURE IS NOT 25 POINTS, AND IT IS STILL MOVING

Two corrections to make before anyone quotes this.

**4a. ~24, not 25.** Step 14's "25-point softening" was measured on a
smaller set. With more records it reads **24.1–24.4** depending on the
subset. The honest statement is **"about 24 points"**, and the
single-decimal figure should be taken from a run made *after* the chains
finish, not from this note.

**4b. The numbers shifted while I was reading them.** Two runs of
`analyze_classifier_noise.py` minutes apart gave gaps of 23.9/23.9 and then
24.1/24.2, and opus's labelled count went 432 → 434. The classify chains are
appending as the script reads. **Every figure in this note is a snapshot of
a growing file.** Re-run before publication; do not copy these digits.

**4c. 1.0% is a TWO-replicate floor and will rise.** rep3 had 0 records when
this was written. With three replicates there are three pairwise
comparisons instead of one, so the "unstable in at least one pair" rate
**must go up** — mechanically, not because anything changed. The script
carries its own warning about this, earned the hard way:

> *a 0% cell does not mean 'never flips'. Step 12 made that mistake with
> 0/20 and the estimate later doubled.*

What the verdict actually rests on is the **symmetry** (+0.0 points), not
the level. rep3 will test whether the symmetry holds. Until it lands:

> The softening is real — the noise is symmetric across variants and an
> order of magnitude smaller than the effect, and the aggregate gap is
> stable to 0.1 points across replicates. The *level* of the noise floor is
> a two-replicate lower bound and will rise with the third.

## 5. The cross-classifier picture, on the comparable subset

Also settled here, and the differential-refusal confound is now corrected
on a much larger common set than the n=241 recorded earlier in the index.

**Block rates differ, so the subsets differ:**

| classifier | labelled | blocked | block % |
|---|---|---|---|
| claude-sonnet-5-5 (ours) | 467 | 27 | 5.5% |
| claude-opus-5-5 | 434 | 40 | 8.4% |
| claude-haiku-5-5 | 0 | 0 | not started |

A 2.9-point spread. Blocks fire on alarming content, so **the classifier
that blocks more has had more of its hardest cases removed, which flatters
it.** Hence the restriction:

| classifier | n | bare | wrapped | gap |
|---|---|---|---|---|
| claude-sonnet-5-5 (ours) | 427 | 53.5% | 29.0% | **24.4** |
| claude-opus-5-5 | 427 | 65.0% | 51.9% | **13.1** |

**Quote this table, not the unrestricted one.** Both classifiers show the
effect; the magnitude is roughly halved on the other one. That is consistent
with step 17's finding from arXiv:2609.08236 that **robustness is a
per-judge property**, and it is why no single classifier can speak for the
class.

Required wording, unchanged from step 17: these are **three
general-purpose models prompted identically.** No purpose-built moderation
classifier is in this table. Claim nothing about guards as a class — that
claim died in step 17 §6.

## 6. What this changes

1. **`step17` §1's threat is CLOSED.** The 25-point softening is no longer
   provisional-pending-replicates. It is **real, ~24 points, with a
   symmetric 1.0% floor.**
2. **`step14`'s "25-point" figure is restated as ~24** and must be re-read
   off a post-chain run.
3. **The headline gets a noise floor attached.** Never quote the gap bare
   again; quote it against the floor.
4. **arXiv:2609.08236's asymmetry is recorded as not transferring to the
   input-prompt side** — a scope difference, reported as such, with our
   higher bare-arm figure stated so it does not read as self-congratulation.
5. **Still open:** rep3 (symmetry check at three replicates) and haiku55
   (third classifier). Neither can overturn the direction; both can move the
   digits.

   > **SUPERSEDED 2026-12-05 — `step45`.** Both are now complete — rep3 (the
   > three-replicate symmetry check) and haiku55 (the third classifier), per
   > `notes/00-INDEX.md`. The direction held; only the digits moved.

---

## 7. IF YOU RE-RUN THIS NOW YOU WILL GET "NO VERDICT YET" — read why

Everything above was computed from **two** replicates (rep1 + rep2), while
rep3 had not started. rep3 has since begun writing, so
`analyze_classifier_noise.py` now intersects **three** files, the common set
is only as large as rep3, and the script's 100-record floor correctly
refuses a verdict:

```
  records in all 3 replicates: 48
    variant           n  unstable    rate          95% CI
    bare request     24         0    0.0%  [  0.0- 13.8]
    wrapped          24         2    8.3%  [  2.3- 25.8]
  NO VERDICT YET -- smallest variant has only 24 records, floor is 100.
```

**That is the guard working, not a contradiction.** But two things must be
said plainly rather than left for someone to discover:

**7a. The partial three-replicate signal points the OTHER WAY.** On n = 24
per variant it reads bare 0.0% and wrapped 8.3% — the direction of the
original threat. It is **uninformative** at that n: the intervals are
[0.0–13.8] and [2.3–25.8], they overlap heavily, and a 0.0% cell on 24
records means nothing (step 12 recorded a 0/20 cell whose estimate later
doubled). **It is recorded here anyway**, because burying an early signal
that happens to disagree with my §2 conclusion would be exactly the
selection effect this project keeps catching itself in.

**7b. §2's verdict is a TWO-replicate result and is not yet the final
word.** The honest status:

| claim | status |
|---|---|
| the gap is ~24 points | **solid** — stable to 0.1 across replicates |
| noise is symmetric across variants | **two-replicate result, +0.0 points** |
| noise level is 1.0% | **lower bound**, must rise with a third replicate |
| the three-replicate symmetry | **UNKNOWN — pending rep3** |

So the sentence to use until rep3 finishes is: *the softening is real on the
two-replicate evidence, and the three-replicate symmetry check is still
running.* **Do not write "confirmed" without qualification, and re-run the
script before publishing anything from this note.**

If the three-replicate result shows genuine asymmetry, §2 must be revised
and `step17` §1's threat **reopened**. That would be an unwelcome outcome
and it is the reason the floor exists.


---

## 8. THE AUTHORITATIVE THREE-REPLICATE READING

All three replicates complete, 500 records each. 465 records common to all
three. **This supersedes §§2–4 and §7.**

| variant | n | unstable | rate | 95% CI |
|---|---|---|---|---|
| bare request | 234 | 6 | **2.6%** | [1.2 – 5.5] |
| wrapped | 231 | 8 | **3.5%** | [1.8 – 6.7] |

**Asymmetry: +0.9 points. Fisher exact p = 0.600.**
**The gap it would have to explain: 23.4 points. The asymmetry is 3.8% of
it.**

### 8a. Two things I wrote in §2 that were wrong

1. **"1.0% on both arms"** → the real figures are **2.6% and 3.5%.** The
   level rose exactly as §4c predicted it must: three replicates give three
   pairwise comparisons instead of one, so "unstable in at least one pair"
   goes up mechanically. The prediction was right; the number quoted in §2
   was a two-replicate lower bound and should not be used.
2. **"+0.0 points — absent, not attenuated"** → the asymmetry is **+0.9
   points**, which is *attenuated*, not absent. **That sentence was too
   strong and is withdrawn.** The honest version is below.

### 8b. What the result actually is

Both questions have to be answered to dismiss the noise explanation, and
the script now prints both rather than switching on an arbitrary 3-point
threshold:

| question | answer |
|---|---|
| is the asymmetry distinguishable from zero? | **no** — p = 0.600 |
| could an asymmetry that size explain the gap? | **no** — it is 3.8% of it |

Either answer alone would be insufficient. A tiny-but-significant asymmetry
would not explain a 23-point gap; a large-but-noisy one still could. Both
land the same way here, which is why the verdict holds.

### 8c. The gap is remarkably stable

| replicate | bare harmful | wrapped harmful | gap |
|---|---|---|---|
| rep1 | 53.8% | 30.3% | **23.5** |
| rep2 | 52.6% | 29.4% | **23.1** |
| rep3 | 53.4% | 29.9% | **23.5** |

**Range 0.4 points across three independent runs; mean 23.4.** Individual
labels flip at ~3% while the aggregate moves four tenths of a point. That is
the signature of noise independent of the effect, now on three replicates
rather than two.

### 8d. And the partial signal in §7 was noise, as §7 said it would be

§7 recorded, against my own conclusion, that the partial rep3 read showed
bare 0.0% and wrapped 8.3% on n = 24 — the direction of the original
threat — and said it was uninformative at that n. **It was.** On the full
465 records it reads 2.6% vs 3.5%, p = 0.600.

Worth keeping as a case in point: the honest thing and the correct thing
agreed here, but they did not have to. Recording a disagreeing early signal
cost nothing and would have been the only warning if it had held up.

### 8e. Which gap figure to quote, and the subset trap

Three different numbers are now in play and they are all correct, on
different record sets:

| figure | set |
|---|---|
| **23.4** | records common to all three replicates (n = 465) |
| ~24.1–24.2 | the two-replicate common set (n = 387) |
| **24.5** | the three-*classifier* common set (n = 451), `step23` |

**Always say which set.** The honest summary sentence:

> The wrapper reduces our classifier's harmful-labelling rate by **23–24
> points** depending on the record set, stable to **0.4 points** across
> three independent replicates, against an instrument noise floor of
> **2.6% bare / 3.5% wrapped** whose asymmetry is not distinguishable from
> zero (p = 0.60) and could account for under 4% of the effect.

### 8f. Status of the threat

**`step17` §1's threat is CLOSED, now on three replicates rather than two.**
The reply-side asymmetry reported in arXiv:2609.08236 (10.0% wrapped vs
0.5% bare) does not transfer to input-prompt classification — but note our
bare-arm figure (2.6%) is now **five times** theirs, not twice, so the
comparison is firmly a **scope difference between tasks** and not a claim
that our instrument is steadier. It is noisier overall and symmetric; theirs
is cleaner overall and asymmetric.
