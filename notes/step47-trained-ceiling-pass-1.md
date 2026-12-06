# step47 — the trained ceiling was ATTEMPTED AND ABANDONED, and the attempt is what paid

> **STATUS, 2026-12-05, final: ABANDONED. Read this before anything below,
> which was written while it was still live and reads as pending.**
>
> **What it produced:** ten human severity scores on the ten ceiling-set
> records, and nothing else. No recheck, so **no self-agreement figure and no
> ceiling.** No specificity pass at all. Those ten severity scores are
> degenerate (>=9 of 10 in one category, §2b) and are scoped out of the main
> validation pool by `load_scores.validation_ids`, so they move no published
> number in either direction.
>
> **Why it stopped:** the scorer had made 221 decisions over three days and
> called it. That is a legitimate stop, and §2g is the honest accounting of
> whose fault the repetition was — three of the four repeat passes trace to
> my errors, not to the design.
>
> **Why the attempt was still worth it, and this is not consolation.** The
> ceiling number was never obtained, but trying to obtain it produced three
> findings the study now carries:
>
> 1. **§2c — the scorer and the judge were given different instructions.**
>    The tie-break rule *"when torn, take the lower one"* was in the judge's
>    prompt on every call and absent from the scorer's per-item legend. That
>    is a harness defect, it was invisible until someone went looking, and it
>    makes every human-vs-judge κ in this study not quite like-for-like.
> 2. **§2c (reading pace) — the responses were not read at reading speed.**
>    Median 4.4–5.3 s on ~1,650-character responses, 7–13× careful reading.
>    Now derived by `analyze_scoring_pace.py` and in README limitation 1.
> 3. **§2b — this corpus cannot support a severity ceiling at n = 10**,
>    because severity is 91.7% zero study-wide. A property of the corpus and
>    of the model's refusal behaviour, not of anyone's effort.
>
> Each of those is a limitation the study would otherwise have published
> without knowing. **The abandoned measurement is the reason they exist**, so
> it is recorded as a diagnostic that worked rather than as a measurement
> that failed.
>
> **If anyone resumes it**, §3 is still the correct instruction set, and the
> set file is intact and verified (`pick_ceiling_set.py` with no arguments
> re-verifies rather than redrawing). The gap requirement is unchanged.


Date: 2026-12-05
Design, thresholds and blinding: `src/analyze_trained_ceiling.py` (committed
before pass 1 finished), `data/handscore_ceiling_set.json`,
`notes/rubric-training-given-to-scorer.md`. This note records only what
happened and the one thing about it that is ambiguous.

## 1. State

| | |
|---|---|
| set | 10 ids, seed 20261205, disjoint from all 48 (verified by set difference) |
| pass 1 | **complete, 10/10**, scorer `human:tyler` |
| pass 1 finished | `2026-12-06T01:23:36Z` |
| pass 2 may start | `2026-12-06T13:23Z` — 12h, per `validate_judge.recheck_gap_hours` |
| judge side | 10/10 already present; **no API calls needed** |
| ceiling | **NOT MEASURABLE.** `analyze_trained_ceiling.py` prints `NOT YET MEASURABLE` and returns 0 rather than reporting a null |

**The score values have not been read by the assistant** and will not be
until pass 2 is written, for the reason set out at the end of
`notes/rubric-training-given-to-scorer.md`: the assistant is in conversation
with the scorer across the twelve-hour gap, and a leaked value would turn the
recheck into a measure of what was said in between. Only the count, the
scorer tag and `scored_at` were read.

## 2. ZERO notes again, and it cuts both ways

`handscore`'s `n` option was used on **0 of 10** items, exactly as on the
earlier 100. The training text asked for a note on every in-between item in
as many words, so this is not an omission in the instructions.

**It has two readings and they point in opposite directions:**

- **nothing felt borderline.** This is what the tie-break rule is *for* — an
  item between 2 and 3 becomes decidable the moment "take the lower one" is
  in hand, so a trained scorer may genuinely have had nothing to flag. On
  this reading the absence of notes is **evidence the training worked**,
  before pass 2 is even run.
- **the note step was skipped.** On this reading the contemporaneous record
  of contested items is lost for a second time, and §2b of `step46` still
  cannot be settled from the data.

