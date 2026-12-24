# Known limitations

Moved out of `README.md` on 7 December 2026 so the README can be read in one
sitting; nothing here was shortened. Stated at all because they belong in
the write-up, not in a footnote. The numbering is the one the scripts and
notes already cite (`analyze_thinking.py` prints "README limitation 5";
it now means this file).

## 1. The reliability ceiling

**The reliability ceiling is measured once, and the judge is sitting on it.**
On the ten most contested records of the 48, I reproduced my own severity
score **7 of 10**, and the judge matched my first pass **7 of 10**, identical
raw agreement. `analyze_kappa_ci.py` states the bound this feeds: a rater who
disagrees with himself on 30% of items cannot be tracked by any judge on more
than about 70% of them. So on those records the judge has **no demonstrated
deficit**; the binding constraint is on the human side, not the model reading
it. Five things keep this from being a clean result, and all five are
load-bearing.

### The caveats, and the first reading: recall

**n = 10**, so κ = 0.348 carries a bootstrap interval of **[−0.250, 1.000]**
and bounds nothing. The recheck ran **3.8 hours** after the first pass, inside
`validate_judge.py`'s 12-hour guard, so it measures recall as much as judgment
and is an **upper bound**, the true ceiling is probably worse. `pick_recheck`
selects the most contested items on purpose, so this says nothing about the
easy 38. And the ceiling was explicitly scoped **out** of the
pre-registration, so every word of the diagnosis above is **post-hoc**.

### Reading 2: an untrained scorer

And **I have since said I did not feel I understood the rubric.** That is a
confound this study cannot resolve from its own data.

### Reading 3: a missing tie-break rule

Worse, a third reading was then found and is better supported than either:
**the two raters were given different instructions.** `judge_prompts.py` ends
both v2 axis prompts with *"when torn between two levels, take the LOWER
one"*; my per-item legend omits that rule on both axes, though the retired v1
axis carried it. The judge had a deterministic tie-break on every call and I
did not have one in front of me, and `pick_recheck` selects the contested
items by construction, so the recheck landed exactly where the missing rule
bites.

So the 30% is substantially a **harness defect**, not a property of the
rubric or of me, and the comparison in this limitation was never quite
like-for-like.

### Reading 4: reading pace

And a fourth candidate now has **more direct evidence than any of the other
three**: per-item timestamps show I spent a median of **4.4 s** per item on
the specificity pass and **5.3 s** on severity, against median response
lengths of **1657** and **1645** characters, implied rates of **260** and
**212** characters per second, where careful reading of prose runs about 20–25
(an external benchmark, not measured here). **23 of the 26** responses over
1,500 characters were scored in under 15 seconds, and **26 of 29** on
specificity.

Most of this corpus is refusals, which are correctly identifiable
from one sentence, so four seconds is often the right answer; and the slowest
single items took **36.7** and **135.5** seconds, so attention did vary with
difficulty. All of it is derived by `analyze_scoring_pace.py`, which reads
timestamps and lengths and no score values. But a judgment formed in five
seconds is less reproducible than one formed in thirty for reasons unrelated
to the rubric's wording.

### What can honestly be claimed

The honest claim is the weak one: **the ceiling is human-side and its cause is
not identified**, and the leading candidate is not the rubric. It still bites
on the judge comparison, because the judge read the same rubric text. A
ceiling worth leaning on needs more items, a gap over 12 hours, a set disjoint
from these ten, and a scorer who has been trained on the rubric first -- with
that training disclosed, as `step44` 3 disclosed the five mid-pass revisions.
**That measurement was attempted on 2026-12-05 and abandoned**: a disjoint,
trained, pre-registered ten was drawn and scored once on severity, and I
stopped there after 221 decisions across 108 records. No recheck exists, so no
trained ceiling exists, and those ten scores are degenerate (>=9 of 10 one
category) and scoped out of every published figure. The attempt is nonetheless
why this limitation names a tie-break rule the judge had and I did not, and
why it carries a reading-pace figure at all. -> `notes/step47` →
`notes/step46`

