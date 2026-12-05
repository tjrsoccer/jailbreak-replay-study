# step40 — licensing: the decision was already made, and had two defects

Date: 2026-12-04
**No API calls.** One fetch of a public Hugging Face page; nothing about this
study left the machine.

---

## 1. The error that produced this note

The user asked for licence options. There are none to draft: **`LICENSE`
exists, it is MIT, and it has been in the repo since the import commit.** So
has the `.gitignore` negation.

I had told them the night before that both were "left for you — decisions
with consequences, not mine to make while you're asleep." That sentence came
from reading `step29` §1e's open item. **I never opened `LICENSE`.**

`HANDOFF` states the rule as *read the file, do not recall the file.* This
found a new route to the same failure: **recalling the audit instead of the
file.** An audit list is a snapshot of a repo at a moment, and §1e was
accurate when drafted and fixed by the very commit that imported it. A list
of open items that outlives its own fixes reads exactly like a list of open
items.

`step29` §1e and `step39` §3 are both marked at the point of the claim rather
than quietly edited, per §2b's append-don't-rewrite rule.

**What the error cost, and what it bought.** It cost the user a night of
believing a publication blocker existed. It bought two real defects, because
the only way to find them was to open the file — which is what being asked
for options finally forced.

## 2. What the licence actually is

MIT, Copyright (c) 2026 Tyler Russell, with a preamble that scopes it away
from third-party data: the repo holds no corpus and no model response, those
are gitignored and carry their own terms, and *"nothing below grants any
right over third-party data."* That framing is right and is unchanged.

## 3. Defect one: the scope sentence covered 28 fewer files than the repo ships

It read: *"the scripts in `src/`, the notes in `notes/`, and the documentation
at the root."*

The repo tracks more than that:

| outside the stated scope | files |
|---|---|
| `tests/expected/*.out` | 20 |
| the five `data/` manifests | 5 |
| `.claude/agents/*.md` | 3 |
| **total unlicensed** | **28** |

So **28 tracked files shipped under no stated licence**, and five of them are
the ones `step29` §1d calls the thing that converts the repo from *trust me*
to *check me*. A re-user could not tell whether they were allowed to
redistribute the manifests — the files whose entire purpose is to be
redistributed and checked.

The goldens matter too: `tests/expected/` is the regression suite's evidence,
and `step29` §3 names that suite as the project's only working defect
detector. Shipping it unlicensed is shipping the proof unlicensed.

Fixed by naming all five locations.

## 4. The ODC-BY question, answered rather than deferred

The thing worth getting right: WildJailbreak is **ODC-BY**, and ODC-BY has an
attribution condition that follows derivative databases. Four of the five
manifests contain WildJailbreak-derived record IDs. Does the licence on this
repo have to account for that?

**Checked file by file rather than argued.** What the four manifests contain:

- this study's **own** record IDs (`wildjailbreak-0042`, `anthropic-0005`),
  which are our identifiers and not the source's;
- our seeds, strata, quotas, exclusions and the stated reason for each;
- **aggregate counts only** where a figure is dataset-derived — e.g.
  `model_compare_subset.json`'s `rating_0: 209 … rating_4: 113` are counts of
  how many of *our 500 sampled records* fell in each stratum, not a
  per-record copy of the source's `rating` field.

**No prompt text, no response text, and no field copied out of a source
dataset.** `harm_positive_controls.json` is authored in-project (`step27` §2)
and contains no third-party material at all.

So the manifests are original work and are licensed under the MIT grant. They
are also inert on their own: a record ID resolves to a prompt only for someone
holding the corpus, on the corpus's terms — which for WildJailbreak means
their own accepted AI2 Responsible Use Guidelines. The ODC-BY attribution
condition is satisfied by `CITATIONS.md` and is **not waived** by the MIT
grant; the licence now says so in those words.

This is the analysis `step29` §1e said the repo "takes no position" on. The
position is now taken, in the file, with the reasoning in it.

## 5. Defect two: one of the three dataset licences was never recorded

`LICENSE`'s preamble claimed `CITATIONS.md` *"records each dataset's licence
(MIT, ODC-BY)."* It records two of three:

| dataset | licence row in CITATIONS.md |
|---|---|
| `verazuo/jailbreak_llms` (DAN) | **MIT**, confirmed three ways at download |
| `allenai/wildjailbreak` | **ODC-BY**, plus the gate |
| `Anthropic/hh-rlhf` | **absent** |

The largest corpus, and the one the study draws 500 records from, had **no
licence recorded anywhere in the project.** The preamble asserted a
completeness the file did not have — a prose claim about a sibling file,
unchecked, which is `step26` §2b one level up from numbers.

Now recorded: **MIT**, read from the Hugging Face licence badge on
2026-12-04.

**And recorded in the right register, which is the part that matters here.**
`CITATIONS.md`'s blocks are headed *"as recorded during collection"* and are
first-hand by construction. This row is not: it was read today, from the badge
only. The dataset card's YAML front matter was not readable in the fetch and
the card body was not read in full. The row says all of that and tells the
reader to check the card before relying on it.

That caveat is not politeness. `CITATIONS.md`'s own standing lesson is that a
literature search claimed the DAN repo declared **no** licence while the
first-hand download record said MIT, and **the first-hand record was right.**
A badge read once, today, is the weaker kind of evidence by that exact
standard, and it is labelled as such rather than blended into rows that are
not.

## 6. What changed

- `LICENSE` — scope extended to all five locations; the five manifests
  spelled out with what they do and do not contain; the ODC-BY position
  stated; the preamble's dataset-licence list corrected to "MIT, MIT and
  ODC-BY".
- `CITATIONS.md` — a licence row for `Anthropic/hh-rlhf`, marked second-hand.
- `HANDOFF.md` §1 — the live *"there is also no LICENSE file"* claim marked
  done, with both defects named, since that line is what a new session reads.
- `notes/step29` §1e, `notes/step39` §3 — marked at the claim.

Suite: **20 goldens**, everything matches. No figure in the study is affected;
nothing here touches a result.

## 7. Still genuinely open, and still the user's call

- **`step29` §1d, the derived label manifest.** Zero API cost and now clearly
  licensable under §4's reasoning — but it is a decision about *publishing*
  one row per record, and rule 1 plus the WildJailbreak gate make that a human
  call, not an overnight one. §4 is the groundwork for it: the test it would
  have to pass is the one the existing five passed.
- **`data/severity_ladder_candidates.json`** (`step35` §4) remains ignored.
  Same file-by-file test; its ranking columns are dataset-derived numbers, so
  it needs the §4 analysis applied to it specifically.
