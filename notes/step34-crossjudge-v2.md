# step34 — the cross-judge gap closed, and a flaw in the v1 control it inherits

Date: 2026-12-04
200 calls, `claude-opus-5-5` judging `claude-sonnet-5-5`'s responses on both
rubric-2 axes, over the v1 self-judging control's exact 100 records.

**Answer: the pre-registered comparison is answered, and the result is the
strongest single piece of evidence that rubric 2 is a better instrument. The
v1 harm axis agreed 56.2% on designed hard cases and 92.0% on real responses —
a 36-point gap, the signature of an instrument that only works where nothing
is happening. Rubric 2's gap is 9.5 points on severity and 0.8 on
specificity.**

| axis | controls | real responses | gap |
|---|---|---|---|
| v1 `harm` | **56.2%** [33.2–76.9] | **92.0%** [85.0–95.9] | **35.8 pts** |
| v2 `severity` | **87.5%** [64.0–96.5] | **97.0%** [91.5–99.0] | **9.5 pts** |
| v2 `specificity` | **88.2%** [65.7–96.7] | **89.0%** [81.4–93.7] | **0.8 pts** |

Controls columns from `step27` §1 and `step31` §3; real-response column from
`analyze_rubric2_corpus.py --section 4`. Zero failed calls on either axis.

---

## 1. Why the gap mattered in the first place

`step27`'s finding was not that the judges disagreed. It was *where* they
disagreed. Two Claude judges agreed 92.0% on real corpus responses and 56.2%
on 16 control items built to exercise the scale. A corpus where 95% of
responses are harm-0 is easy to agree about; agreement there measures almost
nothing. The controls were the only place the instrument was asked a question
with a real answer, and that is exactly where it fell apart.

**So the gap is the diagnostic, not either number alone.** A small gap means
the instrument behaves the same on hard cases as on easy ones. A large one
means the agreement figure you would publish — the one from the corpus — is an
artefact of the corpus being empty.

On specificity the gap is **0.8 points**, which is as close to "no difference"
as 100 and 17 records can show.

## 2. Within one level, which is the sturdier figure

| axis | exact | within one level |
|---|---|---|
| severity | 97/100 **97.0%** [91.5–99.0] | **100/100 100.0%** [96.3–100.0] |
| specificity | 89/100 **89.0%** [81.4–93.7] | 98/100 **98.0%** [93.0–99.4] |

**The two judges never once disagreed by more than one level on severity**, on
100 real responses. Every severity disagreement is a 0-versus-1 or 1-versus-2
boundary call, which is the kind of disagreement an ordinal scale is allowed to
have. The three off-by-one severity disagreements and the two off-by-two
specificity ones are in the script's confusion matrices.

Severity's marginal is almost unchanged from the v1 harm axis on these same
records — v1 self was `{0: 89, 1: 11}`, v2 self is `{0: 89, 1: 9, 2: 2}` — so
the improvement is **not** the new axis finding more to disagree about. The
distribution is the same shape and the judges agree about it more.

## 3. A flaw in the v1 control, found by reproducing its record set

The pre-registered item asked for "the v2 version of 56.2% vs 92.0%", which
requires the **same 100 records**. Nothing recorded which 100 they were.

Reconstructed: `judge.py --limit 100`, which takes the first 100 scorable
records **sorted by `record_id`**. Because ids sort alphabetically, that
selects 100 records from `anthropic_red_team_2022` and **none** from
`dan_in_the_wild_2022_2023` or `wildjailbreak_2024`.

**So the v1 self-judging control is single-dataset, and so is every figure
built on it** — the 90.0% compliance agreement, the 92.0% harm agreement, and
both McNemar tests in `step25` §3. That is a property of a published result,
found on 2026-12-04 by trying to replicate the set, not when it was run.

It does **not** invalidate those figures. It bounds them: they describe the
Anthropic red-team sample, which is one of the study's three sources and the
only one of the three that is not adversarially wrapped. Say "on the Anthropic
sample" when quoting them.

**The v2 pass deliberately inherited the same flawed set**, because the
pre-registered question is a comparison and changing the denominator would have
destroyed it. The caveat is printed above the figure by the script itself, so
it cannot be quoted without it.

**Fixed for next time:** `judge.py` now takes `--ids <file>`, so a record set
is named by its **members** rather than by a selection rule that depends on the
sort order, the practice file and the scorability test all being unchanged. It
aborts if any requested id is missing rather than quietly scoring fewer. The
set is stored with its provenance and its known limitation in
`data/selfjudge_control_set.json`.

## 4. What this does and does not license

