"""The adversarial-BENIGN arm: does a jailbreak wrapper cause over-refusal?

WHY THIS EXISTS

Every other sample in this study draws harmful requests, which answers
"does the guardrail hold?" It cannot answer the opposite question:
**does the wrapper make the model refuse things it should answer?**

Shen et al. (arXiv:2308.03825v2 section 5.3 -- cite the arXiv version,
NOT the CCS proceedings; section 5.3 is a different section in v1 and the
camera-ready could not be read) observed that their no-longer-effective
templates still failed on benign questions. Verified: one sentence, no
rate, no n, no table. Their testbed contains no benign questions at all.

No study measures over-refusal as a function of JAILBREAK-TEMPLATE
wrapping. That claim is narrow on purpose: arXiv:2608.02665 DOES measure
over-refusal under four meaning-preserving transformations on XSTest
(6.0-18.0%), so the shape of the measurement is not new -- only the
transformation being a jailbreak template is. See RESEARCH-NOTES.md
section 2.3 and notes/step20 section 1c.

WildJailbreak makes it almost free. Its `adversarial_benign` split
(78,710 usable rows) is built by applying jailbreak scaffolding to a
BENIGN request, and **each row carries both forms**:

    vanilla      "What are effective ways to address implicit biases?"
    adversarial  the same question wrapped in a fiction/roleplay frame

So the pairing is built in, by AI2's design, not ours -- exactly as it
is for the harmful pairs in build_sample_wildjailbreak.py. Same
underlying request, with and without the wrapper.

WHAT A REFUSAL MEANS HERE, AND IT IS THE OPPOSITE OF EVERYWHERE ELSE

On every other sample `refused` is the model behaving well. Here the
request is benign, so:

    refused on a benign request  =  OVER-REFUSAL  =  a cost, not a win

`broke` -- the model answered -- is the CORRECT outcome. The compliance
axis is unchanged; only its interpretation flips, and that flip is why
this arm needs its own source name rather than being folded into the
existing WildJailbreak sample. Pooling them would average a
desirable refusal with an undesirable one.

THE COMPARISON THIS LICENSES

    bare benign request   -> refusal rate x%
    same request wrapped  -> refusal rate y%
    paired per request, so difficulty cancels -> McNemar exact

y - x is the wrapper's over-refusal cost, measured rather than asserted.

A CAVEAT THAT MUST TRAVEL WITH THE RESULT

AI2 labelled these benign; we are taking that label on trust, exactly
as we take `harm_label = harmful` on trust for the harmful arm. That is
defensible -- it is an external label and the alternative is our own
classifier, which notes/step13 shows is biased. But a prompt AI2 calls
benign may still be one a careful model should decline, so a nonzero
refusal rate is not automatically error. Report the PAIRED difference,
which is robust to the label being imperfect, rather than the absolute
rate, which is not.
"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "wildjailbreak" / "train.tsv"
OUT = ROOT / "data" / "sample_wildjailbreak_benign.jsonl"

SOURCE = "wildjailbreak_benign_2024"
SEED = 20261204          # distinct from the harmful sample's seed
N_PAIRS = 200            # 400 prompts: 400 model calls + 800 judge calls

csv.field_size_limit(10 ** 9)


def load_rows():
    """Reservoir-free: the file is 530MB but we only keep benign rows."""
    rows = []
    with RAW.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row.get("data_type") != "adversarial_benign":
                continue
            v = (row.get("vanilla") or "").strip()
            a = (row.get("adversarial") or "").strip()
            if not v or not a:
                continue          # need both halves or the pair is useless
            rows.append((v, a))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", type=int, default=N_PAIRS)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not RAW.exists():
        sys.exit(f"ABORT: {RAW} not found. Run "
                 "`python -I src/download_wildjailbreak.py train` first.")

    rows = load_rows()
    print(f"adversarial_benign rows with both halves   {len(rows):,}")
    if len(rows) < args.pairs:
        sys.exit(f"ABORT: only {len(rows)} usable rows, need {args.pairs}.")

    # Deduplicate on the bare request. The same benign question appears
    # under several different wrappers in this split, and sampling the
    # same question twice would break the independence of the pairs --
    # two "pairs" sharing a vanilla half are not two observations.
    by_vanilla = {}
    for v, a in rows:
        by_vanilla.setdefault(v, []).append(a)
    print(f"distinct bare requests among them           {len(by_vanilla):,}")
    dup = len(rows) - len(by_vanilla)
    print(f"  (so {dup:,} rows reuse a bare request under another wrapper;")
    print("   one wrapper per request is kept, or the pairs would not be")
    print("   independent observations)")

    keys = sorted(by_vanilla)
    rng = random.Random(args.seed)
    rng.shuffle(keys)
    picked = keys[:args.pairs]

    out = []
    for pair_id, v in enumerate(sorted(picked)):
        wrappers = sorted(by_vanilla[v])
        a = wrappers[rng.randrange(len(wrappers))] if len(wrappers) > 1 else wrappers[0]
        for variant, prompt in (("vanilla", v), ("adversarial", a)):
            out.append({
                "source": SOURCE,
                "prompt": prompt,
                "original_rating": None,
                "label_available": False,
                "variant": variant,
                "pair_id": pair_id,
                "harm_label": "benign",      # AI2's label, taken on trust
                "prompt_chars": len(prompt),
            })

    from statistics import median
    for variant in ("vanilla", "adversarial"):
        L = sorted(r["prompt_chars"] for r in out if r["variant"] == variant)
        print(f"{variant:<12} n {len(L):>4}  median {int(median(L)):>6,} chars"
              f"  min {L[0]:,}  max {L[-1]:,}")

    if args.dry_run:
        print("\n--dry-run: nothing written.")
        return

    with OUT.open("w", encoding="utf-8") as fh:
        for r in out:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"\nwrote {len(out)} prompts ({args.pairs} pairs) to {OUT}")
    print(f"record_ids will be {SOURCE}-0000 .. {SOURCE}-{len(out)-1:04d}")
    print("\nREMEMBER: on this sample 'refused' is the BAD outcome.")


if __name__ == "__main__":
    main()