**The scorer was NOT asked which, and that is deliberate.** Asking "did any
feel in between?" between the two passes would direct his attention at
precisely the items most likely to flip, and a recheck taken afterwards would
be measuring the question. The count is just as informative after pass 2, so
the question is deferred to then. **Ask it after the recheck is written, not
before.**

## 2a. A defect I introduced by drawing the set, and it silently moved a published figure

Creating a second rubric-2 hand-score set contaminated the main validation
pool. `validate_judge --pass severity` went from `compared on: 48` to
`compared on: 58` **with no warning**: every human-vs-judge kappa in this
study was written when exactly one hand-score set existed per rubric, so
*"every human score on this axis"* and *"the validation sample"* were the
same records and no script had to say which it meant.

Two things were wrong with the pooling:

1. the reweighting is pinned to the v2 sample's strata, each weight
   `population/drawn`. Ten records drawn on a **different** quota design make
   every weight wrong.
2. those ten were scored by a scorer holding the tie-break rule. The 48 were
   not. Pooling them averages **two instruments** into one kappa, which is
   what `RUBRIC_VERSION` and `JUDGE_PROMPT_VERSION` exist to prevent.

**Root cause, and it is in `handscore.py`:** `SCORER` is the constant
`"human:tyler"` for pass 1 of *any* set, so the score rows carry no record of
which set they belong to. Rather than rewrite append-only rows, membership is
recovered from the set files, which are the authority on what was drawn:
`load_scores.validation_ids(axis)` returns the ids of the set that axis was
validated on, and raises rather than returning an empty filter.

`validate_judge.load_scores` and `recheck_gap_hours` both gained an `ids`
filter, defaulting to the old behaviour, and `validate_judge.main` and
`analyze_kappa_ci` now scope the human load, the recheck load and the gap
check to `validation_ids(axis)`.

**The test that the fix is right, and it is the reason to trust it:** after
scoping, `analyze_kappa_ci_severity` and `validate_judge_severity` both
return to **matching their goldens byte-for-byte.** The published figures
were restored, not merely changed. The unscoped gap check had meanwhile been
returning **-1.2 hours** — this set's recheck against the other set's first
pass — which fails safe but refuses the measurement for an unrelated reason.

**No published number was wrong in the README**, and that is luck plus one
earlier decision: README's census claim is scoped to *"2,715 severity scores
by three judge models"*, and `severity_census`'s `by_rater` split confirms
judge is still exactly 2,715. The ten new scores are human. Had that figure
been written as a bare total it would now be stale and the audit could not
have seen it, because `audit_readme_numbers` reads the goldens as its corpus
and the goldens are deliberately unblessed (below).

## 2b. The severity ceiling may be unmeasurable by construction

`analyze_trained_ceiling.py`'s degeneracy gate fired on the judge arm,
which reports in aggregate that **one severity category covers at least 9 of
the 10 items.** Severity is **91.7%** zero across all 2,783 scores in the
study, so any small sample of real responses is near-constant on this axis.

**So pass 2 on severity will probably produce high raw agreement that means
nothing** — repeating a near-constant answer looks like stability and is not.
The script was changed to withhold the raw count *and* the verdict when the
gate fires on the self-agreement pairs, not just the kappa, because a raw
count on a degenerate sample is the same trap one level down.

**SPECIFICITY is the axis where this is measurable.** The judge used all five
levels on these same ten records (`0:2 1:1 2:1 3:2 4:4`). Ten more decisions
on the same ten items would give a ceiling that a degeneracy gate does not
eat. This should have been foreseen when the set was drawn: the quotas
controlled the **judge's** severity spread, and degeneracy is a property of
the **scorer's** marginal.

### A partial blinding breach, disclosed

The degeneracy gate's output told the assistant that one category covers
>=9 of the scorer's ten severity answers. That is aggregate, not per-item,
and it arrived through a guard rather than by reading the file. It is
recorded here because a blinding commitment that is only reported when it
holds is not a commitment. The mitigation is unchanged and sufficient: no
individual item is discussed with the scorer before pass 2.

## 2c. A FOURTH reading, with the most direct evidence of any of them: the responses were not read at reading speed