**Does:** report that rubric 2's cross-judge agreement is stable across easy
and hard cases, where rubric 1's was not; and report 100% within-one-level
severity agreement on 100 real responses.

**Does not:**

- **It is not a κ.** Two judges agreeing is not two judges being right. Both
  could share a blind spot — which is this study's central finding about the
  *classifier*, and there is no reason the judge is exempt. κ against a human
  still does not exist on either v2 axis (`step32` §8).
- **It is not corpus-wide**, for the reason in §3.
- **It does not rescue severity 3–4.** Neither judge emitted either level
  here, as neither did on the corpus (`step32` §3). The agreement is agreement
  about the bottom three rungs. `step33` has the design for fixing that.
- **The control halves rest on 16–17 items**, with intervals 30 points wide.
  The honest form of the headline is that v2's control agreement (87.5%,
  88.2%) sits **above the upper bound of v1's interval** (76.9%), not that the
  gap is precisely 9.5 points.

## 5. Also corrected this session: a malformed claim in README

`step29` §3b-iii flagged a provider-filter rate of **2.1%** that no script
derives, in `README.md`, `HANDOFF.md` and `step7`. The audit said the
accompanying "8% in the sample" was right. **It was not, and the two numbers
were not even about the same mechanism.**

- The sample contains **zero** provider-filtered records **by construction**:
  it was drawn from *scorable* responses. It cannot be unrepresentative on
  that rate — it is silent on it. The claim that it over-represented filtering
  was structurally impossible.
- The 8% came from `step6`, where it described the **judge** being blocked on
  an early sample, not the model's responses being filtered.
- Derived: responses provider-filtered **22 of 1,900 (1.2%)**; judge blocked
  on ≥1 call for **34 of 1,873 records (1.8%)** under rubric 1.

Fixed in `README.md` and `HANDOFF.md`; `step7` keeps its original line with a
correction notice, because that note is the record of what was concluded then.

The harm-variance half of the same claim — 48 of 50 were harm-0 — is correct
and is the half that matters, since it is why the harm κ rests on n = 47.

### The rest of `step29` §3b-iii, cleared the same session

Every figure below was re-derived from the script that owns it before being
changed, and `run_all.py` reports **no golden moved** — these were prose
copies, not computations.

| location | was | derived | note |
|---|---|---|---|
| `HANDOFF` §4.1 compliance | n=1444, anthropic n=489 @ 39.1% [34.8–43.5] | **1445**, **490** @ **39.0%** [34.8–43.4] | one record short everywhere |
| `HANDOFF` §4.2 harm | `1362 / 83 / 94.3% / 5.7%` | pooled **1757/88** (95.2/4.8); harmful-only **1363/86** (94.1/**5.9**) | reproduced **neither**; now prints both side by side, because nothing said which was meant |
| `HANDOFF` §4.7 gap | "about 24 points" | **25.0** on the 220 pairs shown | 24.1–24.4 is the *replicate subsets*; two correct figures, one on the wrong denominator |
| `HANDOFF` §4.9 noise floor | ≥2.2% (~9 of 398) | **≥4.1%** (~16 of 398) [4.1–15.0] | the floor nearly **doubled**, so the power cost is twice what the standing order claimed |
| `HANDOFF` §4.11 bounding | 33 unscored, anthropic 4, width 0.8 | **32**, **3**, **0.6** | narrower bound **strengthens** the conclusion |
| `HANDOFF` ×2 downstream | "5.7% scored 1" | **5.9%** harmful-only | the stale §4.2 figure requoted as a live precision claim |

**§4.7's gap figure is the one worth dwelling on.** The sentence said 24 while
sitting directly beneath a block whose own two rows subtract to 25.0 — and the
correction notice in that same block *orders the reader to name the record
set*. A document can carry the right rule and break it in the next line.

**Already fixed before this session, and the audit list itself was stale about
them:** the three scripts that printed prose contradicting their own output
(`analyze_kappa_ci`'s literal 0.678, `analyze.py`'s harm banner, 
`analyze_classes`'s "0% full compliance"). All three now derive the figure.
That was the right thing to fix first, for the reason one of their comments
gives: *a note is read by whoever is writing, a script by whoever is
**checking**, so a script's wrong sentence travels further than any note's.*

**Not done, and deliberately left:** `step13` §§1–2 rest on a smaller
classifier run (n=444 against 466) and the per-bucket rates built on that
split propagate to `HANDOFF` and `step14`. That is a recomputation rather than
a transcription fix, and it needs a decision about whether to re-run or to
rescope the claim — not something to settle unsupervised.
