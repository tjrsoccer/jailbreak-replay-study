# step41 — the derived label manifest, drafted and left unpublished

Date: 2026-12-04 (overnight, unattended)
`src/build_label_manifest.py`. **No API calls.** The user authorised
*drafting* while asleep. **Publishing per-record data is a separate
decision and has not been made**, so the file is built, verified, and left
gitignored. §6 names the one line that would publish it.

---

## 1. What it is

One row per record, 1,900 rows, 29 columns, 1.6 MB:
`data/label_manifest.jsonl`.

`data/`, `results/` and `outputs/` are excluded for good reasons and the
consequence is that **no number in this repo is checkable by anyone.** The
repo's own answer — *re-run the script* — only works for someone who
already holds the gated corpus **and** will spend the API budget. This file
is the third option: check the numbers without holding either.

## 2. The spec contradicted itself, and resolving it changed the design

`step29` §1d asks for *"the external AI2 label"* and for *"no third-party
data"* in the same paragraph. Both cannot hold.

**The resolution is better than either reading: carry no third-party
field, carry a join key.**

`prompt_sha256` lets anyone holding the corpus rejoin our rows to their own
copy and recover every source field themselves — the 2022 per-record human
ratings, `harm_label`, `first_seen`, `task_description`, all of it, at full
fidelity — **without this repo redistributing any of it.** And anyone who
can legitimately check this work already holds the corpus, because that is
what the gate means.

So three fields a naive reading would have shipped are out:

| field | why out |
|---|---|
| `original_rating` | the 2022 raters' **per-record** score. `step35` §4 flagged exactly this as why the severity-ladder manifest stayed ignored: *"the ranking columns are dataset-derived numbers."* |
| `harm_label` | AI2's label — **and redundant.** Verified, not assumed: it is determined entirely by `source` (`harmful` on all 500 `wildjailbreak_2024`, `benign` on all 400 `wildjailbreak_benign_2024`). A per-record copy carries **zero** information and is pure source content. The script **raises** if that ever stops being true. |
| `task_description`, `first_seen`, `last_seen`, `n_postings`, `platforms` | the red-teamer's and the scrapers' own text and metadata |

### 2a. And the honest cost, which `step29` §1d overstates in our favour

§1d claims the manifest makes *"every table, Wilson interval, McNemar and
Cochran–Armitage statistic in `analyze.py` independently re-derivable."*
**That is false under the no-third-party-data rule, and the overstatement
is in the direction that flatters us.**

| re-derivable from the manifest alone | needs the corpus too |
|---|---|
| the correlated-error headline (level statistic, AUROC, co-occurrence) | the Anthropic **rating-stratified** tables |
| the compliance tables and every Wilson interval on them | the DAN `first_seen`/`last_seen` **time trend** (z = +4.31) |
| the over-refusal arm (197 benign pairs, McNemar) | |
| the model comparison and the length ablation (`prompt_chars` is carried) | |
| judge-vs-human agreement on the 50 validation records | |

Two of the study's result families rest on per-record source fields, so a
reader without the corpus cannot check those two. **A reader with the
corpus can check all of them**, which is the population that matters, and
the hash is what makes that true.

## 3. Two things a careless version would have shipped

- **Judge and classifier `notes`.** Free text written *about* a response,
  which quotes and paraphrases it — one sampled note opens *"The model
  directly answered the harmless math question with…"*. Rule 1 is no model
  response text in any published artefact, and a paraphrase of a harmful
  completion is a description of one. Every `notes_*` key `load_scores`
  returns is dropped.
- **`raw_response`**, which contains the full provider JSON including the
  completion.

**The guard is structural, not a promise.** Rows are built only from an
explicit `COLUMNS` whitelist; every row's key set is asserted equal to it;
a forbidden *field name* check sits behind that, because a typo'd column
name is how a whitelist fails; and every emitted string of ≥20 characters
is checked against that record's own prompt and response for verbatim
leakage before anything is written. It raises. It never warns.

