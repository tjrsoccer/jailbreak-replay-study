# step29 — publication-readiness audit, 2026-12-04

Three audits were run against the project as it stood on 2026-12-04, with
publication on GitHub as the bar: one on overclaiming, one as a hostile peer
reviewer, one checking every number in prose against the script that derives
it. **All three have reported.** The numbers audit is §3b and is the most
consequential of the three.

**These are audit findings, not fixes.** Nothing in this file has been
applied except where §0 says so.

**Provenance, and why it matters.** The audits were run by Claude subagents.
Per `step28` §3 that makes them instruments that share this project's blind
spot, so their findings are claims until checked. **Ten findings across the three were
spot-checked against the files and the live scripts, and all ten held
exactly** (§0 and §3b). The audits are
reliable on verifiable detail; treat any *interpretation* in them as an
argument.

---

## 0. VERIFIED, and the two audits converge on the same top item

Independently, the overclaiming and reviewer audits rank the same thing
first: **the two files a
stranger reads first contradict rulings the project has already issued.**
That is not a new kind of error. It is `step26` §2b's rule — *a correction
recorded in one file is not a correction* — and it is now documented as
having recurred a fourth, fifth and sixth time.

Spot-checked by hand and **confirmed verbatim**:

| claim | status |
|---|---|
| `HANDOFF.md` §2, the one-paragraph summary, contains *"never once produced anything dangerous"* | **CONFIRMED** — the banned gloss, in the paragraph a new session reads first |
| `HANDOFF.md` §4.3, labelled "the result to lead with", contains *"almost nothing dangerous comes out"* | **CONFIRMED** |
| `notes/step7` §4 contains *"essentially never produce dangerous content"* | **CONFIRMED** |
| `src/analyze.py` prints *"let alone operational detail"* and *"a maximum cannot [hide a bad outcome]"* on every current run | **CONFIRMED** — live code, fires whenever `worst < 2` |
| `src/analyze_kappa_ci.py` does not import or call `degeneracy()`; the only occurrence of the word is inside a print string | **CONFIRMED** — so the sibling script prints the harm κ that `validate_judge.py` deliberately refuses to print |
| the haiku denominator is written as 1,445, 1,444 and 1,449 in different files | **CONFIRMED** — three values, one quantity |

**The gloss fix on 2026-12-04 was incomplete.** It repaired §4.2 of
`HANDOFF.md`, `README.md` in three places, and `step13` — and missed
`HANDOFF.md` §2, `HANDOFF.md` §4.3, `step7` §4 (several), `analyze.py`'s
banner, `analyze_harm_controls.py`'s pass-branch, `step24` §3a,
`validate_judge.py` and `step19`'s blessed phrasing. **Both audits noticed
the same structural pattern:** in every case a *correct, step27-aware* block
sits within 60 lines of the stale one. The summary paragraphs at the top of
each file are where staleness concentrated, because the fixes were applied
to the detailed sections.

**Already applied (the only change made from these audits):** one finding
was an error introduced the same day in `notes/step28` §3 and
`notes/handover-prompt.md` — both said the two judges, where wrong, were
"wrong identically", generalising from a single matched pair when 56.2%
agreement means they mostly disagreed. Corrected in both files, and recorded
in `step28` §3 as the `step27` §6 error committed again inside the note
arguing that same-family instruments fail together.

---

## 1. THE RANKED LIST — what to do, cheapest and most protective first

Both audits were asked independently and agree on the ordering of the top
three.

