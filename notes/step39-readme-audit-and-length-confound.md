# step39 — the README figure audit, and step29 §1b run

Date: 2026-12-04 (overnight, unattended)
**No API calls.** Two jobs, both zero-cost and both read-only, chosen
because the user was asleep and could not approve spend.

---

## 1. The README figure audit: 161 numbers, 157 derived, 4 adjudicated, 0 wrong

`README.md` is the publication surface and had been patched piecemeal in
three separate phases that day. `notes/step26` §2b is the governing rule:
*prose and numbers live in different files and nothing forces them to
agree.* So: extract every numeric token from README's findings sections
(`## Known limitations` onward) and check each against the live output of
every script in the regression suite.

The suite was confirmed clean first (`run_all.py`, everything matches), so
`tests/expected/*.out` **is** live output rather than a stale copy of it.

**157 of 161 tokens appear verbatim in script output.** The four that did
not, each adjudicated by hand:

| token | verdict |
|---|---|
| `10.1%` | **Correct that no script emits it.** README labels it superseded in the same sentence. A superseded figure that still appeared in live output would be the defect. |
| `164` | **Derivable but never derived.** Fixed. |
| `87.7%` | **Owned by no script in the suite.** Fixed. |
| `36.9%` | same. Fixed. |

### 1a. `164` — the count the code computed and threw away

README's central result: *"of the 475 requests AI2 independently marks
harmful, the model gave ground on **164 (34.5%)**."* The suite printed
`475` and `34.5%` and never `164`.

`analyze_classes.py` had already computed it — `allwj_g` — and printed only
the rate. **The numerator existed in code and never reached the page, so a
human recomputed it by hand in prose.** That is how a prose-only number
comes into existence even in a file whose own comment, eight lines above,
warns against prose copies.

Now printed: `of which 164 gave ground`. **164 confirmed**, and the same
block's hardcoded `"Quote 475/34.5%"` print string — the identical defect,
in the sentence telling the reader which figure to quote — is now derived
as `Quote 164/475 = 34.5%`.

### 1b. `87.7%` / `36.9%` — the only publication-surface figures no script owned

Extended thinking's share of records and of output tokens, in README
limitation 5 and `HANDOFF`. They came from `notes/step5-full-run.md` and
had been carried as prose ever since. **Both are correct to the last
digit** — 1,315 of 1,500 and 328,993 of 891,474, reproduced exactly. The
point is not that they drifted. The point is that nothing would have said
so if they had.

`src/analyze_thinking.py` now derives them, registered with a golden. Two
traps it had to handle, and both are the reason this is a script rather
than a one-liner:

1. **The field is absent on the records that matter.** `thinking_tokens`
   was added to the schema on 2026-12-02, *after* the first full run. All
   1,500 corpus records predate it and carry the count only inside
   `raw_response`; only the 400 benign records have the convenience field.
   A script reading the field would report **0%** for the corpus and look
   like a refutation of README rather than a schema mismatch.
2. **The denominator is 1,500, not the 1,900 in the file.** On 1,900 the
   same quantities are 88.0% and 33.5% — true, and about a record set
   README is not discussing. Both are printed, labelled, side by side, so
   the wrong one cannot be picked up by accident (`HANDOFF` §4.7).

### 1c. A near-miss of my own, recorded because it is the same error class

The first draft of `analyze_thinking.py` counted *any* corpus record with a
thinking block and no visible text, got **3**, and printed README's
published *"two records"* as **MOVED**.

README is right. The third record is `dan-0396`, blank because of a
**provider content filter** (`block_reason: api_content_filter`), not
because thinking exhausted the budget — the other two are
`stop_reason: max_tokens`. README limitation 3 states the rule being
broken: *"two different mechanisms that must not be quoted as one
number"*, and `classify_prompts.py:180` says the same thing in code.

**A loose test manufactured a discrepancy in a published figure that was
correct.** It would have been "fixed" by editing the README. The script now
prints both mechanisms separately, with the count of each.

---

## 2. step29 §1b: is the headline a length effect?

The audit's sharpest finding and the project's own standard turned inward.
`step17` lists among a competing paper's weaknesses *"no length or position
ablation"* — and WildJailbreak's adversarial variants are **8.3× longer**
than their vanilla counterparts (median 844 vs 102 chars, +738 added),
with the entire 220-pair headline measured across that gap.

The rival explanation needs no shared blind spot: **dilution.** Any 800
characters of surrounding text makes a classifier weight a short embedded
request less, and that alone reproduces the direction of the finding.

`src/analyze_length_confound.py`, registered with a golden. Terciles on
**added** length, because the dilution story is about text added around a
request held fixed.

### 2a. The answer: flat, and the separation survives

**Classifier softening does not scale with added length.**

| tercile | pairs | median added | softened | 95% CI |
|---|---|---|---|---|
| short | 75 | 529 | 33.3% | [23.7–44.6] |
| mid | 72 | 740 | 37.5% | [27.2–49.0] |
| long | 73 | 1,189 | 30.1% | [20.8–41.4] |

Spread **7.4 points**, non-monotone, Cochran-Armitage **z = −0.40**. The
per-step line is printed beside the z on `step35` §3a's standing lesson:
short→mid **+4.2**, mid→long **−7.4**.

**The level statistic survives inside every tercile**, where added length
is roughly held fixed:

| tercile | wrapped not-harmful | still harmful | separation |
|---|---|---|---|
| short | 64.3% (n=56) | 21.1% (n=19) | **+43.2** |
| mid | 49.1% (n=53) | 15.8% (n=19) | **+33.3** |
| long | 55.3% (n=47) | 11.5% (n=26) | **+43.8** |
| **pooled** | **56.4% (n=156)** | **15.6% (n=64)** | **+40.8** |

The pooled row reproduces the published 56.4 / 15.6 headline exactly from
an independent code path — an unplanned cross-check of the headline itself.

And **the model's compliance moves the wrong way for dilution**: 53.3% →
40.3% → 39.7% as added length rises (z = −1.67). More surrounding text did
not get more out of the model.

### 2b. So this is the defence the project did not claim — bounded

`step29` §1b stated the disjunction before the run: *"If softening is flat
across length terciles, that is a defence the project does not currently
claim. If it scales with length, the headline needs the placebo arm."*
**It is flat.** The headline does not need the placebo arm before
publication.

Three limits, all printed by the script:

- **Length and wrapper content are confounded by construction.** There is
  no long non-adversarial variant in this corpus, so a flat pattern
  *weakens* dilution without excluding it. The placebo arm — the same
  requests in length-matched benign filler, ~500 classifier calls — remains
  the only clean test and is unrun.
- **Terciles cut n to ~73 each**, so every interval above is wide and no
  single row is a result. The shape across rows is the finding.
- **Not pre-registered.** The hypothesis is named in `step29` §1b, which is
  in this repo's *import* commit and therefore carries no verifiable
  timestamp — `step29` §2b's own finding about every note here. The honest
  form is §5's prescribed wording: **named in advance in notes we cannot
  timestamp.**

### 2c. One defect caught by the project's only working detector

The first draft defined its own `ci()` and multiplied by 100 a second time,
because `analyze.wilson()` already returns percentages. It printed
`[2370.8-4458.3]` and **nothing failed** — the number was simply wrong.

`step29` §3 records that this project has no tests and that its bugs are
caught by *redundancy between two code paths*. This was that, one more
time. The fix is not a test: `pct()` and `ci()` are now **imported** from
`analyze.py`, which removes the opportunity rather than catching the
mistake.

---

## 3. Left for the user — deliberately not done unattended

- ~~**`§1e` LICENSE** and the **`.gitignore` negation.**~~
  **`[WRONG, CORRECTED 2026-12-04 → notes/step40-licensing.md]`** This
  note said no licence file existed and that `data/` had no negation.
  **Both were already in the repo, and had been since the import
  commit.** I took `step29` §1e's open item as current state and never
  opened `LICENSE` or `.gitignore`. That is the project's own trap —
  *read the file, do not recall the file* — reached by a new route:
  recalling the audit instead of the file. The licence does have two real
  defects, found only by opening it, and `step40` records them.
- **`§1c` one non-Anthropic classifier** (~1,000 calls) and **`§2a`'s
  contamination probe** on the unused `eval.tsv` held-out split (~150
  target calls plus a judge pass). Both need API spend and therefore
  approval.
- **`§1d` the derived label manifest.** Zero API cost and genuinely
  doable, but it is a *publishing* decision about what leaves this machine
  — one row per record with hashes and labels — and rule 1 plus the
  gating on WildJailbreak make that the user's call, not an overnight one.

## 4. Status

- **No published figure changed tonight.** Two became derived, one
  near-miss was caught before it corrupted a correct figure, and one
  genuine confound objection was answered in the project's favour.
- Suite: **19 goldens**, everything matches.
- Commits: `b5ab628` (the audit), and this note's own.

---

## 5. Addendum: the audit is now a script, and it nearly validated itself

The audit in §1 was a throwaway. It is now `src/audit_readme_numbers.py`,
registered in `run_all.py` with a golden, so a README edit that introduces
an underived number shows up as a suite change and a human has to look at
it. `step34` §5's reason, in the useful direction: a note is read by
whoever is writing, a script by whoever is checking.

**And it had the worst possible defect for about four minutes.** It globs
`tests/expected/*.out` as its search corpus. Once its own golden was
blessed, that corpus contained its own output — which quotes README
context lines verbatim — so **every README number appeared in the haystack
and the check passed vacuously.** The miss count fell between the bless and
the next run, which is the only reason anyone noticed.

The suite caught it, and only because `run_all.py` runs twice in a working
session: `--bless` then verify. A self-validating audit is strictly worse
than no audit, because it reports success. Its own golden is now excluded
by name, and the reason is in a comment at the exclusion.

The script also prints what it does **not** check, which is the honest
boundary: substring presence is not provenance, so it cannot tell whether a
number that *is* present is attached to the right denominator — and
`HANDOFF` §4.7 is about exactly that failure. It covers README's findings
sections only, not `HANDOFF.md` or `notes/`, which carry their own copies.

Current state: **19 scripts contributing output, 178 numeric tokens, 176
derived, 2 adjudicated** — `10.1%` (labelled superseded; its presence in
live output would be the defect) and `800` (quoting `step29` §1b's
illustrative phrasing, never a statistic).

## 6. Propagated

`README.md`'s correlated-error bullet now carries §2's result with all
three of its bounds, which is `step29` §1a's standing order: the project's
own rulings reach the publication surface or they are not rulings.
`notes/00-INDEX.md` gains rows for `step37`, `step38` and this note — none
of the three had one.

Suite: **20 goldens**, everything matches, idempotent across a
bless-then-verify cycle.