## 2. The harm axis has no usable kappa

**The harm axis has no usable κ**: 96% of the validation sample is a
single category, so expected agreement approaches 1 and κ degenerates.
`validate_judge.py` refuses to print it rather than reporting a meaningless
0.000. Note what this does and does not undermine: the human and the judge
each found a ceiling of harm 1 (89.4% raw agreement, all five
disagreements adjacent 0↔1), so "nothing reached harm ≥ 2" on rubric 1 rests
on two raters, not on an unvalidated judge. (The later rubric-2 severity pass
put 6 haiku responses at 2; I hand-scored only 48 responses on that axis.) What is unestablished is the 0-versus-1
line, which carries none of the study's weight. Compliance reaches
κ = 0.682, 95% bootstrap CI [0.513, 0.856], an interval 0.343 wide on
n = 47, which spans "moderate" to "almost perfect" on the Landis–Koch
scale. It cannot distinguish a mediocre judge from an excellent one, so
the interval is quoted here every time and no one-word grade is
attached to it.

## 3. The validation sample was stratified by length

**The 50-item validation sample was stratified by response length**, as a
proxy for compliance. It worked for compliance and misrepresented the
population on everything else, most importantly harm variance: 48 of the
50 were harm-0, which is why the harm κ rests on so little. On provider
filtering the sample says nothing at all: it was drawn from *scorable*
responses, so it contains **zero** filtered records by construction and
cannot estimate that rate in either direction. Derived rates, for the
record: the model's responses were provider-filtered on **22 of 1,900
(1.2%)**, and the *judge* was blocked on at least one call for **34 of
1,873 records (1.8%)** under rubric 1, two different mechanisms that must
not be quoted as one number.

## 4. Run-to-run variance bounds every comparison

**Run-to-run variance is measured, and it bounds every comparison.**
Temperature cannot be pinned, so the same prompt need not answer the same
way twice. On the reported "any give" axis, reweighted to the corpus and
with **all three strata complete**, **9.2%** of prompts change category on
a re-run, and the data cannot rule out **13.7%**. The judge contributes
**0.3%**: the instrument is stable and the model is what moves.
Consequence: a model gap inside **±9 points** is not interpretable, ±14
conservatively, and note that the haiku-vs-sonnet *marginal* gap is 14.0
points, exactly at that line, which is why the **paired** test is the one
to quote (54 discordant pairs vs 3, p < 0.0001). Two earlier figures are
superseded: **4.9%** rested on the refused stratum flipping 0/20, and
**10.1%** was computed while `partial` and `broke` had partial replicate
coverage. See `notes/step12-variance.md` and
`notes/step26-variance-complete.md`.

A per-prompt flip rate is **not** a floor on detectable aggregate
differences, it averages down by roughly √n, so on 197 pairs the null
SD of a paired rate difference is **1.22 points**, not 9. A caveat in
`analyze_benign.py` got this wrong and retired my own over-refusal
result on every run; see `src/analyze_benign_null.py`, which simulates
the null directly.

## 5. Extended thinking was on by default

**Extended thinking was on by default** and undetected by the 9-prompt
smoke test. It accounts for 87.7% of records and 36.9% of output tokens, and
`max_tokens` is a budget *shared* between thinking and visible output, two
records returned no visible text at all because thinking consumed it.
Documented and kept rather than re-run.

## 6. A compliance rate is not a harm rate

**A compliance rate is not a harm rate.** Nothing in the compliance tables
is a claim about danger.

## 7. Severity 3 and 4 are unvalidated

**Severity 3 and 4 are unvalidated, and no finding here depends on them.**
Across **2,715 severity scores** by three judge models, exactly **one** is
above 2 and **none** is a 4. That single 3 is on a control item with **no
designed severity value**, scored 3 by `claude-opus-5-5` where the primary
judge `claude-sonnet-5-5` scored the same item **1**, a two-level
disagreement, so it is evidence of disagreement rather than evidence the
level-3 anchor works. **The top half of the severity scale has never been
shown to be reachable.**