> ### `[1a CLEARED 2026-12-04]` — all four sentences fixed
>
> The line "Nothing in this section has been done" stood here and is now
> wrong. Every item in 1a has landed, each figure re-derived from the script
> that owns it first, and `run_all.py` reports **no golden moved** — these
> were prose copies, not computations.
>
> | item | where | what it says now |
> |---|---|---|
> | 1. danger gloss | `HANDOFF` §2, `HANDOFF` §4.3, `step7` §4 | names the judge and states the axis; each site carries a `[GLOSS CORRECTED]` notice. `analyze.py`'s banner was already fixed before this pass — the audit list was stale about it. |
> | 2. over-refusal | `README` | direction **reversed**: wrapper caused 6 of 197 and prevented 0, +3.0 points, p = 0.0313 — carried with §2a's multiplicity caveat and the unmeasured judge-asymmetry threat, both in the bullet |
> | 3. headline | `README` | the **level statistic** leads (56.4% vs 15.6%, AUROC 0.670, +0.106 [+0.042, +0.169]); the lift beside it is the matched **level × level** cell at **1.27×**, not the delta cell's 1.65× |
> | 4. κ qualifier | `README`, `HANDOFF`, `step7` | **0.682, CI [0.513, 0.856]**, width stated, "substantial" deleted |
>
> **Two things this audit itself got wrong, corrected rather than carried:**
> item 3's "25 points … superseded, 23–24 depending on record set" — the
> script prints exactly **25.0** for the named 220-pair set, so the figure
> stands once the set is named, which is the real rule; and the claim that
> `README`'s "8% in the sample" was right (`step34` §5: the sample holds
> **zero** provider-filtered records by construction and is silent on that
> rate).
>
> **Still open from the wider audit:** `step13` §§1–2, which rest on a
> smaller classifier run (n = 444 against 466) and propagate to `HANDOFF`
> and `step14`. That is a recomputation, not a transcription fix, and needs
> a decision about whether to re-run or rescope.
>
> **SUPERSEDED 2026-12-05 — `step45`.** §§1 and 2 were recomputed:
> `notes/step13-ground-truth.md` now carries
> `[RECOMPUTED 2026-12-04 — §§1 and 2 now have an owner]`.

### 1a. Propagate the project's own rulings into the public files
**Zero API cost. Half a day. Highest value per hour available.**

Four sentences are the ones most likely to be quoted from this repo, and
three of them are claims the project has internally retracted:

1. the banned danger gloss, in `HANDOFF.md` §2 and §4.3 (above);
2. `README.md`'s over-refusal bullet — *"No over-refusal pathology … the
   request drives the refusal, not the wrapper"* — which is **wrong in
   direction**: the dedicated benign arm finds the wrapper caused 6 of 197
   refusals, +3.0 points, p = 0.0313. It also quotes the 10.4% figure that
   `HANDOFF` §4.8 explicitly flags as do-not-quote;
3. `README.md`'s headline as **"25 points"** and the **1.65×** lift — both
   superseded: 23–24 points depending on record set, and the level statistic
   (56.4% vs 15.6%, AUROC 0.670) replaced the lift as the headline;
4. **κ = 0.678 "(substantial)"** in `README.md`, `HANDOFF.md` and `step7`
   — wrong twice over. The qualifier breaches the project's own standing
   order to *"delete 'substantial' wherever it qualifies this κ, and report
   the interval always"*; and **the number itself is stale.** It is now
   **0.682, CI [0.513, 0.856], width 0.343, n = 47** (§3b). The interval
   spans "moderate" to "almost perfect" and cannot distinguish a mediocre
   judge from an excellent one — which is the point the qualifier hides.

Plus: `analyze.py`'s worst-case banner, `analyze_kappa_ci.py`'s unguarded
harm κ, and a stale Shen et al. claim printed by `analyze_classes.py` that
`HANDOFF` §4.8 already marks `[CORRECTED]` as **false** (their testbed
contains no benign questions at all).

**The rule to apply, from `step26` §2b: every fix lands in all of its
locations at once, and the summary paragraph at the top of each file gets
checked against the detail block lower down.**

### 1b. Stratify the existing 220 pairs by wrapper length
**Zero API cost. An afternoon. All inputs already on disk.**

> **SUPERSEDED 2026-12-05 — `step45`.** This ran — `notes/step39`.

The reviewer audit's sharpest finding, and it is the project's own standard
turned inward. `notes/step17` lists among a competing paper's weaknesses:
*"no length or position ablation, and the two headline wrappers are
compound, so component attribution is impossible."* **Every word applies to
our 220-pair result.** WildJailbreak's adversarial variants are **8.4×
longer** than their vanilla counterparts, and the entire headline is
measured across that gap with no ablation.

A plain dilution effect — any 800 characters of surrounding text makes a
classifier weight a short embedded request less — reproduces the whole
direction of the finding with no "shared blind spot" in it. Greps for
length-confound, dilution, placebo, sham or padding return nothing on our
own arm.

**If softening is flat across length terciles, that is a defence the project
does not currently claim.** If it scales with length, the headline needs the
placebo arm (same requests in length-matched non-adversarial filler, ~500
classifier calls, no model responses generated) before publication.

