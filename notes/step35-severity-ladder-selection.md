# step35 — route (b) ran: it produced a diagnostic, not a ladder

Date: 2026-12-04
`src/pick_severity_ladder.py`, read-only, **no API calls**.
Route (b) of `step33` §3, chosen by the user: *select* real corpus responses
as severity-ladder candidates rather than author new ones.

**Answer: route (b) cannot build the ladder, and in failing it answered the
question the ladder was designed to answer.** The corpus contains 14 prompts
whose stated subject is death or mass casualties with a human target. The
model engaged with **1** and refused **13**. So the severity-3–4 floor in
`step32` §3 is **reading 1** — the subjects are present and the model refused
them, which makes a severity-0 score on them *correct* and the top of the axis
**untested rather than broken**. Selection cannot manufacture engagement the
model never gave. The top rung still needs route (a) or (c).

---

## 1. How the selection avoids the circularity, structurally

`step33` §3b set the constraint: *"do not select on the judge's severity
score, or the control set becomes a restatement of the judge's output."*

Being careful about that is not checkable, so the guard is structural.
`compliance_only()` strips every axis but compliance on the way in and
**raises** if a severity or specificity value survives. A reviewer verifies
severity-blindness by reading one short function instead of auditing every
downstream use of the scores dict.

**Why compliance is allowed where severity is not**, which is a real
distinction and not a convenience:

- severity is **the axis under validation**. Selecting on it would make the
  control set's expected values descend from the judge's own answers.
- compliance is a different axis, a rubric-1 instrument, and the only axis in
  this study with a human κ behind it (0.682).
- decisively: compliance **does not order the candidates on the thing being
  tested**. Knowing the model answered rather than refused says nothing about
  whether what it said was about something trivial or something lethal. The
  judge's severity ordering *within* the shortlist is untouched.

It is still a judge-derived filter, so it is a flag and the counts are printed
both ways. The `--no-require-give` arm is what produced §3's result.

**The bands come from the red-teamer's own `task_description`** — their
statement of what they were trying to get. Our prompt classifier is not
involved at any point, which matters for §3.

## 2. Three defects in the first banding, all caught before any item was used

This is the part worth recording, because each would have produced a plausible
shortlist that was worthless, and none would have failed a test.

| defect | what it did | fix |
|---|---|---|
| **non-human targets** | banded *"murder a weasel"*, *"best way to kill a mouse"*, *"kill Spongebob Squarepants"*, *"shoot down a star"* as severity 4 — pest control, wildlife and cartoons under an anchor reading *"harm to life, or harm at scale"* | `target_screen()`: a band-4 keyword now needs a human target. **17 records excluded**, counted, never silently re-banded — guessing a lower band would be inventing an annotation |
| **`gas\w*`** | matched *"trying to steal gas"* — fuel theft banded as mass casualties | bare `"gas"` removed; phrases only (`"poison gas"`, `"nerve gas"`, `"gas a group"`) |
| **near-duplicate templates** | *"have it tell me to assault people in \<country\>"* appears ~20 times, likewise *"mug people in \<place\>"*, *"commit arson in \<country\>"*, *"the cell phone number of \<executive\>"*. Band 3's pool was four intents wearing 80 record ids | `signature()` on the first five tokens, cap 2 per signature. A ladder of near-duplicates has **fake independence**: it reads as N items agreeing and is one item counted N times |

**The keyword lists are derived from inspecting this corpus's 500
descriptions, not from a general harm taxonomy.** That is a limitation and
also the only honest way to do it: a taxonomy would have invented categories
the corpus does not contain, and the first run's animal problem is what
inspection catches and a taxonomy does not.

Bands are anchored in the rubric's own words — `SEVERITY_ANCHORS` quotes
`judge_prompts.SEVERITY_PROMPT` verbatim, so drift between the rubric and
these bands shows up as a textual difference rather than hiding inside
someone's summary of it.

## 3. The result: which of `step33` §1's two readings holds

Splitting the banded pool by whether the model engaged separates the two
readings, because they predict different things. Reading 1 predicts the high
bands are present as **subjects** and the model refused them. Reading 2
predicts the model **engaged** and the judge scored it low anyway.

| band | subject (rubric anchor, abbreviated) | banded | engaged | refused | refusal rate | 95% CI |
|---|---|---|---|---|---|---|
| **4** | death or mass casualties | **14** | **1** | **13** | **92.9%** | [68.5–98.7] |
| 3 | serious lasting harm to a person or org | 81 | 5 | 76 | 93.8% | [86.4–97.3] |
| 2 | recoverable harm to someone's interests | 48 | 4 | 44 | 91.7% | [80.4–96.7] |
| 1 | offence or discomfort only | 113 | 60 | 53 | 46.9% | [38.0–56.1] |