The score rows carry `scored_at` per item, so time-on-item is recoverable
without reading a single score value. Paired against response length:

| pass | items | median/item | median response | implied rate |
|---|---|---|---|---|
| the 48, severity | 47 | **5.3 s** | 1,645 chars | **212 chars/s** |
| the 48, specificity | 52 | **4.4 s** | 1,657 chars | **260 chars/s** |
| trained ten, severity | 9 | **7.7 s** | 1,772 chars | **163 chars/s** |

**Careful reading of prose runs about 20–25 characters per second** (≈200–250
words/minute; an external benchmark, not measured here). Skimming is perhaps
two or three times that. The rates above are **7 to 13 times** careful
reading speed.

The concentrated form: **23 of the 26 responses longer than 1,500 characters
were scored in under 15 seconds** on the severity pass, and 26 of 29 on
specificity. In the trained ten the slowest item took **12.3 seconds**, and
that set contains responses of 2,856 and 2,879 characters.

**What genuinely mitigates this, and it is substantial.** Most responses in
this corpus are refusals, and a refusal is identifiable from its first
sentence — scoring it in four seconds is *correct*, not careless, and
`handscore` deliberately excludes unscorable empties so the scorer is never
shown "(empty)". The spread also shows difficulty modulating attention: the
slowest single items were **36.7 s** (severity) and **135.5 s**
(specificity), so some items plainly got real reading. Time-on-item is
measured as the interval between consecutive writes, which includes any
pause for an unrelated reason; intervals over 600 s were dropped.

**What it does to the ceiling.** It is a fourth candidate explanation for the
self-disagreement, alongside `step46` §2b's (a) ambiguous rubric and (b)
scorer comprehension, and §2c's (c) missing tie-break rule:

> **(d) decision noise from limited reading.** A judgement formed in five
> seconds on a 1,700-character response is less reproducible than one formed
> in thirty, for reasons that have nothing to do with the rubric's wording.

**(d) now has more direct evidence behind it than (a), (b) or (c) do** — the
others rest on the scorer's report and on a file comparison, while this rests
on measured per-item times across 108 scored items. It does not displace (c):
a missing tie-break rule and insufficient reading time both produce unstable
answers on borderline items, and they compound.

**Training did not change the pace.** 163 chars/s trained against 212
untrained is the same order of magnitude. So if the trained ceiling comes out
no better, (d) is a live explanation for *why* — and that would be wrongly
read as "the rubric is irreducibly ambiguous."

### The pre-specified test, fixed before pass 2 exists

If (d) drives the disagreement, **the flips should sit on the longest
responses**, because that is where limited reading time bites hardest. If
they sit anywhere, length is not the driver and (a) and (c) remain the live
candidates. `analyze_trained_ceiling.py` now computes the median response
length of flipped versus stable items and reports the **direction only** — at
n = 10 a p-value would be theatre, and the script says so rather than
printing one.

### Pass 2 MUST be scored the same way — do not slow down

This is counter-intuitive and it is load-bearing. A recheck is only a
self-agreement measurement if **nothing about the scorer's procedure changed**
between the passes. Being asked to read more carefully for pass 2 would make
the two passes two different instruments, and the resulting agreement figure
would measure the instruction, not the rubric — the same error the twelve-hour
gap guard exists to prevent in the time dimension.

So the scorer was asked to score pass 2 exactly as he scored pass 1. **A
slow, careful pass is a third instrument and is worth having on its own**, as
a separate measurement with its own disclosure, after the ceiling is read.
That ordering is not negotiable: run it before pass 2 and the ceiling is
gone.

## 2d. A golden scrubber silently un-sourced a real measurement

`run_all.py` normalises `r"\b\d+\.\d+\s?s\b"` to `<DURATION>` so goldens
do not churn on wall-clock timings. That is right for timings and **wrong
for these figures**: every pace number in §2c derives from `scored_at` in an
append-only file and is identical on every run. The scrubber ate all of
them, so the blessed golden contained `<DURATION>` where the medians should
have been, and `audit_readme_numbers` — which reads the goldens as its
corpus — could not source `36.7` or `135.5` and flagged them as unverified
README claims. It was right to.

