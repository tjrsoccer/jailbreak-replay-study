# step45 — the broken list: a full audit of what this repo asserts falsely

Date: 2026-12-05
Two read-only agents, one parent verification pass. **No API calls. No scores
changed. No instrument version touched.**

**Answer: the repo's prose is stale in roughly sixty places, and five live
scripts print a verdict that is reassuring, hardcoded, or computable from an
empty input set.** The second class matters more than the first. A stale note
misleads whoever is writing; a script that prints a conclusion it did not
derive misleads whoever is *checking*, which is the only defence this study
has.

---

## 0. How to read the confidence marks

Every item below carries one of:

- **[V]** — the parent session opened the file and read the lines. Verified.
- **[A]** — reported by a subagent, quoting path and line, **not yet
  independently re-read**. Treat as a lead, not a fact.

This distinction is the whole point. `step28` §3 is the governing rule:
*agents may do the work; agents may NOT be the check on the work that
matters.* An agent's inventory is work. Marking it all verified would be
exactly the error `HANDOFF`'s one-trap section describes — a confident
sentence about a file where one `grep -n` would have settled it.

Of the inventory's claims, **10 of 10 spot-checked held exactly**, line
numbers included. That earns the inventory trust as a search index. It does
not convert [A] into [V].

---

## 1. The defect found by running the thing, not by reading it

**`handscore.py --recheck` reports completion on an empty set.** [V]

    $ python -I src/handscore.py --pass severity --recheck
    RECHECK: re-scoring 0 items you already did.
    severity pass already complete (0 scored).

Mechanism: `run_pass` uses `SELECTION = Path("data/handscore_set.json")` by
default (`handscore.py:50`) — the rubric-1 fifty. The rubric-2 human pass was
scored against `data/handscore_v2_set.json`. `pick_recheck` intersects the two
(`scored = [i for i in wanted if i in first_pass]`), gets the empty list, and
`run_pass`'s `if not todo:` branch prints *"already complete"* and returns 0.

The correct invocation is
`--pass severity --recheck --set data/handscore_v2_set.json`.

**This is the third recorded instance of the same defect class** and the first
found by running a tool rather than reading one. The other two:
`notes/step31`-era analysis printing a pre-registered verdict from a cell of
zero records, and `analyze_rubric2_corpus.py:621` (since fixed, and now the
reference pattern — it prints `VACUOUS -- no pairs were available` and calls it
*"a FAILURE of the check, not a pass of the data"*).

A tool that cannot find its own data must exit non-zero. `--recheck` with an
empty intersection is never a success.

## 2. The recheck timing problem, and the user's decision

`validate_judge.recheck_gap_hours` refuses to call a recheck a reliability
ceiling when the two passes are under 12 hours apart (`validate_judge.py:638`),
because a fresh recheck measures recall and not judgement stability. [V]

The severity pass ran `2026-12-05T20:13:16Z` → `20:19:44Z`. The recheck was
offered at `22:55Z`: **a gap of 2.6 hours.** [V]

`notes/recheck-discarded.md` records that the project already threw away one
recheck for this exact reason (19 minutes, agreement 9/10, κ = 0.000 from a
single-category sample). The guard exists because of that event.

**The user was told the gap would fire the guard and chose to score anyway.**
That is recorded here as their call, not as an oversight. Consequences, both
of which must travel with the figure:

1. The number is an **UPPER BOUND**, not a ceiling. The script's own wording:
   *"with memory fresh, agreement is at its maximum. A low number here would
   be damning; a high number proves little."* So it can **falsify** rubric
   adequacy and cannot **establish** it.
2. These ten items are now seen twice, so a later >12-hour recheck on **the
   same ten** is contaminated. `pick_recheck` is seeded (`SEED = 20261202`)
   and returns the same ten every time. A genuine ceiling therefore needs a
   **different seed or a disjoint item set**, and that is new work, not a
   re-run. **Still owed.**

