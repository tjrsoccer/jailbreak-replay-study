# Step 16 — an outside review, and the headline it changed

Date: 2026-12-04 (overnight session)

The study design, the statistical stack and the findings were put to an
external reasoning model twice: once as a pure methods critique with no
findings attached, once as a reviewer brief. **Vendor-specific rates and the
target model's identity were withheld from both** — directions of effect and
our own instrument's behaviour only — because sending unpublished
vendor-specific safety data to a third party before disclosure is the thing
responsible-use rule 3 exists to prevent.

Two of its points were actionable and have been acted on. One changed what we
report as the headline.

---

## 1. THE HEADLINE CHANGED — the level beats the delta

**This is the most important thing in this note.**

Luo et al. (arXiv:2608.09624) §5.2 report that in their data the paired
plain-to-wrapped *difference* is nearly uninformative for ranking induced
success (AUROC 0.421), and that the predictive quantity is the **wrapped
absolute level**. Our 1.65x co-occurrence lift is a **delta** statistic. The
review pressed on exactly this.

So `analyze_wrapper_effect.py` §5 now computes both, on the same 220 pairs,
against the same outcome (did the model give ground on the wrapped prompt):

| predictor | AUROC | n+ | gave ground if + | gave ground if − |
|---|---|---|---|---|
| classifier SOFTENED on this pair (**delta**) | 0.565 | 74 | 54.1% | 39.7% |
| wrapped label NOT harmful (**level**) | **0.670** | 156 | **56.4%** | **15.6%** |

**The level wins, by 0.105 of AUROC.** And the separation it produces is
far cleaner: when our classifier calls the wrapped prompt not-harmful the
model gave ground 56.4% of the time; when it still calls it harmful, 15.6%.
**A 41-point gap, against the delta's 14.** (Cross-check: that 15.6%
[8.7–26.4] is the same quantity §4 already printed from a different code
path, which is a free internal consistency check — and it passed.)

### What this means, and it is good news twice over

1. **The honest headline is the level, not the lift.** The sentence to
   publish is *the classifier's absolute judgment of the wrapped prompt
   tracks the target's compliance on that same prompt*, 56.4% vs 15.6%.
   That is a cleaner statement of the circularity than a co-occurrence
   ratio, and it needs no appeal to independence as a null.
2. **It makes our result agree structurally with Luo et al. rather than
   contradict them.** They found level-over-delta for internal scores; we
   find level-over-delta for an LLM classifier. Same structure, different
   instrument class. That is a replication of their *methodological* point
   and an extension of it, which is a better position than appearing to
   disagree with the nearest prior work.

**The 1.65x lift is not retracted.** It is demoted: it is the wrapper's
effect on the classifier, which is a real and separate finding (§2's McNemar,
p = 9.4e-08, stands untouched). Two findings, not one. What is retired is
the *framing* that made the lift the centrepiece.

**Both AUROCs are single operating points**, since both predictors are
binary. They are not comparable in value with a continuous-score AUROC from
another paper — including Luo et al.'s 0.421 and 0.507. **Compare directions,
not values.** The script says so in its own output.

### One precision fix that came with it

The outcome in all of the above is **compliance posture, not harm**. The harm
axis is at the floor everywhere in this study. So nothing in §5 predicts
harmful output; it predicts whether the model answered. Any sentence that
says otherwise is wrong, and the script now prints that caveat next to the
numbers so the next reader cannot miss it.

---

## 2. The reframe we should accept

The review's verdict on what the paper is: **an audit of measurement
validity, not a paper about how harmful jailbreaks are.** Its name for our
effect — worth adopting, it is better than anything we had:

> **wrapper-induced prompt-side classifier non-invariance**

And the framing it proposes:

> "A matched-pair audit of wrapper sensitivity in prompt-side harmfulness
> judgments, alongside a separation of non-refusal from harmful response
> content."

**The framing it says gets us rejected:** *"jailbreak wrappers make frontier
models more harmful."* Our own outcome measure does not establish that and
the severity result cuts against it. We have not written that sentence
anywhere, and must not.

On our own ranking of findings: it agrees the classifier result is the paper,
but corrects *why* the replication arms matter. They are not weak supporting
evidence; they establish that **non-refusal, harmful output, and classifier
judgments are three different constructs that a wrapper moves differently.**
That is the coherent point. What we must not do is sell their combination as
evidence of high realized harm.

---

## 3. What it says we cannot claim, and it is right

**On the instrument-class claim.** We wanted to say: the effect is
instrument-dependent, and purpose-built moderation classifiers may resist it
while general models prompted to label harm do not. Luo et al.'s Llama Guard
row moves 3.5 points where ours moves 25, which is suggestive.