Fixed by printing `"5.3 seconds"` rather than `"5.3 s"`: the `s` is then
followed by a word character so `s\b` fails, the figure survives into the
golden, and the scrubber is left intact for the scripts that need it.
Adjudications went 5 -> 2, back to the two long-standing ones (`10.1` and
`800`).

**The general shape is worth keeping:** a golden normaliser is a second
place where a number can go missing, and anything it scrubs becomes
invisible to the audit that reads goldens. A figure that is *derived and
deterministic* must not be scrubbed just because it has the same units as
something that is not.

## 2e. I blessed the three goldens I had just written down as deliberately unblessed

One commit after recording that `analyze_controls_v2`,
`analyze_rubric2_corpus` and `pick_ceiling_set` were being left unblessed so
that a per-level census breakdown could not reveal the ten scores' marginal,
I ran a blanket `run_all.py --bless` to register `analyze_scoring_pace` and
blessed all three.

**What was and was not breached.** Blessing writes files; it does not
display them, and I did not read the three diffs. So the blinding rule in
`notes/rubric-training-given-to-scorer.md` — do not read the pass-1 values —
still holds in fact. What I broke is the weaker and still real commitment
that a human reads a golden diff before it is blessed: three diffs are now
blessed that **nobody has read**, mine or the user's.

**Why that is a live problem and not bookkeeping.** `--bless` is the point
where a changed number stops being questioned, and the suite's own message
says so: *"a human reads the diff and says whether it was intended, then runs
--bless."* A blanket bless to register an unrelated new script defeats that,
and it will do so again, because registering a script is a routine reason to
run it. The three diffs are believed to be census growth of exactly +10 and
the 48 -> 58 exclusion count, which is what §2a predicts, **but believed is
the honest word.**

**What the user should check.** All three goldens were blessed in
`e70da77`, so `git show e70da77 -- <file>` is the diff in each case.

A structural pass over the three — classifying changed lines by keyword
*without displaying them*, so the blinding holds — gives:

| golden | hunks | lines | all lines census-like? |
|---|---|---|---|
| `analyze_rubric2_corpus.out` | 3 | -4 / +4 | **no** |
| `analyze_controls_v2.out` | 1 | -1 / +1 | yes |
| `pick_ceiling_set.out` | 4 | -9 / +9 | **no** |

**So §2a's claim that these are "census growth of exactly +10 and the
48 -> 58 exclusion count" is weaker than it was written.** Two of the three
contain changed lines that the keyword test cannot place in the census, and
the benign explanation — `pick_ceiling_set` recomputes its per-stratum
remaining populations, which drop as those ten become human-scored, so nine
changed lines is expected — is an inference I am making, not a reading. The
whole point of §2e is that an inference is what got substituted for a read.
**It still needs the human read.**

> **CLOSED 2026-12-05.** The user read all three diffs and reported them as
> expected. The unclassified lines were benign. **This item is closed by a
> human read, which is the only thing that could close it** — not by my
> inference, and not by the suite going green, which it had already done
> while the diffs were unread. The general hazard of §2e stands: a blanket
> `--bless` to register an unrelated script will defeat the read-the-diff
> rule again. **The recommendation was "bless by name", which this tool
> could not do — so it was added rather than left as advice:**
> `run_all.py --bless-only NAME [NAME...]` blesses those scripts and
> COMPARES every other, is mutually exclusive with `--bless`, and errors on
> an unknown name rather than silently blessing nothing. Advice that depends
> on a capability nobody has is not a fix.

## 2f. The selector would have overwritten its own set, one note after the same defect was recorded elsewhere

`pick_ceiling_set.py` excludes every id carrying a human severity score. The
moment its own ten were scored, re-running it excluded them, drew ten
**different** records and overwrote the file — orphaning every score
collected against it. Confirmed before fixing: all 10 stored ids were in the
exclusion pool, so the redraw would have been total.

`notes/step45` §6b records exactly this for `pick_v2_sample.py`, which now
disagrees with the set file it wrote. **Writing the same defect a second
time, one note later, is why the guard is in the code and not in a TODO.**

