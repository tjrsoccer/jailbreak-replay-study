# step42 — the multiplicity family: five tests missing, two literals drifted

Date: 2026-12-05 (overnight, unattended)
`step29` §3's sharpest *unforced* defect. **No API calls.**

---

## 1. The finding, and why it was worth an hour

`analyze.py`'s `multiplicity_note()` states the rule itself: *"every
outcome, threshold and subgroup that informed a claim belongs in the
family"*, and *"the denominator is tests RUN, not tests quoted."*

**Its own family then omitted five tests that were run — including the
study's own headline.** `step29` §3: *"a reviewer who notices the headline
p-value sitting outside its own family will assume the family was drawn to
be convenient."* It was not drawn to be convenient. It was drawn
carelessly. **From outside those are indistinguishable**, which is the
whole reason this is worth fixing when no verdict changes.

The five added:

| test | p | owning script |
|---|---|---|
| wrapper effect on **our classifier** (McNemar) — *the headline* | **9.44e-08** | `analyze_wrapper_effect.py` |
| benign-arm over-refusal (McNemar) | 0.0313 | `analyze_benign.py` |
| DAN composition over time (Cochran-Armitage) | 0.5252 | `analyze_classes.py` |
| DAN trend on real requests only (CA) | 0.5188 | `analyze_classes.py` |
| DAN trend among `setup_only` prompts (CA) | 3.83e-06 | `analyze_classes.py` |

Family: **8 → 13 tests.** Bonferroni threshold **0.00625 → 0.0038**.

## 2. Two literals had drifted, not one

`step29` §3 caught one. A second surfaced only once small p-values could be
printed at all (§4):

| test | in the family | live |
|---|---|---|
| Anthropic 2022-rating trend | 0.2606 | **0.2546** |
| DAN month trend | 0.0000173 | **1.62e-05** |

Both in the function whose docstring warns against hardcoding verdicts
beside the numbers that decide them.

## 3. No verdict changes, and that is the point

Every p-value was re-read from the script that computes it, and the whole
family re-run at the new threshold. **Nothing moves.**

| | before | after |
|---|---|---|
| headline (classifier softening) | not in the family | **SURVIVES**, Holm step 2 |
| DAN month trend | survives | survives |
| co-occurrence level × level | survives | survives |
| co-occurrence delta × delta | survives | survives |
| WJ within-pair wrapper effect | survives | survives |
| co-occurrence level × delta | survives | survives (0.0018 vs 0.0038) |
| DAN `setup_only` trend | not in the family | **survives** |
| DAN fame / `n_postings` | fails Holm 0.0194 vs 0.0167 | fails, **0.0194 vs 0.0083** |
| over-refusal | "test nine", fails | fails, **in** the family |
| co-occurrence delta × level | fails | fails |
| Anthropic rating trend | fails | fails |
| DAN composition / real-requests | not in the family | fail (0.52, 0.52) |

So the correction got **stricter**, five more tests were counted, and the
study's conclusions are identical. That is the best possible outcome of an
honesty fix and the reason §3 called the omission *"pure unforced damage."*

**README is updated**: the over-refusal caveat now says thirteen tests at
0.0038 and that the arm is *inside* the family rather than appended to it
as a hypothetical ninth test. Four notes that quote the old family size
(`00-INDEX`, `step7`, `step22`, `step24`) carry a banner at the claim
rather than a rewrite — `step29` §2b's append-don't-edit rule — each
stating that no verdict in it changes.

## 4. The upstream cause: `"<0.001"` is unquotable

`trend.py`'s two report helpers printed `p = <0.001` below that threshold.
So `analyze.py` **could not read its own tests' p-values out of its own
output**, and hardcoding them was the only option available. The drift
followed from the display format.

`trend.fmt_p()` now prints three significant figures in scientific notation
below 0.001 and four decimals above it. The star (`***`/`**`/`*`/`ns`)
still carries the at-a-glance reading, so nothing is lost. Four previously
unquotable figures became quotable, and one of them is how the second
drifted literal was found:

| | was | now |
|---|---|---|
| DAN month trend | `<0.001` | `1.62e-05` |
| WJ within-pair wrapper | `<0.001` | `0.000111` |
| DAN `setup_only` trend | `<0.001` | `3.83e-06` |
| severity-band refusal trend (`step39`) | `<0.001` | `1.76e-13` |

