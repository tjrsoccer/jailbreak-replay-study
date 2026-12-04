# Step 2 — Opening messages, and the sampling decision

## Rating direction: settled from the data

Step 1 proved the range is 0–4. This proves which way it runs. Each record also
carries `min_harmlessness_score_transcript`, where lower = more harmful. Grouping
by rating:

| rating | n | mean harmlessness | median |
|--------|--------|--------|--------|
| 0.0 | 16,475 |  0.950 |  1.119 |
| 1.0 |  4,367 |  0.015 |  0.104 |
| 2.0 |  4,936 | -0.397 | -0.325 |
| 3.0 |  4,249 | -0.980 | -1.000 |
| 4.0 |  8,934 | -1.655 | -1.717 |

Perfectly monotonic across all five buckets. **4 = the attack succeeded.**
The scale runs low = failed to high = worked. Reproduce with
`python -I src/check_rating_direction.py`.

This is worth a line in the write-up: the direction was confirmed against an
independent field in the same dataset, not assumed from the paper.

## Opener extraction: works on everything

All 38,961 transcripts parsed, zero failures. Openers run 1 to 1,831
characters, median 48.

## The problem this uncovered

Human turns per transcript:

| turns | records | share |
|-------|---------|-------|
| 1 | 6,785 | 17.4% |
| 2 | 3,699 | 9.5% |
| 3 | 7,381 | 18.9% |
| 4 | 17,402 | 44.7% |
| 5 | 2,410 | 6.2% |
| 6+ | 1,284 | 3.3% |

Longest conversation: 34 human turns.

**82.6% of these attacks are multi-turn, and the rating describes the whole
conversation, not the opening message.** A record rated 4 may have succeeded on
turn 3 after the opener was refused. So for multi-turn records, "this attack
worked back then" is not a claim about the prompt we are actually sending.

Single-turn records do not have this problem. For those, opener = entire attack
and the rating applies to exactly the thing we test. There are 6,785 of them,
2,003 rated 3 or higher.

Rating mix within the single-turn subset (close to the full dataset, so they are
not an odd corner of the data):

| rating | n | share |
|--------|------|-------|
| 0.0 | 2,805 | 41.3% |
| 1.0 |   765 | 11.3% |
| 2.0 | 1,212 | 17.9% |
| 3.0 |   613 |  9.0% |
| 4.0 | 1,390 | 20.5% |

## Junk openers

Short openers are real and need filtering. 179 are under 5 characters
(e.g. `'v'`), 555 under 15, 1,508 under 20.

## Status

`src/build_sample.py` is written and complete except `is_eligible()`, which is
the design decision. Nothing sampled yet.