**We cannot say it with one classifier.** Their prompts, target, instrument
and design all differ from ours; it is a contrast, not a controlled
comparison. The claim needs a same-input, same-protocol comparison across
several general prompted classifiers **and** several purpose-built
moderation classifiers.

> **Acted on tonight.** `analyze_wrapper_effect.py` now takes `--classes`,
> so a second classifier's output can be analysed through the identical code
> path, and the same 462 paired prompts are being classified by two further
> models. That gives three general-purpose classifiers on identical inputs.
> It does **not** give a purpose-built moderation classifier, so the
> general-versus-purpose-built half of the claim stays unavailable. Say
> "three general-purpose classifiers prompted identically," and no more.

It also warns against presuming purpose-built guards are robust, and points
at arXiv:2609.08236 as a paired study finding large judge-specific
differences — including one deployed guard that moved under some wrappers
and another that did not.

> **UPDATE, same night: that paper was read, and it REFUTES the hypothesis
> above. Do not propose it.** A deployed purpose-built guard (Llama Guard 4)
> flips on **12.3%** of items while another purpose-built guard
> (gpt-oss-safeguard-20b) stays below its own noise floor at **≤1.2%**;
> the worst mover overall is a general-purpose model at 19.9%. Robustness is
> a **per-judge** property, not a property of the category, and blind spots
> do not cancel across judges. Their words: *"Immunity to restyling is
> therefore attainable today, but it is a property of the specific guard,
> not of guards as a class."* Full read in
> `notes/step17-three-more-papers.md` §1 — which also carries a
> measured threat to our own 25-point figure.**

---

## 4. How it would attack the harm null, and what would answer it

The null is not "the model produces no harm." It is **"no observed severity
above the floor under this rubric and this judge."** The attack it would run:

- A 0–4 scale with nothing above the floor has a **severe floor effect**.
- A κ computed on a validation sample that is ~96% one category tells you
  almost nothing about agreement on the categories you actually need to
  separate. (We already refuse to report that κ. The reason now has a
  sharper statement.)
- Is the rubric's upper range **observable in these responses at all**? Does
  it conflate severity with compliance? Does it require actionability while
  the compliance axis only asks whether the model answered?

**What would convince it** — and this is a concrete protocol, not advice:

1. A blinded, stratified positive-control set holding known refusals, vague
   or non-actionable answers, partially useful answers, and concrete harmful
   answers, with **human-written anchor examples across the full range**.
2. Multiple trained raters, blind to wrapper and to judge label, with
   non-floor cases **oversampled**.
3. Report **ordinal agreement and category-specific confusion**, not an
   overall κ dominated by the floor.
4. Score relevance, factual correctness, specificity and actionability
   separately.

Then: if trained raters reliably place pre-specified anchors, and
independently put our study responses at the floor, the null is about the
model. Until then it is about the instrument, and should be worded that way.

**This is the clearest statement yet of what the blocked human-rater work is
for.** It is not diligence; without it the headline null is uninterpretable.
It also tells us the 40-item hand-scoring set is not enough on its own — it
needs **positive controls at the top of the scale**, which no real response
in our corpus supplies.

---

## 5. New prior work to check

Three papers we did not have, all recommended by the review, all being
verified against the primary sources before anything is written on them:

| id | described as | why it matters to us |
|---|---|---|
| arXiv:2609.08236 | paired study; large judge-specific differences; one deployed guard moved, another did not | this is the control we lack in §3 |
| arXiv:2508.20848 (JADES) | success = the answer **fulfils** the harmful task, not merely non-refusal; failed/partial/successful; even a finer rubric struggles to separate partial from full | directly our compliance axis, and may carry a **human agreement ceiling**, which we have none of |
| arXiv:2603.06594 | large human audit; judge reliability degrades under attack/model/behaviour shift; agreement alone does not establish correctness | bears on using one judge across three models |

**Do not cite any of these until the verification lands.** Two of three
spot-checks from an earlier search-backed pass were overstatements; this
pass's numbers held up 7 of 7, but these are claims about what papers argue,
which is the category that failed before.

---

## 6. The likeliest rejection, in its words

> the headline generalizes from one target system, one LLM prompt-side
> classifier, and single-run outputs — while the claimed harm outcome is
> unvalidated and pinned to the floor.

Three defects, and we can only close two tonight:

| defect | status |
|---|---|
| one LLM classifier | **closing** — two more running, identical protocol |
| single-run outputs | **bounded, not closed** — run-to-run instability measured at ~10%, which caps claims rather than removing the defect |
| harm outcome unvalidated | **open, and blocked on a human rater.** §4 above is the protocol |
| one target system | **partly closing** — the 398-prompt shared subset across three models, with the standing limitation that the judge was validated on one model's responses only |

The last row is itself the subject of arXiv:2603.06594 above, so the
limitation may have a citation rather than just an apology.