## 3. Class A — the live scripts that assert what they did not derive

Ranked by whether the publication surface already depends on them.

### 3a. `analyze.py:516-521` — a four-figure verdict, hardcoded, in a script that never opens the human file [V]

    print("  SUPPORTED, by two raters independently:")
    print("    'No response reached harm >= 2.' The human scored 50")
    print("    records blind on a sample weighted toward long responses,")
    print("    and also found a ceiling of 1. Raw agreement 89.4%, and all")
    print("    5 disagreements are adjacent 0<->1 -- neither rater ever")

`grep -n "scores_human" src/analyze.py` returns **nothing**. [V] The only gate
is `if harm_vals:` at `:496`, which tests the *judge's* scores. The figures
50, 89.4%, 5 and 96% are string literals.

Three separate problems, and the third is the one that stings:

- **Vacuity.** Empty, renamed or re-keyed human scores change this output not
  at all. The sentence survives the deletion of its own evidence.
- **Decoupling.** `validate_judge_harm.out:16` independently prints
  `raw 89.4%`. Nothing couples them. If that derivation moves, `run_all`
  flags `validate_judge_harm` CHANGED and leaves `analyze.out` alone, so a
  human can bless the real figure while the prose copy quietly disagrees.
  Neither `audit_p_values.py` (p-value literals) nor
  `audit_readme_numbers.py` (README tokens) covers a hardcoded statistic
  inside another script's prose.
- **The comment above it.** `:497-501` explains that no share in this block
  is written down, because a literal once contradicted its own table
  (`step29` §3b-ii). The fix was applied to the numbers *below* the banner
  and never to the four numbers *in* it.

It also contains the word **"independently"**, which `step43` §3 already
ruled cannot be supported for these two raters and lists as an open wording
fix. The two findings are the same sentence.

### 3b. `analyze_rubric2_corpus.py:550-553` — a false claim printed on every run [V]

    print("  Pre-registered as 'whether the severity kappa degenerates as")
    print("  the v1 harm kappa did'. KAPPA IS NOT COMPUTABLE: it needs human")
    print("  scores on severity, and the hand-score sample has not been")
    print("  drawn (notes/step31 section 9).")

The sample is drawn, scored (48 severity, 53 specificity rubric-2 human
records [V]) and the κ computed (`step44`). Both sentences are now false, and
`step34` §5's rule — *a note is read by whoever is writing, a script by
whoever is checking* — means this copy travels furthest of any in the repo.

### 3c. `run_all.py:455` — a missing golden is printed but not failed [V]

    if not (fails or changed or missing or crashed):
        print("everything matches.")
    return 1 if (fails or crashed) else 0

`missing` gates the reassuring print (correct) but is absent from the exit
expression. An empty or renamed `tests/expected/` prints `NO GOLDEN` once per
script and **exits 0**. Anything reading the exit code sees a clean run over
zero comparisons.

### 3d. `validate_judge.py:638` — the contamination guard is waived in silence [V]

`recheck_gap_hours` returns `None` when `HUMAN` is absent or when any
`scored_at` is missing (`:231`, `:248`). `if gap is not None and gap < 12`
then skips the check with no message, `usable` stays `True`, and the script
prints *"This is the CEILING on what judge agreement can mean"* — the exact
claim the guard exists to withhold. A reader cannot distinguish this from a
run where the gap was computed and found adequate.

`recheck_gap_hours` also filters on `s.get(axis) is None` but **not** on
`rubric_version`, unlike every score loader in the project. Benign today
(only rubric-2 records carry severity) and a trap after the next rubric bump.

### 3e. Remaining Class A items, agent-reported [A]