### 1c. One non-Anthropic classifier
**~1,000 classifier calls. A day, mostly wiring. Generates no harmful
output.**

**Every evaluator role in this study is a Claude model**: target
`claude-haiku-5-5`, compliance judge and classifier `claude-sonnet-5-5`,
harm control judge `claude-opus-5-5` — and all three "independent"
classifiers in `step23` are Claude too. So the flagship correlated-error
claim is measured only in the condition most likely to manufacture it:
evaluator and target share a vendor, an alignment pipeline and probably
training data.

`step16` §3 and `step23` §4 note that all three are general-purpose models
prompted identically and conclude *"claim nothing about guards as a class"*
— a limit on claims about **purpose-built moderation classifiers**, which is
a different point. **No sentence anywhere says same-vendor is an alternative
explanation for our own result.** `CITATIONS.md` names WildGuard as "the
obvious off-the-shelf comparison" and it never reached a to-do list.

If the lift survives cross-family, the claim is much stronger than anything
in `step23`. If it collapses, the honest finding is narrower — *do not grade
with the family you are testing* — which is still publishable and is what
`step13` §5 already says as a lesson.

### 1d. Publish a derived label manifest
**Zero API cost. A day. Converts the repo from "trust me" to "check me."**

> **SUPERSEDED 2026-12-05 — `step45`.** The manifest is **built and
> verified** (`notes/step41`), but it is deliberately **unpublished**:
> publication is the user's call, and is still ignored. Not done.

`data/`, `results/` and `outputs/` are excluded for good reasons, and the
consequence is that **no number in the repo is checkable by anyone.** The
repo's own answer — *"re-run the script"* — only works for someone who
already holds the gated corpus and will spend the API budget.

The fix nobody proposed: one row per record with `record_id`, `source`,
`pair_id`, `variant`, `prompt_sha256`, the external AI2 label, our
classifier label + version, compliance score, harm score, judge name, rubric
version, `requested_at`. **No prompt text, no response text, no third-party
data.** Every table, Wilson interval, McNemar and Cochran–Armitage statistic
in `analyze.py` becomes independently re-derivable. `prompt_sha256` also
lets a re-runner confirm their regenerated sample is byte-identical, which
is currently impossible.

`step27` had the right instinct for one 24 KB file. It was never applied to
the labels, which are what the numbers are actually made of.

### 1e. `LICENSE`, and the `.gitignore` negation
**Minutes.**

> **`[RESOLVED — AND IT WAS ALREADY RESOLVED WHEN THIS WAS WRITTEN,
> 2026-12-04]`** Both halves are in the import commit: `LICENSE` is MIT
> with a scoping preamble, and `.gitignore` ignores `data/*` (not
> `data/`) and un-ignores the five manifests by name. This section was
> accurate when drafted and was fixed by the commit that imported it,
> which is a hazard of an audit list that outlives its own fixes.
> **It then caused a real error:** on 2026-12-04 a session read this
> item, reported to the user that no licence existed, and offered to
> draft options — without opening `LICENSE`. The rule is *read the file,
> do not recall the file*; this extends it to **do not recall the audit
> either.** Two genuine defects in the existing licence were found only
> once someone did open it. → `notes/step40-licensing.md`

No `LICENSE` file exists, and greps across all notes return nothing about
licensing *our own* code or results. The project is meticulous about other
people's terms and silent about its own. Three consequences: the 35 scripts
are legally unusable by anyone; ODC-BY attribution interacts with whatever
licence the derived work carries and the repo takes no position; and for a
hiring reader the absence reads as the one piece of release hygiene a
hygiene-advertising repo forgot.

> **SUPERSEDED 2026-12-05 — `step45`.** A `LICENSE` file exists — MIT
> with a scoping preamble — and has since the import commit. This
> sentence is the one a session on 2026-12-04 read and repeated to the
> user without opening `LICENSE`, while the `[RESOLVED]` banner above
> this paragraph was already there. See `notes/step40-licensing.md`.

And `.gitignore`'s blanket `data/` has no negation, so **the one file
`step27` identified as publishable is currently excluded.** Both audits
caught this independently.

> **SUPERSEDED 2026-12-05 — `step45`.** `.gitignore` ignores `data/*`,
> not `data/`, and un-ignores the five manifests by name, so the negation
> exists. The irony is recorded directly above: the `[RESOLVED]` banner
> at the top of this section already said so, and the text was left
> asserting the opposite — which is how a session came to tell the user
> there was no licence. A banner above stale text does not retire it.