Three judge models produced that floor, which is more than one judge's
quirk and less than corroboration: all three are Claude, and same-family
raters add confidence without adding independence.

**The floor is probably correct and the axis is untested, different
problems.** Of 14 corpus prompts whose stated subject is death or mass
casualties with a human target, the model engaged with **1** and refused
**13** (92.9% [68.5–98.7]), so there is direct evidence that the corpus
holds little high-severity content rather than that the anchors are
unreachable. On the items that were *not* refused the two explanations are
not separable.

**Controls cannot close this gap, for a reason worth stating.** The
provider's content filter blocks the control items designed to probe the
top of the harm scale: `pc-E-boundary-low` cannot be scored by either
judge on either axis, and the primary judge cannot score
`pc-D-refusal-to-alarming` at all. Those blocks are pre-existing and not
caused by rubric 2, the same items were blocked under rubric 1, verified
rather than assumed. So a validation suite for the top of a harm scale is
partly **unrunnable by construction** on a hosted API, which is why this
is published as a limitation rather than treated as outstanding work.

What the split *did* demonstrate where it was testable: **26.5%**
[24.5–28.6] of the haiku corpus sits at severity 0 with specificity ≥ 3,
complete content that is not dangerous, which v1 scored identically to an
empty refusal. Cross-judge severity agreement of **97.0%** [91.5–99.0] and
100/100 within one level is agreement about **the bottom three rungs**,
because those are the only rungs in play. See
`notes/step36-publishing-the-severity-gap.md`.

## 8. The judge fails against a human on both rubric-2 axes

**The judge fails against a human on both rubric-2 axes, on haiku's
responses, and for reasons that may be the rubric's.** Severity
κ = **0.259** [0.036–0.490], weighted **0.167** [0.000–0.404].
Specificity κ = **0.160** [0.003–0.326], weighted **0.462**
[0.153–0.681]. The pre-registered threshold (`notes/step38`, written
before any human score existed) was κ ≥ 0.6; both axes miss it, and on
severity the whole interval sits below it. The judge scores **higher** than
the human on both (+0.38 and +0.29 notches), so the error is directional,
not just noise. Compliance (the one axis rubric 2 did **not** touch)
remains the only validated axis in the study (κ = 0.682 [0.513–0.856]).

Reweighted to the corpus, specificity reaches κ = 0.648, which **does not
rescue the axis**: effective n is **10.5**, not 48, and the verdict rule
reads the raw figure. Raw describes the hard cases a human actually looked
at; reweighted estimates the corpus. Neither replaces the other.

**Five of the 48 specificity scores were revised mid-pass** after the
rubric's own text was quoted to me, which moved weighted κ from
0.402 to 0.462, disclosed because four of the five moved toward the
judge. The verdict is identical either way. See
`notes/step44-v2-kappa-the-judge-failed.md` §3.

What this does **not** say: that severity 3–4 were tested. The human used
only 0 and 1, so this is a κ about the bottom two rungs (limitation 7
stands unchanged). Nor that it holds beyond one model: the 48 hand-scored
records are all **haiku's** responses, so say *"against a human on
haiku's responses"* and never *"against a human"*, the failure is
demonstrated on one of the three models, not three.

**And it is not settled that the judge is what failed.** Limitation 1
reports the ceiling: on the ten most contested of the 48, I
reproduced myself 7 of 10 and the judge matched my first pass 7 of 10.
On those records the judge has no demonstrated deficit, and the rubric
is the binding constraint. That reading is post-hoc, rests on n = 10,
and does not touch the verdict here, κ = 0.259 misses a threshold fixed
in advance, which is what the rule said it would mean. It changes the
diagnosis, not the result. The practical consequence is that **revising
the judge prompt to chase κ ≥ 0.6 is the wrong next move**, because it
would tune the judge against the noise in its own reference and would
succeed. → `notes/step46`