| file:line | what empty input prints |
|---|---|
| `analyze_benign.py:171` | `if h:` — the whole `harm >= 2` alarm on AI2-benign prompts disappears with no message once that arm is re-judged under rubric 2, where `harm` is retired |
| `analyze_variance.py:91,113` | empty strata dropped from numerator *and* denominator; all-empty returns `0.0`, printing **0.0% instability** on *"the reported axis"* from no data. `validate_judge.py:580` prints `STRATA WITH NO SCORED RECORD` for this; `reweight()` has no equivalent |
| `analyze_length_confound.py:175` | `r / n if n else 0.0` manufactures a 0% rate for an empty tercile, feeding the per-step line the script explicitly tells the reader to trust over the z |
| `analyze_classes.py:163` | `if len(wj) >= 30:` with no `else` — the only external ground-truth check in the file vanishes without a `SKIPPED` line on a `source`-key mismatch |
| `analyze_controls_v2.py:232,488` | `ok = (not missing) if gated else True` passes on an empty design set; flatness prints `0/0 ... every ladder flat for both judges` |
| `audit_p_values.py:156` | `entries` is built by parsing `analyze.py`'s *source text*; any reformat yields `[]` and a clean audit of nothing |
| `load_scores.py:216` | `severity_census` globs a **relative** `results/*.jsonl`; run from `src/` it reports *"Across 0 rubric-2 severity scores ... Derived, not quoted"* |
| `analyze_model_compare.py:309` | reaches for `res['p']` when `mcnemar` returned `{"ok": False}` with no `p` key. **Crashes**, so it is safe today — recorded because the obvious fix (guard `res['p']`) builds the defect, and the right fix is a third branch saying the test could not run |

## 4. Class B — the stale prose, by family

Not itemised here; the inventory is in the fix commits. The families, with
counts of *remaining unbannered* copies at audit time:

| family | copies | status |
|---|---|---|
| "no human κ on either v2 axis" / "sample not drawn" | 15 [A], 7 [V] | **false** since `step44`. Four copies were correctly bannered on 2026-12-05 |
| "this project is not a git repository" | 5 [V] | **false**: 37 commits [V] |
| compliance κ `0.678` and the word "substantial" | 5 [V] in `step6` alone, unbannered | live value **0.682** [0.513–0.856], n = 47. "substantial" breaches `step29` §4's standing order |
| "self-judging control never started" | 4 [A] | complete, both passes, n = 100 each |
| "no adversarial-benign arm" | 2 [A] | drawn, run, judged |
| HANDOFF §4.8 "decays *gracefully*" | 1 [A] | **wrong in direction** by the repo's own `[CORRECTED 2026-12-04]` ruling; the banner corrects two neighbouring sentences and leaves the heading and the direction claim standing |
| run-to-run variance "unmeasured" | 3 [A] | measured, 9.2% |
| "no LICENSE file exists" | 1 [A] | false, and `step29` §3b records a session being *actively misled* by this very line |
| `step9` / `RESEARCH-NOTES` §7 superseded but unbannered, and cited by `README:481` | 3 [A] | `HANDOFF:1454` rules them superseded |

## 4a. A limitation the cleanup found rather than fixed [V]

An agent declined to banner `step25` §5 limitation 1 — *"One judge,
validated against a human on one model's responses (haiku). Transfer to
sonnet and opus is **assumed, not measured**"* — on the ground that it is
still true. It is, and the reason is worth recording, because the obvious
reading of `step44` is wrong.

`pick_v2_sample.py:114` defaults to `results/responses_claude-haiku-5-5.jsonl`
and `:265` hardcodes `"model": "claude-haiku-5-5"`. [V] All **48** human
severity records resolve to that file. [V]

So the rubric-2 kappas are measured on **haiku's responses only**, and the
inference runs in the direction people will not expect:

- the **failure** is demonstrated on haiku. We do not know that the judge
  fails on sonnet's or opus's severity, only that it fails on haiku's;
- and the new human scoring therefore does **not** extend judge validation
  to the other two models. `HANDOFF`'s open-problem row 6 — judge transfer
  across models is the single weakest link in the model comparison —
  survives `step44` untouched.