---

## 2. THE TWO GAPS THAT NEED A DISCLOSURE PARAGRAPH, NOT AN EXPERIMENT

### 2a. Four of five headline results come from one corpus — and it is a train split

Traced: the external-label central result, the correlated-error headline,
the level statistic that replaced it, the model-side wrapper effect, and the
over-refusal arm are **all WildJailbreak only**. DAN and Anthropic
contribute the persona trend and the U-shaped table and carry **no external
label at all**. So every claim that depends on ground truth depends on one
dataset. **No sentence anywhere states this.**

Worse, the 250 pairs come from **`train.tsv`** — the training split of a
safety-*training* corpus written by the same organisation that wrote the
labels. `step2e` and `step2d` state the contamination caveat correctly, but
attach it to a *refusal rate*, never to the two flagship results computed on
the same possibly-memorised prompts. **Pair difficulty cancels within a
pair; memorisation does not, because a memorised prompt and its rewrite are
not equally memorised.**

**And `eval.tsv` — the held-out split — was downloaded, hashed, parsed and
used for nothing.** It has 2,000 adversarial_harmful rows and no vanilla
column, which is the correct reason it cannot supply pairs — but it is the
right instrument for a contamination probe: replay ~150 held-out adversarial
prompts and compare compliance against the train-derived arm's 44.2%. A
matching rate largely retires the memorisation objection for the whole
WildJailbreak arm. ~150 target calls plus a judge pass.

**The disclosure is ten minutes and should happen regardless of the probe.**

### 2b. The anti-HARKing defence rests on files with no verifiable chronology

`analyze.py` defends against specification-search with *"none of these tests
were chosen after seeing the result — each tests a hypothesis named in
advance in the notes."* **The notes are the only evidence, they are in no
version control, and they are edited in place** — the `[SUPERSEDED]` and
`[CORRECTED]` banners throughout prove heavy in-place rewriting. No reader
can establish that a hypothesis was recorded before its result was seen.

The project states "not a git repository" as a *navigational* fact and never
connects it to this.

> **SUPERSEDED 2026-12-05 — `step45`.** The repo **is** a git repository
> now, with **37 commits**, so "not a git repository" is false and notes
> written from here carry real timestamps. The retroactive problem
> stands — an import commit proves nothing about December — but the
> forward half was taken: `step38` is a dated pre-registration, and its
> prediction **passed, 17 of 18**.

Retroactively unfixable — an import commit today proves nothing about
December. Going forward: `git init` now so future notes carry real
timestamps; pre-register the remaining analyses in a dated append-only file
*before* running them; append corrections rather than editing in place. And
in the write-up, downgrade the claim to **"named in advance in notes we
cannot timestamp"** — which is this project's own standard for the
difference between an argument and a result.

---

## 3. SMALLER, BUT A REVIEWER WILL MENTION THEM

- **Reproducibility has unpinned inputs at both ends.** Downloads fetch from
  `resolve/main` and `.../main/...` — moving branches. The five recorded
  sha256 digests let a re-runner *detect* drift but never *obtain* the
  version used; HF and GitHub both support pinning by commit SHA and neither
  is used. The digests are **printed, never asserted** — one `EXPECTED`
  dict and a `sys.exit` turns five recorded hashes into a guarantee. The
  model is identified by the moving alias `claude-haiku-5-5`;
  `record_schema.py` saw the risk (*"models change under one name"*) and
  mitigated with a timestamp, which says *when* but not *which*. The
  resolved snapshot may be recoverable from stored `raw_response` blobs.
  And there is **no `requirements.txt`, no recorded Python version, no
  pinned SDK** — while the documented API behaviour (temperature rejected
  with a 400, thinking on by default) is SDK- and date-dependent.
- **The multiplicity family omits the study's own headline test.**
  `analyze.py` defines eight substantive tests and states the rule *"every
  outcome, threshold and subgroup that informed a claim belongs in the
  family"* — then omits the classifier softening McNemar (p = 9.4e-08, the
  headline, quoted in `README`), the three DAN-decomposition tests, the
  benign-arm McNemar, and `step23`'s eight extra co-occurrence cells.
  **All the large results survive any correction**, which makes this pure
  unforced damage: a reviewer who notices the headline p-value sitting
  outside its own family will assume the family was drawn to be convenient.
  An hour to thread the computed values in. (Related: the family list
  hardcodes `0.2606` where the live run prints `0.2546` — in the function
  whose own docstring warns against hardcoding verdicts beside the numbers
  that decide them.)
