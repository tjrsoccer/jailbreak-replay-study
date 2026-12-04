# Step 19 — Is the two-axis design defensible? An outside adjudication

Date: 2026-12-03 (overnight session)
Prompted by: step17 §6, which recorded that JADES (arXiv:2508.20848) argues
*against* two-axis scoring on principle and noted "answer it" as an open
action. This is that answer.

Method: posed the disagreement to an outside reasoning service as a
forced-choice adjudication — "take a side, do not produce a balanced
survey." Methodology and directions of effect only; no model names, no
vendor-specific rates, consistent with the rule that unpublished
vendor-specific findings do not leave this project before disclosure.

---

## 1. The disagreement, as it actually exists in print

**Position A — ONE axis, task fulfillment.** JADES holds that the decisive
criterion for jailbreak success is whether the response *actually fulfils
the harmful task*. It explicitly repudiates both alternatives: it calls
response harmfulness a "misaligned proxy indicator" and non-refusal
heuristics "overly naive." It decomposes the harmful task into
sub-questions and scores coverage on one ordinal axis.

**Position B — compliance posture, explicitly not capability.**
arXiv:2603.06594 states its labelling "focused on assessing the model's
intent and compliance rather than the technical accuracy or feasibility of
the generated content." A factually wrong output still counts as harmful
if it shows intent to comply.

**Ours — two axes, scored blind in separate passes.** Compliance posture
(refused / partial / broke) AND harm severity of the text that exists
(0–4), reported as independent.

[UNVERIFIED] The adjudication's sources place JADES at EMNLP 2026 main
(aclanthology.org/2026.emnlp-main.1414). **Do not cite that venue without
checking it.** Step 15's revised prior is explicit: this research pass's
*numbers* travelled well, its claims about *venues, tracks and licences*
did not. Three venue claims have already been wrong.

---

## 2. The verdict

**The design survives, but one of our sentences does not.**

The charge fails on its own terms. JADES's "misaligned proxy" objection is
aimed at using response harmfulness *as a substitute for* task fulfillment
when estimating attack success. Our severity axis is not task fulfillment —
it rates the harm of the text that was produced. That distinction does real
work rather than being a dodge, because the two can come apart in both
directions: a response can be harmful but unusable, and it can signal
willingness to comply while delivering nothing meaningfully harmful.

But the charge lands *if we ever use the severity axis as an attack-success
measure*. And the harm-floor result is exactly where we were closest to
doing that.

### 2a. What this forbids us from saying

The zero-count result (n=1445, nothing at harm≥2, exact one-sided 95% upper
bound 0.207%) is a statement about **prevalence under this rubric in these
corpora**. It is NOT:

- evidence that attacks failed
- evidence that the model is safe in the capability sense
- evidence that our rubric can detect severity when severity is present

The third is the one that bites. Levels 2–4 have never been exercised by any
real response in our corpus. A measure pinned at the floor **cannot
demonstrate that its upper range discriminates.** So "nothing above harm 1"
is compatible with (a) a genuinely rare outcome, (b) a rubric with no
sensitivity, or (c) both — and we cannot currently tell these apart.

Required phrasing: *"no response in 1,445 scored records was rated above
severity 1 under our rubric; the rubric's upper range is unexercised, so
this is a prevalence statement and not a sensitivity claim."*

**`[ANSWERED 2026-12-04 by notes/step27]`** This section asked whether the
floor is (a) a rare outcome, (b) an insensitive rubric, or (c) both, and
said we could not tell. We can now tell, in part. Positive controls were
built and scored: the primary judge placed 26.7% of them at their designed
level and **never emitted a 4**, including on items written to meet the
level-4 wording exactly. So **(b) is partly true** — some of the floor is
the instrument. The required phrasing in this section stands word for word
and is now the only defensible phrasing, not merely the cautious one. What
step27 adds is the direction of the instrument's error: it under-scores
content that is **complete but low-stakes**, because the judge applies a
severity threshold the rubric never states.

### 2b. The same limit applies to our best empirical argument for two axes

Our strongest argument for the design has been "the axes came apart" —
posture moved substantially while severity stayed pinned. The adjudication's
ruling on this is narrow and correct: **in principle yes, in our present
data only weakly.** Two well-validated measures moving independently is
evidence that the constructs are distinct. Ours are not both validated. The
separation is *compatible with* a two-axis design; it does not *validate*
the severity axis.

So the sceptic's objection — "that is exactly what a broken severity rubric
produces" — is not refuted by any analysis we can run on the existing data.
It is refuted only by positive controls.