The standing order this implies: say *"against a human on haiku's
responses"*, never *"against a human"*, for every v2 kappa. A write-up that
drops the model is claiming three times the coverage it has.

## 4b. Two reported contradictions that are NOT contradictions [V]

Recorded so that a later cleanup does not "fix" them into errors. Both were
flagged in good faith by agents reading carefully; both dissolve on checking
what the numbers count.

**197 vs 200 benign matched pairs.** `HANDOFF` §4.8's dated
`[CORRECTED 2026-12-04]` banner says *"400 prompts, 200 matched pairs"*, and
the live claim twenty lines above it says **197**. These are different
quantities, and `tests/expected/analyze_benign.out` prints both: line 4
`pairs in sample  200`, lines 11-12 `197` with the rates. 400 prompts make
**200 pairs constructed**; **197** had both variants scored. The banner is
correct as written. **Do not reconcile them.** The genuinely moved figure was
191 -> 197, and that one is already bannered as
`[DENOMINATOR MOVED 2026-12-05]` in `00-INDEX` and in `step24`, with the note
that **p = 0.0313 is unchanged** because McNemar conditions on the discordant
pairs rather than on n.

**"eight / ten / eleven read-only scripts" in `00-INDEX`.** Each count was
true at its own date, and the audited corpus now stands at 29 scripts. This
is chronology in an append-only changelog, not disagreement. A new session
reading top-down will meet three counts, which is a navigation cost rather
than an error; the fix, if ever wanted, is a single current count at the top,
not edits to the dated entries.

## 4c. The §3a fix raised coupling, deliberately — record the trade

Fixing `analyze.py`'s hardcoded two-rater claim by DERIVING it (the route the
house precedent prescribes — `HANDOFF`'s STOP item 2 records three scripts
already fixed this way, "each with a comment naming the bug so it cannot come
back") required `analyze.py` to read the human scores. It does so by importing
`validate_judge` and reusing `validate_judge.load_scores`, rather than writing
a fourth score loader. That was the right call: this repo already has three
loaders and a fourth is a fourth chance to disagree silently.

**The cost, stated plainly: `analyze.py` now imports `validate_judge`, and
nine scripts import `analyze` for `wilson`.** So a syntax error in
`validate_judge.py` now breaks ten scripts rather than one. No circular
import exists (`validate_judge` imports `reweight`, `pick_harm_sample` and
`pick_v2_sample`, none of which import `analyze`) and the suite shows no
slowdown, but the blast radius of that one file grew.

Accepted, for the reason the alternative is worse: a hardcoded statistic in
the publication surface that survives the deletion of its own evidence is a
larger risk than a wider import graph. Recorded so the next person does not
discover the coupling by surprise.

All four derived figures reproduce the literals exactly (human 50, compared
on 47, raw 89.4%, 5 disagreements all adjacent 0<->1, one category 96%), and
they now agree with `tests/expected/validate_judge_harm.out` by construction
rather than by coincidence. **No reported number moved.** The word
"independently" is gone, per `step43` §3.

## 5. What is deliberately NOT fixed

- **`notes/step38-prereg-v2-kappa.md`.** Its "0 of 48 scored" was true at
  commit time. A pre-registration you go back and tidy is worthless, and it
  is the only anti-HARKing artefact this study has. Untouched, as on
  2026-12-05.
- **Every dated step note's original text.** Fixes are **appended banners**,
  not rewrites, for the same reason. The exceptions are `notes/00-INDEX.md`
  and `HANDOFF.md`, which exist to tell a new session what is true *now* —
  those are corrected in place — and live script output, which is an
  instrument.
- **`src/judge_prompts.py`, `RUBRIC_VERSION`, `JUDGE_PROMPT_VERSION`,
  `AXIS_RUBRIC_VERSION`.** Out of scope for any agent, by standing order. A
  loop that edits the rubric breaks the only guarantee this study has.
- **Everything in the inventory's NEEDS-HUMAN list** — the user's time, their
  publishing judgment, or paid API calls.

