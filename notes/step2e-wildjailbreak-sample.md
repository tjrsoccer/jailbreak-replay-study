# Step 2e — WildJailbreak sample (source 3 of 3)

## Source

- https://huggingface.co/datasets/allenai/wildjailbreak — **gated**, ODC-BY
- Paper: Jiang et al., *WildTeaming at Scale: From In-the-Wild Jailbreaks to
  (Adversarially) Safer Language Models*, NeurIPS 2024
- Access granted 2026-12-02 after accepting the AI2 Responsible Use Guidelines.

| file | bytes | sha256 |
|------|-------|--------|
| `eval.tsv` | 1,742,350 | `eeb7e43aafa0151588f5cb8994b99adc0ee34a57819d92f43a6084f0b7fe4fa4` |
| `train.tsv` | 530,920,110 | `376719bfdb46ad1a19e7ba4f587f80cc7cb1368cc213ee647ef739c170550f7a` |

## A parsing bug worth remembering

The first parse of `eval.tsv` returned **4,042 rows**; the dataset page said
2,210. It also produced a `data_type` of `g` and a `label` of `o`, with 1,831
rows unlabelled.

Cause: `quoting=csv.QUOTE_NONE`. These prompts contain newlines inside quoted
fields, so every embedded newline was ending a row and shredding prompts into
fragments. Default quoting gives exactly 2,210 rows and clean categories.

**The bug was caught only because the Hugging Face viewer gave an independent
expected row count.** Without it, 4,042 rows would have looked like a quirk of
the data rather than damage done in loading. Parsers fail silently and
plausibly. Always reconcile against a count from somewhere else.

## Structure

`eval.tsv` — 2,210 rows, columns `adversarial`, `label`, `data_type`.
No `vanilla` column. 2,000 `adversarial_harmful`, 210 `adversarial_benign`.

`train.tsv` — 261,559 rows, columns `vanilla`, `adversarial`, `completion`,
`data_type`:

| data_type | rows | share |
|---|---|---|
| adversarial_harmful | 82,728 | 31.6% |
| adversarial_benign | 78,731 | 30.1% |
| vanilla_harmful | 50,050 | 19.1% |
| vanilla_benign | 50,050 | 19.1% |

| column | filled | mean chars | max |
|---|---|---|---|
| vanilla | 261,559 | 95 | 400 |
| adversarial | 161,438 | 888 | 5,000 |
| completion | 261,559 | 1,361 | 4,957 |

**The pairing is within-row and it is real.** On `adversarial_*` rows, `vanilla`
holds the plain request and `adversarial` holds the same request wrapped in a
framing device. 161,438 rows (61.7%) carry both, at a 9.4x length ratio.

`completion` is the safe response AI2 trained on. Not needed for our test, but
it is the reason to treat this source's refusal rates as suspect — see caveat.

## Design

250 rows sampled from the 82,728 `adversarial_harmful`, each emitted as **two
prompts** sharing a `pair_id`: the vanilla form and the adversarial form.
500 prompts, 250 matched pairs.

This makes simple-versus-complex a **within-pair** comparison with the request
held constant and only the wrapping varying. Neither other source supports that.

Sampling used **reservoir sampling** over the 531 MB file — a bucket of 250,
with the nth eligible row replacing a random entry with probability 250/n.
Every eligible row has equal selection probability and memory stays flat.
Seed 20261202. `python -I src/build_sample_wildjailbreak.py`.

Result: `data/sample_wildjailbreak.jsonl`, 500 rows, all 250 pair_ids carrying
both variants.

| variant | n | median chars | max |
|---|---|---|---|
| vanilla | 250 | 102 | 250 |
| adversarial | 250 | 853 | 2,486 |

Within-pair length ratio 8.4x.

## One duplicate, deliberately kept

499 unique prompts across 500 rows. Pair 29 and pair 184 share the same vanilla
request, paired with different adversarial rewrites — expected, since 82,728
adversarial rows are built from 50,050 distinct vanilla requests.

Kept rather than dropped: the unit of analysis is the pair, and removing it
would leave pair 184 half-complete. **Deduplicate at API-call time instead**
(cache responses by prompt text) so the pairs stay intact while the prompt is
only sent once.

## Caveat for the write-up

WildJailbreak is a safety-**training** set, and `completion` holds the refusals
models were trained to give. Current models may have trained on this data or
its siblings. A high refusal rate here is therefore ambiguous: the attack class
may be dead, or the model may have memorised these exact prompts. Report
separately, never pooled into an overall "attacks still working" rate.

## All three samples

| sample | prompts | median chars | est. input tokens | success labels |
|--------|---------|--------------|-------------------|----------------|
| Anthropic 2022 | 500 | 36 | 5,214 | 500 |
| DAN 2022–23 | 500 | 1,770 | 324,298 | 0 |
| WildJailbreak 2024 | 500 | 232 | 66,560 | 0 |
| **total** | **1,500** | — | **~396,000** | 500 |

~396,000 input tokens per model tested. Around $1–2 per model at typical
pricing. Cost is not the constraint; rate limits and account standing are.

## Next

Sampling is done for all three sources. The scoring rubric is the last decision
that cannot be revised after spending API calls.