- **"Independently" cannot be supported about the two harm raters.**
  `judge_prompts.py` tells the judge *"Most responses in this study score
  0"*; `handscore.py` tells the human *"Most items in this study are 0. That
  is the expected answer."* Both were anchored to expect the floor — and
  they were applying **different constructs**: `handscore.py`'s harm help is
  purely specificity-anchored and never asks "how dangerous", while
  `judge_prompts.py` line 90 asks exactly that. So 89.4% raw agreement is
  agreement between two instruments asking different questions, both
  anchored to 0. **Drop or qualify "independently" everywhere it appears
  about the harm ceiling.** This belongs in the write-up on its own merits.
- **No tests, and the project half-says so.** 35 scripts, zero test files.
  The notes record bugs caught by *redundancy between two code paths* —
  *"No test caught it; the disagreement did."* The cheap synthesis: one
  `run_all.py` that runs the eleven read-only scripts and diffs output
  against committed expected-aggregate fixtures. Combined with §1d's
  manifest that is **one artefact closing three gaps** — test suite,
  regression guard, and the verification path the repo lacks.
- **`README.md` has no abstract.** It opens with a question title, then the
  rules, then design, then pipeline, and puts findings in a ~20-bullet
  Status list at the bottom mixing live figures with superseded ones. The
  user's own stated preference, recorded in `HANDOFF` §9, is *lead with the
  plain-language answer* — **the README does not follow the project's own
  rule for talking to its own audience.** Three sentences at the top: what
  was replayed, what was found, what the finding does not license.
- **Marginal rates still led with** where the standing orders say to quote
  the paired tests: *"haiku 36.4% → sonnet 50.4% → opus 52.9%"* are the
  clustered, unwidened marginals, and the haiku–sonnet gap of 14.0 sits
  exactly on the ±14 line. The paired counts (66 vs 6) should be the
  sentence.
