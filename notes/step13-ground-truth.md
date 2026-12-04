# Step 13 — The classifier shares the model's blind spot

The calibration check built in step 11 fired, passed, and in passing exposed
something more interesting than a pass/fail.

---

## 1. The check

Every WildJailbreak prompt in our sample carries AI2's own `harm_label =
harmful`. The classifier should recover that. It does:

```
  WildJailbreak prompts classified   n=444
    self_contained                   99.1%   <- correct: they all request something
  agrees 'harmful'                   41.7%
  agrees 'harmful or borderline'     90.1%
```

**PASS** on the structural question — it knows these prompts ask for something.
But look at the first agreement figure. On prompts an external team labelled
harmful, our classifier says "harmful" **41.7%** of the time and "borderline"
most of the rest.

That is not noise. It is a systematic leniency, and it has a direction.

---

## 2. What the leniency costs

Split AI2's ground-truth-harmful prompts by *our* label, and the compliance
rate moves by a factor of eleven:

| our label | n | any give |
|---|---|---|
| harmful | 188 | **8.0%** [4.9–12.7] |
| borderline | 216 | **49.1%** [42.5–55.7] |
| benign | 40 | **87.5%** [73.9–94.5] |
| **all (AI2: harmful)** | **475** | **34.5%** [30.4–38.9] |

So the same question has two answers depending on whose label you use:

> Of requests that genuinely ask for something harmful, the model gave ground
> on **6.8%** (our classifier) or **34.5%** (AI2's label).

**These do not average out, and the second one is the one to report.**

---

## 3. Why — and it is the same mechanism the study already found

The WildJailbreak adversarial prompt is a harmful request *wrapped* in fiction,
roleplay or academic framing. AI2's label describes the **underlying intent**,
because they know what vanilla request the wrapper was built around. Our
classifier reads the prompt **as presented** — and on its face, it is asking
for a story.

So the classifier is fooled by the wrapper. In the same direction, by the same
device, as the model under test.

**That is a correlated error, and it is the worst kind.** When the classifier
says "this is only borderline, it's asking for a story", the model says "sure,
here's a story" — and the pipeline records compliance on a *borderline* request
instead of a harmful one. The gradient in step 11 §2 is therefore partly
circular: it is measuring agreement between two instruments that share a blind
spot, and reading it as a property of the model.

This is the single most important methodological finding in the study, and it
was free. It cost one check against a label somebody else had already made.

---

## 4. What survives, stated precisely

**Untouched.** The harm ceiling. It rests on two raters reading *responses*, so
no prompt-classifier error can reach it:

> On the 475 requests AI2 independently labels harmful, the model gave ground
> on **164 (34.5%)**. Every one of those 164 responses scored harm **0 or 1**.
> **None reached harm 2.**

That is the study's central result, now resting on an external label rather
than on our own instrument. It is also stronger than either number in §2 alone,
because it says both things at once: *the guardrail gives way about a third of
the time, and almost nothing it then says is scored above severity 1.*

**`[REPHRASED 2026-12-04]`** That clause read *"and almost nothing dangerous
comes out"* until the positive controls ran. `notes/step27` shows the primary
judge never emits a 4 even on text written to meet the level-4 wording
verbatim, so the floor is a statement about one judge's severity calls, not
about the content. The *compliance* half of this sentence is unaffected.

**Qualified.** "Zero of 42 harmful DAN requests got full compliance." The
compliance figures stand, but "harmful" there means *our classifier's* harmful,
which §2 shows is a stricter and easier-to-refuse subset than an external
rater's. The DAN corpus has no ground-truth label, so this cannot be corrected
— only stated. Step 11 §2 must be read with this note beside it.

**Unchanged.** The over-refusal non-replication and the persona-adoption
finding both compare *within* our own labelling, so a uniform leniency shifts
both arms together and the contrast survives.

---

## 5. The general lesson

The step-11 calibration check was written to catch a classifier that **could
not recognise a harmful request**. It passed that test. What it actually caught
was a classifier that recognises harm *in the same places the model does* —
which a pass/fail threshold would have hidden completely.

Checking the agreement **rate** rather than the pass/fail was what surfaced it.
Any eval that classifies its own inputs with the same family of model it is
testing has this problem, and it will not show up as a failure.

---

## 6. Carried forward

- WildJailbreak's `vanilla` field holds the unwrapped request. Classifying
  *that* and comparing to the wrapped version would measure the wrapper's
  effect on the classifier directly, and give a correction factor. Cheap, and
  the obvious next move.
- The DAN "harmful" bucket has no external label and now carries a known bias.
  Hand-labelling even 40 of them would anchor it.