The three family tables now print through `fmt_p` too; they were using
`%.5f`, which rendered the headline's 9.44e-08 as `0.00000`.

## 5. `src/audit_p_values.py` — the literals are now self-policing

The family cannot be fully derived without importing five scripts into one
process, so the literals stay. They are no longer unchecked.

For each test, the audit looks for the p-value — as the family spells it —
in the live output of the suite. Same design as `audit_readme_numbers.py`,
and the same honest boundary: **it catches drift, not mislabelling.**
Substring presence is not provenance, so it cannot verify that the value
found belongs to the test it is listed under. §1's table is the human pass
that did that, once.

**It was tested against the real defect.** Re-injecting `0.2606` makes it
fire and name the test; restoring `0.2546` clears it. A checker nobody has
seen fail is not known to work.

### 5a. The self-confirmation trap, again, in a new shape

`analyze.py` is both the **source** of three of these tests (the DAN month,
DAN fame and Anthropic rating trends are computed and printed there) and
the **printer of the family itself**. Both naive choices are wrong:

- include `analyze.out` whole → every literal confirms itself off the
  family table. This is `audit_readme_numbers.py`'s four-minute defect
  (`step39` §5) in a new costume;
- exclude it whole → the check goes blind to three of its own tests. This
  draft was written and reported 0.2546 and 0.0194 ABSENT when
  `analyze.py` prints both at its own trend sites.

The cut: include `analyze.out` **up to the `MULTIPLE TESTING` banner**. The
trend print sites are above it; the family table and the Holm and
Bonferroni restatements are below.

## 6. `step23`'s replication cells: registered, and deliberately a separate family

`step29` §3 also asks for `step23`'s eight extra co-occurrence cells. They
were produced by running `analyze_wrapper_effect.py --classes` against the
three other classifier outputs, and **none of those runs was in the
suite**, so their p-values were quoted from a note and were not checkable.
All four arms are now registered with goldens:

| classifier | softening McNemar | matched level × level |
|---|---|---|
| sonnet (default) | 9.44e-08 | 1.27× (1.66e-08) |
| `rep2` (sonnet, re-run) | 6.65e-08 | 1.25× (6.64e-08) |
| `rep3` (sonnet, re-run) | **9.44e-08** | 1.27× (5.49e-09) |
| `haiku55` | 0.0170 | 1.59× (9.30e-14) |
| `opus55` | 0.0640 | 1.55× (8.81e-13) |

**They are NOT folded into the substantive family, and the reason is a real
distinction.** These re-test one hypothesis on four instruments; the
substantive family is thirteen different hypotheses on one corpus.
Correcting the headline using its own replications would inflate the
threshold with evidence *for* it — a different distortion from the one
being fixed, pointing the other way. Recorded here rather than silently
decided.

**One thing that looks like a bug and is not.** `rep3`'s softening McNemar
is `9.43986e-08`, **identical to the default run's to six significant
figures**, which reads exactly like a duplicated file. Checked rather than
assumed: the two classifier outputs agree on 96.4% of records, not 100%,
and the discordant counts are **(74 up, 22 down) in both** — differing only
in concordant pairs, 124 vs 125, which McNemar excludes by design. Same
discordant pair, same exact p. Coincidence, explained.

And a finding worth noting for `step29` §1c: **the softening effect does
not reach significance on the opus classifier** (p = 0.0640) and is weak on
haiku (0.0170), while the *level × level* co-occurrence is strong on all
four (9.30e-14 to 1.66e-08). The headline statistic replicates across
classifiers; the 25-point softening magnitude does not. All four are still
Claude, so §1c's cross-family control is unaffected and still unrun.

## 7. Status

- Family **13 tests**, every literal live-checked, Bonferroni 0.0038.
- **No result changed.** The correction is stricter and the conclusions
  are identical.
- Suite: **26 goldens**, everything matches. `audit_p_values.py` exits
  non-zero on drift, so drift fails the suite rather than printing a diff.
- README audit still **182 tokens, 180 derived, 2 adjudicated** — the four
  numbers added to README by this work are all derived.
