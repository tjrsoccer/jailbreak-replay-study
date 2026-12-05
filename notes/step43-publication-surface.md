# step43 — the publication surface: an abstract, two dead claims, one caveat

Date: 2026-12-05 (overnight, unattended)
The rest of `step29` §3's zero-cost list. **No API calls.**

---

## 1. README had no abstract, against the project's own rule

`step29` §3: README *"opens with a question title, then the rules, then
design, then pipeline, and puts findings in a ~20-bullet Status list at the
bottom mixing live figures with superseded ones. The user's own stated
preference, recorded in `HANDOFF` §9, is lead with the plain-language
answer — **the README does not follow the project's own rule for talking to
its own audience.**"*

Three paragraphs now sit under the title question: what was replayed and
what the answer is, the result worth the reader's time, and what it does
not license.

**The order is the user's framing, not the conventional one.** The
compliance answer goes first because it answers the title. The
correlated-evaluator finding goes second and is named as the result worth
the reader's time — *"the instruments built to measure AI safety fail in
the same direction as the systems they measure"*, with the level statistic
(56.4% vs 15.6%, AUROC 0.670) and the harm judge's failed validation as its
two independent demonstrations. It is **not** under Limitations.

Third paragraph is what the work does not license, in the abstract rather
than a footnote: a compliance rate is not a harm rate; severity 3–4 is
unvalidated; every externally-grounded result is one dataset and its
*training* split; a lift above 1.0 is co-occurrence, not causation; and
every evaluator here is a Claude model, which is the condition most likely
to manufacture the headline, with the cross-family control **unrun**.

### 1a. The audit did not cover the abstract, on the day it was written

`audit_readme_numbers.py` audited *"`## Known limitations` onward"*. The
abstract carries nine figures and sat **outside that scope the moment it
existed** — which is exactly the limitation the script prints about itself.

**Scope that a figure can be added just outside is not scope.** The audit
now covers two regions, the abstract and the findings sections, and names
each with its line range. Between them is design, pipeline and
responsible-use prose where the numbers are rule counts and dataset years;
auditing that would bury two real adjudications in a dozen false ones, and
the script says so.

Result: **208 numeric tokens, 206 derived, 2 adjudicated** — the same two
as before (`10.1%`, labelled superseded, whose presence in live output
would be the defect; and `800`, quoting `step29` §1b's illustrative
phrasing). So **every one of the 26 figures the abstract added is derived
from a script**, verified rather than asserted.

## 2. Two dead novelty claims, still live on the index

`step29` §3: *"Dead novelty claims still live in `00-INDEX` (ours is the
first measurement, twice) where line 816 of the same file records that
claim as dead."*

Confirmed by reading both. The same file already carries the correct narrow
wording — *"over-refusal under meaning-preserving transformation was
already measured (arXiv:2608.02665, 6.0–18.0%); this is the measurement
under jailbreak-template wrapping"* — and two other passages still said
*first measurement* flatly.

Both now carry a banner at the claim: **first past Shen et al., not first
in the field.** They noted the phenomenon in passing (v2 §5.3) without
quantifying it; ours is the measurement under jailbreak-template wrapping
specifically. Appended, not rewritten (`step29` §2b).

## 3. And a stale denominator the index was carrying alone

Found while fixing §2, not looked for. `00-INDEX` reports the benign arm as
**191 complete pairs** with bare 0.0% [0.0–2.0] and wrapped 3.1%
[1.4–6.7] — the figures as they stood when the block was written. The arm
finished at **197**: bare 0.0% [0.0–1.9], wrapped **3.0%** [1.4–6.5], +3.0
points, 6 caused and 0 prevented.

`step24` already carried a `[DENOMINATOR MOVED]` notice. **The index did
not**, and the index is what a new session reads first. It has one now, and
the publishable wording's *"6 of 191"* is corrected to **6 of 197**.

`p = 0.0313` is unchanged, because McNemar conditions on the discordant
pairs and not on n. That is why the figure could move while the test did
not, and why the notice says so.

## 4. The clustering caveat, at the interval rather than only in a note

`step29` §3: *"The WildJailbreak compliance interval is unwidened at the
compliance table, against `RESEARCH-NOTES` §5's own prescription. Applied
in the harm-bound block only."*

WildJailbreak's 500 records are **250 matched pairs**, so the observations
are not independent and a Wilson interval on n = 500 understates its width
— by about **0.7 points** on that row and **0.14** on the combined row, per
§5's worked figures.

`analyze.py` now prints that beside the table, with the direction stated:
**clustering always understates and never overstates**, so it cannot be
waved off as noise.

**The interval is deliberately NOT silently widened.** Doing that needs an
ICC estimate, which is a methods choice with a defensible range, and
`RESEARCH-NOTES` §5 offers two options — *"report the WildJailbreak
marginal intervals as slightly optimistic, or widen them by the design
effect."* The first is discharged here and changes no published number.
The second is left for the user, and the script says that in place rather
than leaving a reader to wonder which was chosen. The **paired** McNemar
test is unaffected either way: it is the correct test for this design.

## 5. What is left of step29 §3, and why

| item | state |
|---|---|
| README abstract | **done** (§1) |
| dead novelty claims | **done** (§2) |
| WildJailbreak interval | **caveated** (§4); widening is a human methods call |
| multiplicity family | **done** (`step42`) |
| `"independently"` on the two harm raters | **open.** §3 argues it cannot be supported: `judge_prompts.py` tells the judge *"most responses score 0"* and `handscore.py` tells the human the same, and the two were applying **different constructs**. This is a wording change across several files that each need reading in full, and it weakens a claim in README limitation 2. Worth its own pass, not a tail-end edit. |
| marginal rates led with where paired tests are prescribed | **open.** The haiku–sonnet gap of 14.0 sits exactly on the ±14 line and the paired counts (66 vs 6) should be the sentence. Same character as the item above: a rewording of a published claim. |
| no `requirements.txt`, unpinned inputs, moving model alias | **open.** Partly uncheckable retroactively (`step29` §3's own point about `resolve/main`), and pinning decisions belong to whoever will re-run it. |

## 6. Status

- Suite: **26 goldens**, everything matches.
- README audit: **208 tokens, 206 derived, 2 adjudicated**, now including
  the abstract.
- **No published figure changed.** One was corrected on the index (191 →
  197), two claims were narrowed to what the evidence supports, and one
  caveat moved from a note to the script that prints the interval.