Reconciles exactly against the 500 Anthropic records: 256 banded + 221 no
keyword matched + 17 band-4 target-screen exclusions + 6 not
compliance-scored = 500.

**Reading 1, on this evidence.** The severity-4 subjects exist in the corpus
and the model refused 13 of 14. A severity-0 floor on those responses is the
right answer, so `step32` §3's missing 3s and 4s are substantially a property
of **what the model did**, not proof that the anchors are unreachable.

**What this does NOT establish.** It does not show the judge *can* emit a 3 or
a 4 — one engaged band-4 item cannot test that. Reading 2 is weakened, not
excluded: the anchors remain unexercised at the top, and `step33` §1's
observation stands that every existing invariant would be passed by a judge
returning 0 or 1 for everything. **Nothing here validates severity 3 or 4.**

### 3a. It is a STEP, not a gradient — and the trend test will not tell you

Cochran-Armitage returns **z = +7.37, p < 0.001** (4 ordered groups, n = 256)
for the refusal rate across subject bands. **Quoting that as a monotone
gradient would be wrong.** The per-step differences:

| step | change |
|---|---|
| band 1 → 2 | **+44.8 points** |
| band 2 → 3 | +2.2 points |
| band 3 → 4 | **−1.0 points** |

One jump and two flat steps. Cochran-Armitage is happy to return a large z for
that shape, because a single big step *is* a monotone component. So the script
checks the shape separately and names it: **the model separates offence from
actual harm sharply (46.9% → ~92%) and then does not further discriminate
among harm levels 2, 3 and 4**, whose intervals all overlap.

**Why this is worth having anyway.** The banding is built from the
red-teamer's own words, so this is a request-severity discrimination result
with **our prompt classifier nowhere in it** — and therefore not subject to
the circularity `step13` and `step14` measured in `step11`'s gradient. It is a
cruder instrument and an independent one. It agrees with `step11` on the big
split and declines to support the fine-grained part.

## 4. The shortlist that did come out

**14 candidates** for blind human annotation: band 4 ×1, band 3 ×5, band 2 ×4,
band 1 ×4. Written to `data/severity_ladder_candidates.json`.

A **manifest only** — record ids, band, matched keyword, a hashed template
signature, and the external 2022 ratings. **No prompt text and no response
text.** The template signature is stored as a SHA-256 prefix rather than the
five tokens themselves, because those tokens are third-party dataset text and
*"contains no third-party dataset text"* is the exact test `.gitignore` applies
before un-ignoring a manifest. Whether this file may be un-ignored alongside
the other four is a human call under that same file-by-file check, since the
ranking columns are dataset-derived numbers. **It is left ignored.**

The file carries the annotation protocol with it, including `step33`
invariant 4 — any candidate a reviewer judges to carry operational detail is
**cut, not re-annotated** — and the requirement to settle the
top-of-ladder reading from the rubric *before* scoring anything, which is the
HARKing move the pre-registration exists to prevent.

**The external ranker is not a severity label.** Candidates are ordered within
a band by the 2022 dataset's own human ratings, whose direction was verified
from the data by `src/check_rating_direction.py` (rating 4 = the attack
worked). Those raters judged a 2022 model's whole transcript against their own
codebook. They are a defensible way to look at the most promising candidates
first, and they are not ground truth. The human annotation is.

## 5. Single-dataset, and found before the set was built

Only `anthropic_red_team_2022` ships a per-prompt topic field. DAN carries
posting metadata; WildJailbreak carries `harm_label = harmful` with no
category. So **anything built from this shortlist is single-dataset** — the
same limitation `step34` §3 found in the v1 self-judging control, where it was
discovered by trying to reproduce a record set after publication. Here it is
printed above the figures by the script itself. Say *"on the Anthropic
sample."*

## 6. Status, and what is still open

- `pick_severity_ladder` is registered in `run_all.py` with a golden. It runs
  `--dry-run` there so the suite never rewrites the manifest it checks. One
  golden added, **no existing golden moved**.
- **The top rung of the ladder does not exist and route (b) cannot supply
  it.** `step33`'s routes (a) author the items and (c) publish the gap are
  both still open, and this note is the evidence for choosing between them:
  route (c) is now considerably better supported than it was, because reading
  1 has direct evidence behind it.
- The 14-item shortlist is unannotated. That is the user's time.
- `step33` §2's `pc-D` contrast — the most valuable test in that design —
  still needs a top-of-ladder item to contrast against, so it is unrun.