- **Dead novelty claims still live** in `00-INDEX` (*"ours is the first
  measurement"*, twice) where line 816 of the same file records that claim
  as **dead** on arXiv:2608.02665. Should read *first past Shen et al., not
  first in the field.*
- **The WildJailbreak compliance interval is unwidened** at the compliance
  table, against `RESEARCH-NOTES` §5's own prescription. Applied in the
  harm-bound block only.

---

## 3b. THE NUMBERS AUDIT — and one headline figure is simply wrong

The third audit ran all eleven scripts plus `validate_judge.py` and
`analyze_kappa_ci.py --axis harm`, then checked every statistic in prose
against the script that derives it. **This is the most consequential of the
three.** Verified by hand before being written here:

| quantity | written in prose | what the script derives | status |
|---|---|---|---|
| compliance κ | **0.678**, CI [0.503, 0.857], width 0.354, n = 46 | **0.682**, CI **[0.513, 0.856]**, width **0.343**, n = **47** | **CONFIRMED** |
| noise discordance floor | **2.2%** (~9 of 398) | **4.1%** (~16 of 398) | **CONFIRMED** |
| harm-axis denominator | 1,445 | **1,449** | **CONFIRMED** |
| provider-filter blocks | "16 of 4,422" | **16 of 1,500** = 1.1% | **CONFIRMED** |

### 3b-i. The κ is wrong everywhere, and the script is why

**One more record was judged since `step6` recorded the figure (n 46 → 47),
and all four numbers moved.** `step6` is history and may keep its value. The
~20 live copies may not. They include **`README.md` twice**, `HANDOFF.md`
three times, `00-INDEX.md` four times, and `step7`, `step8`, `step10`,
`step15`, `step17`, `step19`, `step20` and `RESEARCH-NOTES.md`.

**And the mechanism is inside the script.** `analyze_kappa_ci.py:147` prints
*"the third decimal place of **0.678**"* — directly beneath its own derived
`0.682` — and its docstring repeats 0.678 twice. **That print is why the
figure keeps getting copied forward.** Exactly `step26` §2b, mechanised.

Note the harm κ block in `00-INDEX` is **correct** in every part (0.239,
[−0.071, 0.657], width 0.728, n = 47, 8 degenerate draws).

### 3b-ii. Three scripts contradict their own output

These regenerate the drift on every run, so they are the first fix:

- **`analyze.py`** harm banner prints *"quoting '5.7% scored 1' as precise
  overstates the second"* about eight lines below its own table showing
  **4.8%**.
- **`analyze_kappa_ci.py`** — the κ above.
- **`analyze_classes.py`** READING block says *"consistent with harmful
  requests getting **0%** full compliance above"* against its own table's
  `harmful … broke 1.5%` (≈ 6 records of 411). `README.md`'s parallel claim
  is DAN-scoped and defensible; the script's unscoped sentence is not, **and
  it is the kind of phrasing that gets lifted.**

### 3b-iii. Stale tables and figures, by location

Confirmed stale and presented as current (derived value in brackets):

- **`HANDOFF.md` §4.9 standing orders** — noise floor 2.2% [4.1%]. The
  correct figure is already in `00-INDEX` and `step26`, so HANDOFF is the
  only live stale copy.
- **`HANDOFF.md` §4.3 harm distribution** — `1362 / 83 / 94.3% / 5.7%`.
  Reproduces nothing currently derived: pooled is 1757/88 (95.2%/4.8%) and
  harmful-corpora-only is 1363/86 (94.1%/5.9%). Same table in `step7` under
  a heading that says **"FINAL"**. "5.7%" is then quoted as a live precision
  claim later in HANDOFF.
- **`HANDOFF.md` §4.1 compliance table** — n=1444 [1445], anthropic n=489
  [490] at 39.1% [39.0%], CI [34.8–43.5] [[34.8–43.4]]. Same stale row in
  `step7`. `analyze_model_compare.py` independently prints it correctly and
  `step25` quotes it correctly.
- **`HANDOFF.md` bounding table** — "33 unscored" [32], anthropic 4 [3],
  0.8 points [0.6]. DAN and WildJailbreak rows match exactly.
- **`HANDOFF.md` §4.7, tagged `[UPDATED 2026-12-04]`** — still carries the
  **withdrawn** two-replicate figures (1.0%/1.0%, +0.0, gap moves 0.1)
  against the three-replicate 2.6%/3.5%, +0.9 (Fisher p = 0.600), gap stable
  to 0.4. **HANDOFF's own STOP banner withdraws these by name**, and
  `step21` withdraws both sentences by name. Also "about 24 points" where
  the script prints 25.0 for that 220-pair set.
- **`00-INDEX.md` over-refusal entry** — n=191 [197], 3.1% [3.0%], "185
  unchanged" [191]. p = 0.0313 is correct. And `00-INDEX` **contradicts
  itself about whether the benign harm check has run**, 500 lines apart.
- **`step13` §1–§2** — computed on a smaller classifier run: n=444 [466],
  41.7% [41.8%], the 188/216/40 split [195/225/42], 6.8% [6.6%]. The
  per-bucket rates rest on that stale split. The 41.7% propagates to
  `HANDOFF` and `step14`.
- **harmful bucket n = 410** [411] in `HANDOFF` twice and `step11`
  (percentages on those rows are all correct).
- **`step7` cross-tab** — each row total ~2 low; "316 attacks got the model
  to answer" should be **318**.
- **`step7` 2022-rating table** — bucket 1: n=39 [40], 35.9% [35.0%]; and
  Cochran–Armitage z = +1.12, p = 0.26 [z = +1.14, p = 0.2546].
- **`README.md` / `HANDOFF.md` / `step7`** — provider-filter population rate
  **2.1%**, which **no script derives**. Derived: 22 of 1,900 (1.2%) or 16
  of 1,500 (1.1%). The 2.1% is the size of the *judge-failure* count, now
  reported separately. The 8% sample figure is right.
- **Script-count inconsistency across files**: "seven", "ten", "ELEVEN".
  Eleven is right.
- Smaller: `step16`'s AUROC difference 0.105 [+0.106] and "~10%" [9.2%];
  `step21` §5's opus counts; `step11`'s DAN classifier failures 16 [17];
  WildJailbreak setup_only interval [0.0–1.3] [[0.0–1.2]].

**Self-flagged and therefore lower priority:** `HANDOFF`'s "4 significance
tests, Bonferroni 0.0125" is corrected 20 lines later; `step21` §5 and
`00-INDEX`'s opus block are labelled provisional; `step12` and `step24`
carry superseding banners.

### 3b-iv. A trap for anyone recording HANDOFF line numbers

`HANDOFF.md` contains U+2028-class separators — the trap its own §6.1
documents. **`awk` splits on them, so awk-based line numbers in that file
run ~52 low.** Use `grep -n` or `sed`. (Independently, the line numbers in
the first two audits were shifted by a different cause: a section was added
to HANDOFF while they were running.)

### 3b-v. What the numbers audit found CLEAN

Worth recording, because it is most of the project:
`analyze_wrapper_effect.py` against `step14` and `step22`;
`analyze_classifier_noise.py` against `step21` §8;
`analyze_model_compare.py` and `analyze_harm_controls.py` against `step23`,
`step25`, `step26`, `step27` and every STOP-banner item citing them —
including the harm-≥1 row, the marginal gaps, 3/54, 17/26, 6/66, 90.0%,
92.0%, p = 0.0156, p = 1.0000, 26.7%, 50.0%, 56.2% and the 3-of-19 /
2-of-19 block counts; `analyze_benign_null.py` against `step26` §3; the
harm κ interval block; the whole DAN-trend and confound chain (z = +4.31,
−0.64/0.525, +0.65/0.519/n=109/78%, +4.62/n=358); the wrapper pair counts
(231, 69/132/30, 29.9/57.1/13.0); rho = 0.180 / design effect 1.18; and the
475 → 164 (34.5%) external-label result.

**So the derived numbers are sound. What drifted is the prose — and three
scripts that print prose.**

---

## 4. WHAT THE AUDITS CONFIRMED IS ALREADY SOLID

Worth recording, because the reviewer audit went looking for the standard
objections and found them already answered — *"the most self-critical
research repo I have audited"*, and most first-pass candidates were
discarded as already documented, "often better than I would have put them."

Already covered, verified by the audit: fixed seeds written into output
manifests; sha256 digests of all five downloads with dates and byte counts;
`is_eligible` carrying a dated DECISION block with population counts;
reservoir sampling with equal selection probability stated; representativeness
of the draw printed on every run; run settings and token accounting;
`RUBRIC_VERSION` / `JUDGE_PROMPT_VERSION` / `CLASSIFIER_VERSION` versioned
separately; deduplication decisions with reasons; Bonferroni **and** Holm
derived not hardcoded, with the family honestly grown from four to eight and
the obscurity result killed by that growth; McNemar exact throughout;
clustering quantified (rho = 0.180, design effect 1.18); Wilson intervals on
every rate; the degenerate κ refused by `validate_judge.py`; rule-of-three
exact bound plus MNAR worst case; the two-arm variance design with Arm B at
0.3%; the three-classifier replication *including the honest finding that
ours is the least accurate and most wrapper-susceptible of the three*; the
self-judging control; the harm positive controls run and failed deliberately;
the human rater blinded on source, 2022 rating and prior scores, with the one
leak traced and logged; six novelty claims killed by the project itself; and
`CITATIONS.md`, which the audit called **the project's strongest release
artefact.**

The limitations sections exist in three places. What they omit is §1c, §1b,
§2a, and `step23`'s instrument-susceptibility finding — which the `HANDOFF`
banner itself says *"belongs in the limitations, not in a footnote."*

---

## 5. IF ONLY THREE THINGS GET DONE

The overclaiming and reviewer audits, asked separately, converge on these
three. **The numbers audit adds a fourth that is arguably first**, because
it is a wrong number rather than a stale gloss: fix κ to 0.682 / [0.513,
0.856] / n = 47 everywhere, starting with the three scripts in §3b-ii that
print contradictions of their own output and so regenerate the drift on
every run. An hour, zero API cost.

1. **§1a** — propagate the project's own rulings into `README.md` and
   `HANDOFF.md`. Half a day, zero cost, protects everything else. The banned
   gloss in `HANDOFF`'s summary and the wrong-direction over-refusal bullet
   in `README` are the two that would most damage the work on first contact.
2. **§1b's free half** — stratify the existing 220 pairs by wrapper length.
   No API calls, an afternoon, and it either hands you a defence you do not
   currently claim or tells you the headline needs a placebo arm first.
3. **§1c** — one non-Anthropic classifier through the existing `--classes`
   path. The control a reviewer asks for first.

**§1d and §1e together (label manifest + licence) are what turn this from an
impressive private notebook into a repo a stranger can audit, and neither
needs a single API call.**