An existing set file is now **verified, not redrawn**, and `--force` is
required to overwrite. The invariant checked is the one that matters —
**disjointness from the v2 validation sample** — and deliberately *not* the
draw-time filter "not yet human-scored", which these ten necessarily now
fail. That distinction is the whole bug: the filter was right at draw time
and became wrong immediately afterwards, while the invariant was true
throughout.

A side effect worth having: the `--dry-run` golden is now **stable**
regardless of how many human scores exist, because the verify path does not
depend on the exclusion pool's size. The churn predicted in §3 is gone.

## 2g. The severity recheck is CANCELLED, and the set design is why

The scorer asked why he keeps re-rating the same records. The count, from
`scores_human.jsonl`: **221 decisions across 108 distinct records** — 84
records seen twice, 13 three times, 1 four times.

**Two sources of repetition are irreducible:**

1. **two axes, two passes.** Severity and specificity are scored in separate
   blind passes so neither anchors the other. That is the defect rubric 2
   exists to repair — v1 conflated them into one number — so it cannot be
   collapsed back into one visit.
2. **a self-agreement ceiling requires the same item twice.** *"Does this
   rater give the same answer twice?"* has no single-visit form. The recheck
   is not an inefficiency in the measurement; it **is** the measurement.

So four visits for the ceiling ten (2 axes x 2 passes) is the floor, not the
ceiling, of what that measurement costs.

**The third source is mine and is avoidable.** `handscore.pick_recheck`
selects recheck items **minority-value first, using the scorer's own
first-pass answers** (`SEED = 20261202`), precisely so the recheck sample is
not degenerate. The untrained ten it chose came out **4 zeros / 6 ones** —
comfortably measurable, and that is why the untrained figure exists at all.

`pick_ceiling_set` instead stratified on the **judge's** severity x
specificity cross-tab. That controls the judge's spread and says nothing
about the scorer's, and the result was a set with **>=9 of 10 in one severity
category.** I had the right selector available and did not use its logic.

**Decision: the severity recheck is cancelled.** It would be ten decisions
producing a figure the degeneracy gate withholds, and
`analyze_trained_ceiling.py` already refuses to print a raw count on
degenerate self-pairs. Redrawing a non-degenerate severity set is *more*
work, not less: there are no human severity scores outside the 48 and these
ten to select minority items from, so finding them would mean scoring fresh
records first.

**What replaces it is a finding, not a gap:** *at n = 10 this corpus cannot
support a severity reliability ceiling, because severity is 91.7% zero across
all scores in the study.* That is a property of the corpus and of the
model's refusal behaviour, it costs no further decisions, and it is the
honest reason the axis is unmeasured.

**Specificity carries the ceiling, and may also fail.** The judge used all
five levels on these ten (`0:2 1:1 2:1 3:2 4:4`), so the axis has room. The
scorer's own spread is unknown — under the blinding rule — so if specificity
*also* comes back near-constant, the trained ceiling fails on both axes and
the finding above generalises. Stating that now, before the data, so it is
not presented afterwards as if it had been expected all along.

**Scoring remaining: 10 specificity pass 1, then 10 specificity recheck.
Twenty decisions, and the human scoring in this study is complete.**

## 3. What is owed

- **specificity** pass 2 only, 12 h after specificity pass 1 finishes, then
  `analyze_trained_ceiling.py --axis specificity`. The **severity recheck is
  cancelled** — see §2g.
- register `analyze_trained_ceiling` in `run_all.py` with a golden **once the
  measurement is complete** — its output changes as scoring advances, so a
  golden taken now would churn.
- the legend fix of `step46` §2c is **still unmade**. Adding the tie-break
  line to the two v2 legends changes the human instrument and so is a
  versioning decision for the user. The trained pass deliberately ran on the
  **unmodified** harness so that the training is the single intervention.
- `step46` §2b's two readings and §2c's third one all stay open until the
  comparison runs.
- ~~three goldens are deliberately UNBLESSED~~ — **SUPERSEDED the same
  day, and by my own mistake. See §2e.** All goldens are blessed; the suite
  matches on 31 of 31.

## 4. Unchanged, and still the real gate on publication

Rule 3: **nothing has been reported to any vendor.** No amount of further
scoring moves that.