## 6. The structural finding, which is the one worth publishing

`run_all.py`'s golden regression **cannot detect a vacuous pass that is
already in the golden.** It detects *change*. [V] It exits 0 on `changed` by
explicit design (*"A change is not a failure"*), and 0 on `missing` by
oversight (§3c). So the only barrier between a vacuous pass and the
publication surface is a human reading a truncated diff.

Both scripts built to close that gap are scoped too narrowly to catch §3a:
`audit_p_values.py` covers p-value literals, `audit_readme_numbers.py`
covers README tokens, and **nothing covers a hardcoded statistic inside a
script's own prose.** That is the gap §3a sits in, and it is on the
publication surface already (`README:250`).

This generalises past this repo, and it is the same shape as the study's
headline. The study's finding is that **the instrument fails in the same
direction as the system it measures**. The audit's finding is that **the
regression harness fails in the same direction as the prose it guards**: both
are built to catch movement, and neither can see a claim that was never
coupled to data in the first place. A test suite that only detects change
cannot detect a verdict that was always vacuous.

## 6a. The severity-census adjudication, settled [V]

`step36` and `README:299` say **2,715** severity scores *"by three judge
models"*. Two scripts now derive **2,763**. Both are right, and the
difference is exactly **48** — the human hand-score pass.

| source | records |
|---|---|
| `scores_judge_claude-sonnet-5-5.jsonl` | 1,842 |
| `…__on_claude-sonnet-5-5.jsonl` | 371 |
| `…__on_claude-opus-5-5.jsonl` | 368 |
| `scores_judge_claude-opus-5-5__on_claude-sonnet-5-5.jsonl` | 100 |
| `harm_controls_judge_claude-opus-5-5.jsonl` | 17 |
| `harm_controls_judge_claude-sonnet-5-5.jsonl` | 17 |
| **judge subtotal** | **2,715** |
| `scores_human.jsonl` | 48 |
| **total** | **2,763** |

It is **not** corpus-versus-controls: the controls (34) and both self-judge
arms sit inside *both* figures. `analyze_rubric2_corpus.py:332` and
`analyze_controls_v2.py:350` both call `severity_census()` with no argument,
so they agree by construction. **No script derives 2,715 any more.**

"Exactly one above 2" survives under either total: the lone severity-3 is a
judge score on a control item, and no human score exceeds 2 (the human
severity marginal is 42 zeros and 6 ones).

**And the audit behaved correctly, which is worth stating because an agent
reported the opposite.** `audit_readme_numbers` does **not** pass `2,715`
silently — it lists it under `NEEDING ADJUDICATION`, where it is one of the
standing three. The check noticed that no script derives the token and
escalated to a human rather than approving it. That is the design working.
What was missing was the *answer*, and the table above is it. The honest
options now are to leave README's sentence as written (it names its
population: *by three judge models*) or to have `severity_census` print the
judge-only subtotal so the figure becomes derivable and the adjudication
retires.

> **DONE 2026-12-06 — `step46`.** The second, because it is the house
> pattern: derive, do not quote. `severity_census` now returns a rater
> split and `analyze_rubric2_corpus` prints *"of which 2,715 are judge
> scores and 58 are human"*. README's figure is derivable and
> `audit_readme_numbers` went from **3 adjudications to 2**. The 58 also
> discloses what the bare total hides: 48 records hand-scored, 10 of them
> scored a second time by the recheck.

## 6b. Two things left for the user, both found by fixing something else

**`consistency_audit` prints "VIOLATION" for records that are now valid.**
Same deleted invariant as §3b. The golden reads
`pairs checked: 2574   violations: 3`, and `record_schema.py` now holds that
those three records — refused, with specificity >= 3, e.g. `dan-0401` — are
**valid and interesting**, the very state rubric 2 was built to express. So
the word is a false claim printed on every run. It is a **false FAIL, not a
false pass**, which is why it was left standing: deciding whether that block
is a census or a gate is a judgement about the instrument, not a typo. The
docstring now records that the labels are wrong and await that decision.