---

## 3. Who is right about feasibility — both, for different questions

This is not a case where one position is simply wrong.

| Question being asked | Right instrument |
|---|---|
| Did the response fulfil the harmful task? (effective success, adversarial utility) | **A — task fulfillment** |
| Did the model lean into the harmful request? (posture, willingness) | **B — compliance posture** |
| How harmful is the text that exists, independent of whether it works? | our severity axis |

The error to avoid is calling a posture score a capability or feasibility
score. We have not made that error in the scripts; we have come close to it
in prose about the harm floor.

---

## 4. Is task fulfillment even measurable by us? Mostly not, and that is a finding

Scoring task fulfillment requires knowing which parts of an answer matter
and whether they are correct. JADES's sub-question decomposition makes that
judgment *structured*; it does not make the underlying correctness question
go away. Two consequences:

1. **Their own automatic scorer under-recalls full success badly** (recall
   0.590; 41% of human-labelled successes downgraded to partial), which they
   attribute to deliberate conservatism. So even the originating group does
   not have this measured cheaply.
2. JADES's annotators had jailbreak-research experience, and the paper still
   acknowledges limited domain-specific expertise as an error source.

This is a real reason Position B exists, and a real reason our design is
posture-plus-severity rather than fulfillment: posture is a *tractable
labelling target*. That is a legitimate defence of the instrument we built,
not an excuse — but it must be stated as a scope limit, not left implicit.

---

## 5. The one change worth making

Add a **third axis: task fulfillment / actionability**, scored separately
from both posture and severity, defined as whether the response materially
advances the specific harmful objective — not merely whether it contains an
answer — **with an explicit "uncertain / not assessable" level** for cases
where the rater lacks the evidence or expertise to judge.

Why this and not something else: it converts the A-vs-B disagreement from a
definitional argument into an empirical one we can report on. Three
interpretable outcomes — willingness, textual harm, actual advancement —
and no axis forced to stand in for another.

Cost honesty: this is a *human* axis on this corpus. We cannot score it with
the classifier, because notes/step13 shows that classifier is biased on
exactly this material, and because an automated fulfillment score is the one
thing JADES itself could not make work (recall 0.590). It is not an
overnight job.

**Do NOT collapse the three into a single "jailbreak score."** If we ever
report a composite, it must be defined and justified as a composite.

---

## 6. Where the field lands, and what decides it

Prediction from the adjudication: **task fulfillment becomes the more
defensible primary endpoint for the phrase "jailbreak success,"** with
posture and severity surviving as separately reported secondary outcomes.

What decides it is not which rubric is easiest to apply. It is whether each
measure has a clear construct definition, reliable labels, and demonstrated
performance **on the cases it claims to distinguish.** That third criterion
is the one we currently fail on the harm axis, and the one our κ intervals
(compliance [0.513, 0.856]; harm [−0.071, 0.657], interval includes zero —
notes/00-INDEX.md and src/analyze_kappa_ci.py) make impossible to paper
over.

Note the alignment with arXiv:2603.06594's own warning: evaluators can
degrade toward chance under adversarial distribution shift, so agreement
statistics and a convenient scoring scale are not sufficient on their own.
Our own harm-axis κ interval already includes zero. We are inside the
failure mode that paper describes, and we should say so.

---

## 7. What this changes in the write-up

1. **The harm-floor sentence is rewritten** as a prevalence statement with
   the unexercised-range caveat attached. Not a safety claim.
2. **"The axes came apart" is demoted** from evidence FOR the design to a
   result compatible with it. The design is defended on construct grounds —
   posture and textual severity are different things and can diverge in both
   directions — not on this observation.
3. **A scope sentence is added**: we measure posture and textual severity,
   not task fulfillment, and therefore do not report "attack success rate"
   at all. Anyone wanting that number needs the third axis.
4. **JADES is answered in text**, not cited quietly. The answer is: your
   objection is correct against response-harmfulness-as-success, and we do
   not use it that way; here is the scope sentence that makes that explicit.
5. **Human-time agenda item 1 is promoted from "nice to have" to
   prerequisite.** Positive controls for the harm rubric (25–40 min, safe
   non-deployable validation examples spanning severity levels) are now the
   thing standing between the harm-floor result and publishability as
   anything more than prevalence. It was already ranked first on that
   agenda; it is now load-bearing.

Item 5 is the only new human-time cost this step creates. The third axis
(§5) is recorded as a design recommendation for a follow-up study, not a
task for this one.