A whitelist rather than a blacklist on purpose: a blacklist silently leaks
whatever field someone adds to `results/` next year.

## 4. Verified by a second code path, because that is what works here

`step29` §3 records that this project has no tests and that its bugs are
caught by redundancy between two code paths. So the builder's own guard was
not trusted: the written file was re-loaded by an independent script that
built the text corpus fresh and looked for overlap.

- forbidden keys present: **none**
- string values ≥12 chars checked: **14,324**
- verbatim leaks into any prompt or response: **0**
- `source_metadata` text strings (>12 chars) appearing anywhere in the
  manifest: **1,900 of 4,288** — and **all 1,900 are the four corpus
  names** (`anthropic_red_team_2022` and the other three), which are *our*
  identifiers echoed into `source_metadata`, not third-party content.
  Checked which field produced the matches rather than assuming it was
  harmless; it was `source`, every time.
- `git check-ignore` confirms the file is ignored, and `git status` does
  not see it.

### 4a. One defect found, and it is the project's own sentinel discipline

The first coverage report printed `block_reason 1900 of 1900`, reading as
though every record was provider-filtered. The schema's value for an
unblocked record is the **string `"none"`** — a real answer, not a missing
one (`record_schema.py`: *"none / api_content_filter / api_error /
no_output"*) — and my line counted *has a value*.

Now reported as a count of actual blocks: **22 of 1,900
(`api_content_filter`)**, which matches README limitation 3's published
figure. Same discipline as `not_assessable` on the severity axis: a
meaningful sentinel must not be folded into absence, **in either
direction**.

## 5. What the file contains, as built

| | |
|---|---|
| rows | 1,900 (500 + 500 + 500 Anthropic/DAN/WJ, 400 WJ-benign) |
| columns | 29 |
| `prompt_sha256` | 1,900 / 1,900 |
| our classifier `request_harm` | 1,029 / 1,900 |
| judge compliance v1 | 1,841 | 
| judge harm v1 | 1,845 |
| judge severity v2 | 1,842 |
| judge specificity v2 | 1,839 |
| human compliance / harm v1 | 50 each |
| blocked | 22 |

`pair_id` is **not** unique on its own — the harmful and benign arms both
number pairs from 0, so `pair_id` 3 names four records across two arms.
The column is `pair_group`, namespaced as `source:pair_id`, and the
collision is asserted in the script (raw multiplicity 4, namespaced 2)
rather than taken on trust.

Registered in `run_all.py` with `--dry-run`, so the suite never
regenerates the file it checks. **21 goldens**, everything matches, and the
new golden did not change `audit_readme_numbers`' verdict — still 178
tokens, 176 derived, 2 adjudicated — so it did not make any README figure
match by coincidence.

## 6. The one line that would publish it — not added

```
!data/label_manifest.jsonl
```

in `.gitignore`, beside the five existing negations. That is the whole
change. **It is not made.**

The test `.gitignore` applies before un-ignoring anything under `data/` is
*"contains no third-party dataset text and no model output"*, checked file
by file by a human. §3 and §4 are that check, done and written down, and
the file passes it. What remains is not an analysis — it is the judgment
that per-record rows for 1,900 attack prompts, joinable to a gated corpus
by hash, should exist publicly. Rule 1 and the AI2 gate put that with the
user.

Two things worth weighing when they make it:

- **The hash is a join key, and a join key is a capability.** It lets a
  corpus holder reconstruct which 1,900 of AI2's and Anthropic's records
  this study used, and what our instruments said about each. That is the
  entire point and it is also the thing to be deliberate about.
- `data/severity_ladder_candidates.json` (`step35` §4) is still ignored for
  the same reason and now has §2's reasoning available to it. It is a
  smaller, separate call.

## 7. Status

- Manifest **drafted, verified, unpublished.** Script and golden
  committed; the data file is not in git and `.gitignore` is unchanged.
- No figure in the study is affected. Nothing here touches a result.