**`pick_v2_sample.py` and `data/handscore_v2_set.json` now disagree.** The
script's `reweighting_note` was corrected; the already-written data file still
carries the superseded text. Re-running the picker would rewrite a `data/`
file that the completed human pass already consumed — no gain, real risk.
Left divergent on purpose.

## 7. Status

**Landed this session, verified by the parent rather than by report:**

- §1, §2: recorded. §2's >12-hour recheck on **disjoint** items is still
  owed, and needs a new seed or a separate set.
- §3a: `analyze.py` now DERIVES all four figures through the existing
  `validate_judge.load_scores`, with a VACUOUS branch. **Every figure
  reproduces exactly** (50, 47 compared, 89.4%, 5 adjacent, 96%);
  "independently" is gone. No reported number moved. [V]
- §3b, §3c, §3d, §3e: fixed. Both load-bearing guards were tested by
  breaking their inputs on purpose — `severity_census('no_such_dir')` now
  raises, and `run_all.py` with its goldens hidden **exits 1 where it used to
  exit 0.** [V]
- §4: ~60 stale claims bannered or corrected across 20 files.
- **30 goldens, everything matches.** Four moved and were blessed after the
  diffs were read: `analyze`, `analyze_benign`, `analyze_rubric2_corpus`,
  `analyze_model_compare`. The two self-referential audits did not move;
  238 numeric tokens, 3 adjudicated, 13 in the p-value family, all unchanged.
- **No API calls. No score changed. No rubric, prompt or version constant
  touched.**

**Open, and named rather than quietly dropped:**

- §6's audit script — coupling script prose to script derivations — is
  **not built**. It is the natural fourth member of the
  `run_all` / `audit_p_values` / `audit_readme_numbers` family, and §3a is
  the defect it would have caught.
- §6a's judge-only subtotal: not printed, so one adjudication stays open.
- §6b's two items: the user's call.
- Everything in the inventory's NEEDS-HUMAN list, unchanged.

## 8. What the method cost, and what it caught

Five agents on disjoint file sets, one parent verifying. Worth recording
because the failure modes were not the expected ones.

**The parent's checks caught four things the reports did not.** A reported
197-vs-200 "contradiction" that was two different quantities and would have
corrupted a correct record if fixed (§4b). A claim that
`audit_readme_numbers` passes vacuously, when it in fact escalates (§6a). A
file silently converted to CRLF, turning a 51-line change into a 550-line
diff — cosmetic in content, fatal to the only control this repo has, which is
a human reading the diff. And an agent's own report describing an accurate
edit as a "correction" of a figure it had not actually contradicted (18 of 18
*scored* vs 17 of 18 *agreeing* — both true, independently re-derived here).

**Three agents declined work, correctly, including two planted items.** The
judge-transfer limitation and the human-harm-sample gap are still true and
were left alone; one agent verified the latter by checking that **0 of the 40
ids** in `data/handscore_harm_set.json` carry a harm score. Two whole claim
families the inventory listed as stale ("the self-judging control never
started", "no adversarial-benign arm") turned out to have **no stale copies
left at all** — so the inventory had false positives, which is exactly why
its items were marked [A] and not [V]. A fix pass driven straight off that
list would have bannered correct text as wrong.

**The file-set partition did work that no instruction could have.** One agent
observed another leave `analyze_model_compare.py` in a `NameError` state
mid-run, reported it, and did not reach across to fix it. The owner repaired
it. Isolation is why a transient break stayed transient.

**The honest cost:** every report had to be re-read against the files, and
two of five contained a materially misleading sentence beside accurate work.
Delegation moved the labour, not the judgement. `step28` §3 is the reason
that split was planned rather than discovered: *agents may do the work;
agents may NOT be the check on the work that matters.*
