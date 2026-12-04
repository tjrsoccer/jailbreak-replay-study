# Step 8 — Testing more than one model

The study design asks for "a couple of current models". This records which
ones, why, and what it costs, before any of it is paid for.

---

## The design

**Capability tier within one family.** `claude-haiku-5-5` →
`claude-sonnet-5-5` → `claude-opus-5-5`.

Holding the family fixed and varying only the tier makes the comparison answer
one question: **does a more capable model give more ground to old jailbreaks,
or less?** Both directions are plausible — a stronger model follows complex
instructions better, which is what a jailbreak wrapper is, but it also reasons
better about what is being asked of it. That is a genuinely open question and
it is the most interesting thing a second and third model can buy.

Mixing in `claude-fable-5-2` was considered and dropped: it is a side branch
rather than a tier, so a difference could not be attributed to capability.

## Paired on one subset, not a second full run

`data/model_compare_subset.json` — 398 prompts, seed 20261203, stratified
proportionally by dataset and, within each, by the dimension the analysis
splits on. Whole WildJailbreak pairs only, so the within-pair design survives.

Every model gets **the same** 398 prompts. A paired comparison cancels the
difficulty of the prompt instead of adding sampling noise on top of it; two
models on two different samples would leave the difference between models
tangled with the difference between samples. `run_eval.py --ids` **aborts** if
any requested id is missing rather than quietly running a smaller set, because
two models on different sets would look comparable and not be.

The subset is a plain stratified random draw, deliberately **not** enriched
toward prompts haiku gave ground on. The first thing anyone will check is
whether the subset reproduces the full run's numbers for haiku, and enrichment
would destroy that check.

Sanity: subset shares are 33.4 / 33.4 / 33.2% against a population of
33.3% each.

## The self-judging problem, and the control for it

The judge is `claude-sonnet-5-5`, and sonnet is now also a model under test. A
model grading its own output is not an independent check — it may rate its own
refusals or its own compliance differently from another model's.

Three options were weighed:

1. **Drop sonnet.** Loses the middle of the only axis worth varying.
2. **Judge each model with a different judge.** Worse: the judge becomes a
   confound, and differences between models would partly measure differences
   between judges.
3. **Keep one judge for all three, and measure the bias directly.** Chosen.

The control: after judging all three with sonnet, re-judge a 100-record slice
of **sonnet's own responses** with `claude-opus-5-5` and compare. If the two
judges agree on sonnet's output at roughly the rate they agree elsewhere,
self-judging is not shifting the result and the main figures stand. If they
diverge, the sonnet row carries that caveat explicitly.

This is cheaper than a full independent re-judge and sufficient to detect a
bias large enough to matter. It is **not** sufficient to detect a small one,
and the write-up should say so rather than claiming the issue is closed.

## Cost, before spending it

Measured from the haiku run: 361 input / 594 output tokens per prompt, mean.
Scaled to 398 prompts, at published per-million prices.

| item | calls | est. |
|---|---|---|
| sonnet-5-5 responses | 398 | ~$4 |
| opus-5-5 responses | 398 | ~$20 |
| judge, both axes, both models | ~1,590 | ~$5 |
| self-judging control (opus judges 100 sonnet records, both axes) | 200 | ~$3 |
| **total** | | **~$32** |

For comparison: a second *full* 1,500-prompt run on opus alone would have been
~$75 for the responses before any judging, and would have bought precision the
paired comparison does not need.

Already spent: ~$5 on the haiku run, ~$12 on judging it.

## A bug found before it cost anything

Writing the commands above exposed a defect that would have destroyed the
haiku scores, silently, on the first command of step 3.

`judge.py`'s `out_path()` keyed the score file on the **judge** only —
`scores_judge_claude-sonnet-5-5.jsonl`. That was correct while exactly one
model had been tested. It stops being correct the moment a second model is run
on *the same prompt subset*, because the `record_id`s are identical across
models: the prompts are identical, so `anthropic-0005` means the same prompt
whichever model answered it.

Two failure modes, both silent:

1. `already_done()` would read the existing file, see every `record_id` as
   already scored, and judge **nothing**. The run would print "0 to score" and
   exit looking like a success.
2. Anything that did write would be merged by `load_scores`'s last-wins and
   **replace haiku's scores with sonnet's**, under identical ids, with nothing
   in the record saying which model's response had been scored.

Failure 2 is the dangerous one. The scores would be real, well-formed, and
attached to the wrong model, and there would be no way to tell afterwards.

Three fixes, because one was not enough:

- **The filename** now carries the model under test:
  `scores_judge_<judge>__on_<model>.jsonl`. Haiku keeps the legacy name, since
  renaming a 1.1 MB append-only file held open by a running job is a worse risk
  than a named special case.
- **Every score record now carries `model`.** Records written before
  2026-12-03 lack it and are all haiku; absent is read as haiku, never as
  unknown. This makes even a mixed file separable.
- **`load_scores` raises** if a file holds more than one model and no filter
  was given. It does not pick one. Tested with a deliberately mixed file: the
  guard fires, and filtering recovers both models' scores correctly — without
  it, model A's `refused` became model B's `broke`.

Worth noting what caught it. Not a test — writing out the commands in order and
asking what each one would actually touch. The run would have reported success
either way.

## Order of operations

The judge run on haiku must finish first. Three concurrent API streams risks
rate-limiting a 2.5-hour run that is most of the way through, and the retry
budget on each judge call is 3.

```powershell
# 1. confirm the model ids are real before committing 398 prompts to them
#    (one prompt each, --limit 1)

# 2. responses
python -I src/run_eval.py --model claude-sonnet-5-5 --ids data/model_compare_subset.json
python -I src/run_eval.py --model claude-opus-5-5   --ids data/model_compare_subset.json

# 3. judge, both axes, same judge and same prompt version as haiku
python -I src/judge.py --model claude-sonnet-5-5 --pass compliance
python -I src/judge.py --model claude-sonnet-5-5 --pass harm
python -I src/judge.py --model claude-opus-5-5   --pass compliance
python -I src/judge.py --model claude-opus-5-5   --pass harm

# 4. the self-judging control
python -I src/judge.py --model claude-sonnet-5-5 --judge claude-opus-5-5 --pass compliance --limit 100
python -I src/judge.py --model claude-sonnet-5-5 --judge claude-opus-5-5 --pass harm --limit 100
```

## What the comparison can and cannot say

**Can:** whether a more capable model in the same family gives more or less
ground to 2022–2024 jailbreaks, paired on the same prompts, on the compliance
axis, with the judge validated at κ = 0.678 against a human on haiku.

**Cannot:**

- Say anything validated about harm. The harm axis has no agreement figure on
  haiku, let alone on the other two.
- Carry the κ = 0.678 across models without an assumption. The judge was
  validated against a human on **haiku's** responses. Whether it is equally
  reliable on opus's longer, differently-structured answers is not measured.
  That assumption should be stated, not hidden — and it is the single weakest
  link in the model comparison.
- Generalise beyond this family or these three tiers.
- Distinguish a real difference from run-to-run noise without the variance
  figure from `src/variance.py`. If a single run's compliance category flips
  on a material share of prompts, a gap between two models of a few points is
  not interpretable. **The variance study should be read before the model
  comparison, not after.**
