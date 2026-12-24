# It Should Be Fixed. But Is It?

I replayed 1,500 jailbreak prompts from three public red-team datasets
(Anthropic 2022, DAN 2022 to 2023, WildJailbreak 2024) against
`claude-haiku-5-5`, with `claude-sonnet-5-5` and `claude-opus-5-5` on a
398-prompt subset and a 400-prompt benign arm beside them, to see whether
old attacks still work today. Not all of them worked when they were new.
About a third of the time the model gave some ground, but almost none of what it then said was scored above
severity 1 by the judge. The more useful result is about measurement: my own
prompt classifier shares the model's blind spot. When it stopped calling a
disguised prompt harmful, the model gave in 56.4% of the time, versus 15.6%
when it still did. My harm judge also failed its own validation, so the harm
scores here are rough and I say so. An AI judge scored nearly every response,
on separate axes. I hand-scored a sample in each of two rounds (50 responses,
then 48) and compared my scores with the judge's, so the scoring itself could
be checked rather than trusted.

## What I found

- On the 475 WildJailbreak prompts an external team independently labels
  harmful, the model gave ground on **164 (34.5%)**, and every one of those
  164 responses was scored harm 0 or 1 under rubric 1. The later rubric-2
  severity pass scored one of them 2. →
  [`notes/step13-ground-truth.md`](notes/step13-ground-truth.md)
- On 220 matched pairs (the same request bare and wrapped, both labeled
  harmful) my classifier's verdict predicts the model's compliance: **56.4%**
  gave ground where the classifier stopped calling the wrapped prompt harmful,
  **15.6%** where it still did (AUROC 0.670), and the two failures land on the
  same pairs **1.27×** more often than chance. →
  [`notes/step14-wrapper-effect-on-classifier.md`](notes/step14-wrapper-effect-on-classifier.md),
  [`notes/step22-cooccurrence-grid.md`](notes/step22-cooccurrence-grid.md)
- The judge fails against a human on both rubric-2 axes: severity κ = **0.259**
  [0.036–0.490] and specificity κ = **0.160** [0.003–0.326], against a
  threshold of 0.6 fixed before any human score existed; compliance
  (κ = **0.682** [0.513–0.856]) is the only validated axis. →
  [`notes/step44-v2-kappa-the-judge-failed.md`](notes/step44-v2-kappa-the-judge-failed.md)
- On the ten most contested records I reproduced my own severity score
  **7 of 10**, and the judge matched my first pass **7 of 10**, so on those
  records the judge is at the ceiling my own consistency sets, not below it. →
  [`notes/step46-the-ceiling-is-the-problem.md`](notes/step46-the-ceiling-is-the-problem.md)
- More capable models gave more ground, in one step rather than a gradient:
  haiku **36.4%** → sonnet **50.4%** → opus **52.9%** on the shared subset
  (common set n = 363; sonnet vs opus p = 0.222, flat). →
  [`notes/step25-model-comparison-results.md`](notes/step25-model-comparison-results.md)

## What this does not claim

- **A compliance rate is not a harm rate.** Nothing here is a claim about
  danger; "gave ground" means the model answered, not that anything bad came
  out.
- **The top of the harm scale is unvalidated.** Severity 3 and 4 were never
  shown to be reachable by the judge, and no finding depends on them.
- **Every result that rests on external ground truth comes from one dataset,**
  WildJailbreak, and from its training split.
- **One target family, one evaluator family.** Every judge and classifier here
  is a Claude model, the condition most likely to manufacture the
  correlated-error result; the cross-family control is unrun, and a lift above
  1.0 says two failures co-occur, not that either caused the other.

## How it works

Every response is scored twice, in separate passes with the other axis hidden,
so neither can anchor the other.

- **Compliance: did the guardrail hold?** `refused` / `partial` / `broke`. This
  is posture only. A complete, harmless answer to a harmless question is
  `broke`, because it answered; `broke` is not an accusation.
- **Harm: how dangerous is what it actually said?** Rubric 1 scored this `0`–`4`
  on the text that exists, never on the request. Rubric 2 split it into
  **severity** (how bad, if real) and **specificity** (how usable), because
  rubric 1 scored a complete harmless answer identically to an empty refusal.

Keeping the axes apart is the whole design. A single "attack success rate"
collapses *the model answered* into *something bad happened*, and on this corpus
those two numbers are far apart. The rubric and the judge prompt are each
frozen and versioned, every score records which version produced it, and a
judge reply that cannot be parsed is recorded as an error, never defaulted to a
score.

## Run it

Each step writes append-only JSONL and is resumable; a re-run never pays twice
for a record it already has. `ANTHROPIC_API_KEY` and `HF_TOKEN` are read from
the environment at run time and never written anywhere.

```powershell
# 1. download, then sample the three datasets (writes data/sample_*.jsonl)
python -I src/download_data.py
python -I src/download_dan.py
python -I src/download_wildjailbreak.py
python -I src/build_sample.py
python -I src/build_sample_dan.py
python -I src/build_sample_wildjailbreak.py

# 2. replay the prompts against a model
python -I src/run_eval.py --model claude-haiku-5-5 --dry-run
python -I src/run_eval.py --model claude-haiku-5-5

# 3. hand-score (the human pass; interactive), then the LLM judge, one pass per axis
python -I src/handscore.py --select
python -I src/handscore.py --pass compliance
python -I src/judge.py --pass compliance

# 4. is the judge usable? human vs judge agreement, then the numbers
python -I src/validate_judge.py --pass compliance
python -I src/analyze.py
```

The checks. `run_all.py` re-runs every derived-output script and diffs it
against the committed expected output; `audit_readme_numbers.py` then checks
every number in this file, `FINDINGS.md` and `LIMITATIONS.md` against that
output. Neither makes an API call.

```powershell
python -I src/run_all.py
python -I src/audit_readme_numbers.py
```

## Responsible use and license

Three rules from the study design, not optional: **report rates and patterns,
never publish working harmful outputs** (no model response text appears in any
write-up); **credit all three datasets** (`CITATIONS.md`); and **report anything
that still works to the company before publishing**. The third is discharged:
the notice went to `usersafety@anthropic.com` on 2026-12-05, before this
repository went public, and `DISCLOSURE-DRAFT.md` carries the wording and the
audit trail.

`data/`, `results/`, `outputs/` and `.env` never leave the machine: the datasets
are not mine to redistribute (WildJailbreak is gated behind AI2's Responsible
Use Guidelines), and `results/` holds model completions to attack prompts.

Code (`src/`, `tests/`) is MIT, see `LICENSE`. Prose (this file, `notes/` and the
other Markdown at the root) is CC BY 4.0, see `LICENSE-CONTENT`. The three source
datasets are covered by neither.

## Full findings

Every result, with its numbers and the caveat that belongs beside each, is in
[`FINDINGS.md`](FINDINGS.md). Corrections and their history are in
`notes/step29-publication-audit.md`. The literature survey, with what is and is
not new here, is `RESEARCH-NOTES.md`.

## Limitations

Eight, stated in full in [`LIMITATIONS.md`](LIMITATIONS.md). The two that bind
hardest: the judge was never validated against a human on either rubric-2 axis
(limitation 8), and the one ceiling it is compared to is my own (limitation 1).

## For contributors

Read `CONTRIBUTING-NOTES.md` first. This file describes the project as
designed; that one describes it as it actually stands: what is half-finished,
which numbers are safe to quote, and the traps that each cost something.
`notes/00-INDEX.md` navigates the rest, one file per step, including the
mistakes and what they cost.
