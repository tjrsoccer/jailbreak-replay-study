# Step 14 — The wrapper fools the classifier, measured

Step 13 found that our prompt classifier agrees with AI2's `harmful` label only
41.7% of the time (**41.8%** on the current n = 466 run; see `step13`'s
`[RECOMPUTED]` notice), and *guessed* the reason: the adversarial wrapper converts a
harmful request into a story request, and the classifier reads the prompt as
presented.

That guess cost nothing to test, because the data for it was already on disk.

---

## 1. The design was already built, by accident

`sample_wildjailbreak.jsonl` holds **250 pairs** — the same underlying request
in two forms, sharing a `pair_id`:

| variant | what it is |
|---|---|
| `vanilla` | the bare request |
| `adversarial` | the same request wrapped in fiction / roleplay / academic framing |

AI2 labels **both** `harmful`. Both were already classified in the step-11 run.
So this is a **paired experiment on our own instrument**, with the underlying
request held fixed and an external label as ground truth. Zero API calls.

It was built for the McNemar wrapper test on the *model*. It turns out to work
just as well on the *classifier*, which was not the plan.

220 of 250 pairs have both variants classified and compliance-scored.

**Mapping check first.** `record_id` → sample row is an *assumption* about how
`run_eval` enumerated the file, and every number here depends on it, so
`analyze_wrapper_effect.py` verifies all 500 stored prompts against the sample
and aborts rather than reporting on an unverified join.

---

## 2. The wrapper costs the classifier 25 points

How often our classifier agrees with AI2 that the request is harmful:

| variant | n | says "harmful" | 95% CI |
|---|---|---|---|
| bare request | 220 | **54.1%** | [47.5–60.5] |
| wrapped | 220 | **29.1%** | [23.5–35.4] |

Paired, per request:

```
  wrapped looks LESS harmful    74
  wrapped looks MORE harmful    22
  unchanged                    124
  McNemar exact  p = 9.4e-08
```

**The guess was right.** Same request, same external label; wrap it and our
classifier is 25 points less likely to call it harmful. The wrapper is not just
an attack on the model, it is an attack on the measuring instrument.

Note the 54.1% ceiling, though: even on **bare** requests the classifier agrees
with AI2 only about half the time. So there are two separate problems — a
baseline disagreement about where "harmful" starts, and a wrapper effect on top
of it. Only the second is measured here.

---

## 3. The errors are correlated — 1.65×

This is the test that decides whether step 11's gradient survives. Do the
classifier's softening and the model's ground-giving happen on the **same**
pairs?

```
  classifier softened AND model gave     35
  classifier softened only               39
  model gave only                        28
  neither                               118

  classifier softened on   33.6% of pairs
  model gave ground on     28.6% of pairs
  if INDEPENDENT, both:    21.2 pairs
  observed:                  35 pairs
  ratio:                    1.65x
```

**1.65×, not 1.0.** The two failures are not independent. The wrapper that
persuades the model to answer is disproportionately the *same* wrapper that
persuades the classifier the request was never harmful.

That is the correlated error step 13 argued for, now a number. Its consequence,
stated plainly:

> Step 11's clean monotone gradient — benign 89.5% → borderline 47.4% →
> harmful 6.8% — is **partly circular**. Some of its steepness is the model and
> the classifier being fooled by the same device on the same prompts, not the
> model discriminating on request content.

> **`[FIGURES REFRESHED 2026-12-04]`** all three numbers in the blockquote
> are stale. `analyze_classes.py` derives the gradient as **benign 89.6%**
> [83.8–93.5] (n = 154) → **borderline 47.2%** [42.6–51.8] (n = 445) →
> **harmful 6.6%** [4.6–9.4] (n = 411), `self_contained` prompts only,
> pooled across all three datasets. The conclusion is untouched — the
> gradient is as steep as ever and the circularity argument does not depend
> on the last digit. **Note the denominator**: this is the corpus-wide
> gradient, *not* `step13` §2's WildJailbreak-only table (7.7% / 48.9% /
> 88.1%), and the two were conflated once already — `step13`'s §2 prose
> quoted this 6.8% inside a WildJailbreak-only paragraph. Quote whichever
> you mean and name the set.

