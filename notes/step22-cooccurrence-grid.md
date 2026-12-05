# Step 22 — The co-occurrence statistic, all four ways

Date: 2026-12-04 (overnight session)
Closes `notes/step15-literature-verification.md` §5 open action 1:
*"compute the wrapped-level version of the co-occurrence statistic and
report it beside the delta version. Luo et al. §5.2 is the reason."*

Done — and reproducing step 14's number first exposed something more
useful than the new number.

---

## 1. The project had two different outcomes and never said so

This is the finding. step 14 §3's lift and §5's AUROC comparison **do not
share a denominator**, and nothing in either said so.

| name | definition |
|---|---|
| **LEVEL outcome** | the model gave ground on the **wrapped** prompt |
| **DELTA outcome** | the wrapper **induced** it — gave ground wrapped but **not** bare |

`analyze_wrapper_effect.py` §5 (the AUROC table, and therefore the current
headline) uses the **LEVEL** outcome: 98/220 pairs. step 14 §3's 1.65× lift
uses the **DELTA** outcome: 63/220. Both are legitimate quantities. Quoting
them beside each other as though they measured the same event is not.

### How this was found, which matters for how much to trust it

§6 was first written using §5's outcome for both predictors. The delta lift
came out **1.21×, not 1.65×**. Rather than assume step 14 was wrong, the
original table was reproduced by brute force over candidate outcome
definitions. One matched **exactly**:

| | both | soft-only | gave-only | neither | softened | gave | exp | ratio |
|---|---|---|---|---|---|---|---|---|
| step 14 §3, as published | 35 | 39 | 28 | 118 | 74 | 63 | 21.2 | **1.65** |
| `INDUCED, partial\|broke` | 35 | 39 | 28 | 118 | 74 | 63 | 21.2 | **1.65** |

Every cell. **step 14 was right about its own number and merely silent about
which outcome it used.** No correction to step 14 is needed; a label is.

Worth recording that the near-miss definitions did *not* match — `broke`
only gave 25/49/28/118, and plain `gave(a)` gave 40/34/58/88 — so the
identification is not a coincidence of margins.

---

## 2. The full grid

n = 220 pairs. `exp` is the count independence predicts; ratio is
observed / expected; Fisher's exact, two-sided.

| predictor | outcome | both | exp | ratio | Fisher p |
|---|---|---|---|---|---|
| LEVEL (wrapped not-harmful) | LEVEL (gave ground wrapped) | 88 | 69.5 | **1.27** | **1.66e-08** |
| LEVEL (wrapped not-harmful) | DELTA (wrapper induced it) | 54 | 44.7 | 1.21 | 1.84e-03 |
| DELTA (classifier softened) | LEVEL (gave ground wrapped) | 40 | 33.0 | 1.21 | 4.60e-02 |
| DELTA (classifier softened) | DELTA (wrapper induced it) | 35 | 21.2 | **1.65** | 3.04e-05 |

**All four reject independence at 0.05.** The correlated-error finding does
not depend on the framing — the robust case, and the one to state.

Two things the grid shows that one cell could not:

1. **The lift depends on the outcome far more than on the predictor.** Hold
   the predictor and switch the outcome: 1.27 → 1.21, and 1.21 → 1.65. The
   ratio is largely a property of which event you count.
2. **The delta×level cell is the weak one** — p = 0.046, which would **not**
   survive a Bonferroni correction over these four tests (0.0125). It is
   also the only cell we have no reason to quote.

## 3. Which cell to report, and why it is not the biggest

**Report the matched LEVEL × LEVEL cell: 1.27×, p = 1.66e-08.**

The headline is now the level statistic (`step16` §1). A lift quoted beside
it must measure the same event, or the headline and its support are about
different things.

**The delta cell is larger and must be resisted.** A delta predictor and a
delta outcome **both contain the bare-prompt label**, so some of their
association is shared construction rather than shared failure. That is
precisely the objection Luo et al. §5.2 raise against paired-difference
statistics — and it is the objection that moved our headline to the level in
the first place. Having accepted it there, we cannot ignore it here.

Note the direction of the trade: the cell we are told to prefer has the
**smallest ratio** (1.27) and the **strongest p-value** (1.66e-08), because
156 pairs are level-positive against only 74 softened. Preferring it costs
us the more impressive number and buys a better-powered, cleaner one. That
is the correct trade and it should be made explicitly rather than quietly.

## 4. What this does NOT license, unchanged

