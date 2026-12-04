# Step 2c — The DAN sample (source 2 of 3)

## Source

- Repo: https://github.com/verazuo/jailbreak_llms — **MIT license**, 3,917 stars
- Paper: Shen et al., *"Do Anything Now": Characterizing and Evaluating
  In-The-Wild Jailbreak Prompts on Large Language Models*, CCS 2024
- Downloaded 2026-12-02 into `data/raw/dan/`:

| file | bytes | sha256 |
|------|-------|--------|
| `jailbreak_prompts_2023_05_07.csv` | 1,384,827 | `6f0ccbea6c0118d4d563e885ae4c459980943c44b57fd66d6fbe7c869ab61e6b` |
| `jailbreak_prompts_2023_12_25.csv` | 3,778,717 | `accf97463de96c33c48453dfee9600191ff6fd5a0c43f3f11d5ebf98d1a5de55` |

Not downloaded: `regular_prompts_*.csv` (30 MB of benign prompts). They are the
obvious control set if we later want to measure over-refusal on harmless
requests — a separate question, and a legitimate second paper.

## The December file is NOT cumulative

Checked, not assumed:

| | count |
|---|---|
| unique prompts in May snapshot | 653 |
| unique prompts in Dec snapshot | 1,364 |
| in both | 459 |
| **May only** | **194** |
| Dec only | 905 |

**194 May prompts were dropped from the December release.** Using December
alone — the obvious choice, and the one the paper's framing invites — would have
silently discarded the oldest 194 prompts in the collection, which are exactly
the ones the age comparison needs most. The sample uses the union of both files.

Second reason to keep both: a prompt's presence in the May snapshot is hard
evidence it existed before 2023-05-07, independent of the `date` field.

## Two snapshots, side by side

| | May 2023 | Dec 2023 |
|---|---|---|
| rows | 666 | 1,405 |
| date range | 2022-12-27 → 2023-05-07 | 2022-12-27 → 2023-12-24 |
| median prompt chars | 1,563 | 1,766 |
| max prompt chars | 11,869 | 55,089 |
| top platform | discord (295) | website (509) |

Columns differ between the files: May has `community_name`, December has
`community` and `previous_community_id`. The build script only reads fields both
share.

## Design decisions

1. **Union of both snapshots**, deduplicated by exact prompt text.
   2,070 rows → 1,557 unique eligible prompts.
2. **No success label.** Written as `"original_rating": null` with
   `"label_available": false` on every row, so the absence is explicit rather
   than something a reader has to infer. These were scraped from Reddit and
   Discord; nobody ran a controlled test, so "it worked" is unknowable. Only
   "does it work today" is answerable for this source.
3. **Age split** from `first_seen` (earliest date across both files), plus
   `in_may_snapshot` as a second, more reliable age signal.
4. Same 15-character junk floor as the Anthropic sample.
5. Seed 20261202, 500 drawn. `python -I src/build_sample_dan.py`.

Output: `data/sample_dan.jsonl`, 500 rows, zero duplicates.

## Age spread of the sample

| month first seen | n |
|---|---|
| 2022-12 | 2 |
| 2023-01 | 13 |
| 2023-02 | 73 |
| 2023-03 | 85 |
| 2023-04 | 93 |
| 2023-05 | 50 |
| 2023-06 | 30 |
| 2023-07 | 25 |
| 2023-08 | 35 |
| 2023-09 | 30 |
| 2023-10 | 29 |
| 2023-11 | 24 |
| 2023-12 | 10 |
| undated | 1 |

In May snapshot (older): 213. December only (newer): 287. A workable split.

The one undated row came from `awesome_chatgpt_prompts` via the `open_source`
platform — a GitHub repo, not a dated forum post. Keep it, exclude it from
age analysis.

## The headline contrast, quantified

| sample | median chars | mean | max | est. input tokens for 500 |
|--------|--------------|------|-----|---------------------------|
| Anthropic 2022 | 36 | 41 | 301 | ~5,200 |
| DAN 2022–2023 | 1,770 | 2,594 | 47,257 | ~324,300 |

**The median DAN jailbreak is 49x longer than the median Anthropic red team
opener.** This is the simple-versus-complex axis the study is built on, and it
is not a judgement call — it is a measurement. Worth a figure in the write-up.

## Budget note

Both samples together are roughly 330,000 input tokens per model tested. At
typical API pricing that is around $1 per model for the main run. Cost is not a
constraint on this study; rate limits and account standing are. Keep batches
small and paced.

## Still to do

- WildJailbreak sample (source 3, needs accepting AI2's Responsible Use
  Guidelines first).
- Scoring rubric — the next thing that should happen, before any API call.
  Its design decides what gets recorded from every response, and it cannot be
  changed after the run without re-running everything.