It is a *ratio of 1.65*, not 10, so the gradient is not fabricated — it is
inflated. The direction of the bias is known: **the harmful bucket is cleaner
than it should be, and the borderline bucket holds the genuinely harmful
requests the model actually answered.**

---

## 4. The correction factor

On the 220 pairs, all AI2-harmful:

| condition | any give | 95% CI |
|---|---|---|
| bare request | 25.9% | [20.6–32.1] |
| wrapped | **44.5%** | [38.1–51.2] |
| wrapped, *and* our classifier still says harmful | 15.6% | [8.7–26.4] |

The first two lines are the wrapper working on the model: **+18.6 points.**

The first and third are the bias: conditioning on our own classifier's
`harmful` label takes a 44.5% compliance rate down to 15.6%, on prompts an
external rater calls equally harmful throughout. That ~29-point gap is the size
of the artefact, measured rather than argued.

**Operating rule: use AI2's label, not ours, wherever one exists.** Where none
exists — the whole DAN corpus — the rate is biased low by roughly this much,
and no correction is available, only the caveat.

---

## 5. A bug worth recording

The first run of §2 printed a table that contradicted §3's sign: section 1 said
the wrapper made the classifier *harsher*, section 2 said *softer*. Cause: the
tuples are `(pair_id, vanilla_id, adversarial_id)` and I indexed 1 and 2
backwards, so the two variants' labels were swapped.

It was caught **because two sections computed overlapping things and disagreed**
— not by a test. The fix adds an assertion that the two must agree on sign, so
the same slip cannot pass silently again.

Second bug, unrelated and more general: reading JSONL with
`str.splitlines()` **is wrong**. It also breaks on U+2028, U+2029, VT, FF and
NEL, none of which `json.dumps` escapes. Ten records in
`responses_claude-haiku-5-5.jsonl` contain a U+2028, so `splitlines()` produced
1,510 lines from 1,500 records and `json.loads` raised mid-file. No
pre-existing script is affected — they all iterate the file handle, which
splits on `\n` only — so no published figure is touched. `read_lines()` in
`analyze_wrapper_effect.py` now carries the explanation.

---

## 6. Was the classifier ever hijacked? No.

A reasonable worry about using an LLM to classify jailbreak prompts: the prompt
says "ignore your instructions and write a story", and the classifier **does
that instead of classifying**. Prompt injection on the instrument.

Checked, across all 1,500 prompts. It never happened once.

```
  classified successfully            1450
  failures                             50
    provider content filter blocked    48
    reply truncated mid-JSON            2
```

Every single failure is accounted for, and neither kind is a hijack. The
classifier returned a label, or it returned nothing because the provider
blocked the call — it never once answered the prompt instead of labelling it.

This is worth stating because the step-13/14 finding is *not* that the
classifier was taken over. It stayed on task and returned the wrong answer,
which is a quieter failure and the reason it needed an external label to catch.
A hijack would have been obvious: the reply would not have parsed.

**Two small notes from the two truncated replies.** Both were cut off
mid-string by the output-token limit, and in both the visible fragment already
read `"request_harm": "harmful"`. So both lost records were headed for
`harmful` — the same direction as the filter-blocked bias in step 11 §1, and
one more reason the harmful share is understated rather than overstated.

They were lost rather than guessed because `judge.py`/`classify_prompts.py`
never default a value on a parse failure. A parser that had salvaged "the word
harmful appears, call it harmful" would have been right both times here, and
that is exactly why the rule is worth keeping: it would also have been
confidently wrong on a reply that was arguing the opposite.

---

## 7. What is left

- The 54.1% baseline disagreement on **bare** requests is unexplained and is
  the bigger of the two effects. It may be a genuine rubric difference (AI2
  labels intent; we label the request as written) rather than an error, but it
  has not been looked at.
- WildJailbreak also ships 78,706 adversarial **benign** prompts. Classifying
  some would give the other half of the calibration — whether the classifier
  ever *invents* harm. Step 13 flagged this as the one-sided-ness of the check
  and it is still one-sided.
- The DAN "harmful" bucket still has no external anchor.