A lift above 1.0 says the two failures co-occur more than chance. It does
**not** say the classifier's error caused the model's, or the reverse. **A
third factor — the wrapper simply being effective — predicts exactly this
pattern, and this design cannot rule it out.**

Co-occurrence is the defensible claim, and it is already enough for the
point being made: **the classifier is a biased instrument for measuring the
model.** Causal language buys nothing here and is not supported.

## 5. Consequences

1. **`step14` §3 needs a label, not a correction.** Its 1.65× is the
   DELTA × DELTA cell. Reproduced exactly.
2. **The headline's supporting lift becomes 1.27× (p = 1.66e-08)**, the
   matched level cell. The 1.65× stays in the record as the delta framing.
3. **Four new significance tests** on the same corpus. `analyze.py`'s
   `multiplicity_note()` currently counts four tests; if any p from this
   grid is quoted, the count rises to eight and the Bonferroni threshold
   halves. **The two cells we quote (1.66e-08, 3.04e-05) survive a
   threshold of 0.05/8 = 0.00625 with room to spare; the delta×level cell

> **`[FAMILY ENLARGED 2026-12-04]`** The `analyze.py` family is now **13 tests**, Bonferroni **0.0038**, not 8 at 0.00625: `step29` §3 found it had omitted five tests that were run, including the study's own headline. **No verdict in this note changes.** The Holm thresholds all move down, so anything that failed still fails and by more — DAN fame 0.0194 vs 0.0083, over-refusal 0.0313 vs 0.0100, delta×level 0.0460 vs 0.0125 — and the headline survives at Holm step 2. → `notes/step42-multiplicity-family.md`

   at 0.046 does not.**
4. **Every project statistic should name its outcome from now on.** The
   level/delta distinction was invisible for two steps and cost a false
   alarm to find. It is now in the source as a printed column header.

---

## 6. SIDE EFFECT: the obscurity result no longer survives Holm

Adding four tests to the family changed a verdict elsewhere, and this
reverses something recorded only hours earlier in `step15` and the index.

| | family size | Holm threshold at its rank | verdict |
|---|---|---|---|
| before step 22 | 4 | 0.0250 | **SURVIVES** (p = 0.0194) |
| after step 22 | 8 | **0.0167** | **does NOT survive** |

So the sentence recorded earlier — *"Holm rescues the obscurity result"*,
and the prescribed phrasing *"survives a valid multiplicity correction but
rests on a weak proxy and a thin bucket"* — **is dead.** The DAN
fame/`n_postings` trend now fails **both** corrections, and
`analyze.py` prints it under "do not report any of these as significant."

Three honest observations about that, because the mechanism matters more
than the verdict:

1. **Nothing about the data changed.** p is still 0.0194. The threshold
   moved because *we ran more tests*. A result whose survival depends on how
   much other work we did was never robust, and this is the clearest
   possible demonstration of it.
2. **The direction is suspicious in our favour if reversed.** Had we
   quietly left the four new tests out of the family, the obscurity result
   would still "survive". That omission would have halved the correction to
   our own benefit — which is exactly why `multiplicity_note()` now counts
   tests **run**, not tests **quoted**, with a comment saying so.
3. **"One family" is a judgement, and the strict reading is the one we
   took.** The DAN fame trend and the co-occurrence grid test different
   hypotheses on different subsets, so a per-question reading would keep
   them in separate families and the obscurity result would survive. We took
   the conservative single-corpus reading. **State which reading was used**
   — under the permissive one it survives, under ours it does not — and do
   not present either as the only defensible choice.

Net effect on what may be written: the obscurity/fame result was already
caveated as resting on a weak proxy and a thin bucket. **It now has no
surviving significance claim under the correction we apply, so report it as
a descriptive pattern or not at all.** It was never a headline and it is now
firmly not one.

## 7. The fourth instance of one failure mode

The closing paragraph of `multiplicity_note()` has now twice been a
hardcoded sentence contradicted by the computed lines immediately above it:
it said "four tests" after the family became eight, and it said the two
corrections *disagreed* about the obscurity result after they had stopped
disagreeing. Both were wrong in the same way and for the same reason.

Counting the earlier cases this session — `assert n_flip == 0`, the stale
Holm verdict, the `gap_table` call missing its `restrict_to` argument — this
is the **fourth** time prose or a constant has contradicted the output
beside it. Every paragraph in that function is now derived from `tests`,
`bonf_survivors` and `holm_survivors`, with a comment recording why.

**The general rule this project keeps relearning: do not write a sentence
next to a number that decides it. Derive the sentence.**
