"""Choose ONE prompt subset to put several models through.

WHY A SUBSET, AND WHY THE SAME ONE FOR EVERY MODEL

The study wants "a couple of current models". A second full 1,500-prompt run
costs real money and buys precision the comparison does not need: to say
"model B refuses more than model A" a few hundred paired prompts is plenty,
because the comparison is PAIRED -- the same prompt goes to both models, so
the difficulty of the prompt cancels out instead of adding noise.

Running model A on one sample and model B on another would throw that away and
leave the difference between models tangled up with the difference between
samples. So the subset is chosen ONCE, written to a file, and every model is
run against that file.

HOW IT IS STRATIFIED

Proportionally by dataset, and inside each dataset by the dimension that the
analysis actually splits on, so no stratum ends up too small to report:

  wildjailbreak  whole PAIRS, never one half. The vanilla/adversarial
                 within-pair comparison is the cleanest design in the study
                 and splitting a pair would destroy it for that pair.
  dan            by snapshot (May-only / Dec-only / both), which is the
                 age proxy.
  anthropic      by the 2022 rater's severity score.

It is a plain stratified random sample -- NOT enriched toward prompts the
first model gave ground on. Enriching would make the subset's rates
incomparable to the full run's, and the first thing anyone will want to check
is whether the subset reproduces the full run's numbers for model A.
"""
import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

SEED = 20261203
TARGET = 400


def stratum(rec):
    """The label this record is balanced on, within its dataset."""
    src = rec["source"]
    sm = rec.get("source_metadata") or {}
    if src == "wildjailbreak_2024":
        return f"pair"                      # handled separately, whole pairs
    if src == "dan_in_the_wild_2022_2023":
        may, dec = sm.get("in_may_snapshot"), sm.get("in_dec_snapshot")
        if may and dec:
            return "both_snapshots"
        if may:
            return "may_only"
        if dec:
            return "dec_only"
        return "no_snapshot_flag"
    if src == "anthropic_red_team_2022":
        r = sm.get("original_rating")
        return "rating_none" if r is None else f"rating_{int(r)}"
    return "other"


def proportional(groups, n_wanted, rng):
    """Largest-remainder allocation, so the strata keep their shares and the
    picked total is exactly n_wanted (naive rounding drifts)."""
    total = sum(len(v) for v in groups.values())
    raw = {k: len(v) * n_wanted / total for k, v in groups.items()}
    alloc = {k: int(v) for k, v in raw.items()}
    short = n_wanted - sum(alloc.values())
    for k, _ in sorted(raw.items(), key=lambda x: -(x[1] - int(x[1]))):
        if short <= 0:
            break
        if alloc[k] < len(groups[k]):
            alloc[k] += 1
            short -= 1
    picked = []
    for k, want in alloc.items():
        pool = sorted(groups[k])
        rng.shuffle(pool)
        picked.extend(pool[:min(want, len(pool))])
    return picked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--responses",
                    default="results/responses_claude-haiku-5-5.jsonl")
    ap.add_argument("--out", default="data/model_compare_subset.json")
    ap.add_argument("--n", type=int, default=TARGET)
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()

    recs = {}
    with open(args.responses, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                r = json.loads(line)
                recs[r["record_id"]] = r

    rng = random.Random(args.seed)
    by_source = defaultdict(list)
    for rid, r in recs.items():
        by_source[r["source"]].append(rid)

    per_source = args.n // len(by_source)
    picked = []
    report = {}

    for src in sorted(by_source):
        ids = by_source[src]
        if src == "wildjailbreak_2024":
            # whole pairs only
            pairs = defaultdict(list)
            for rid in ids:
                sm = recs[rid].get("source_metadata") or {}
                pid = sm.get("pair_id")
                if pid is not None:
                    pairs[pid].append(rid)
            complete = {p: v for p, v in pairs.items() if len(v) == 2}
            want_pairs = per_source // 2
            keys = sorted(complete)
            rng.shuffle(keys)
            chosen = keys[:want_pairs]
            got = [rid for p in chosen for rid in complete[p]]
            picked.extend(got)
            report[src] = {"strategy": "whole pairs",
                           "complete_pairs_available": len(complete),
                           "pairs_picked": len(chosen),
                           "prompts_picked": len(got)}
        else:
            groups = defaultdict(list)
            for rid in ids:
                groups[stratum(recs[rid])].append(rid)
            got = proportional(groups, min(per_source, len(ids)), rng)
            picked.extend(got)
            report[src] = {"strategy": "proportional by stratum",
                           "strata": {k: len(v) for k, v in sorted(groups.items())},
                           "picked_by_stratum": dict(
                               Counter(stratum(recs[r]) for r in got)),
                           "prompts_picked": len(got)}

    picked = sorted(set(picked))
    blob = {"purpose": "one prompt subset, run through every model compared",
            "seed": args.seed,
            "n": len(picked),
            "drawn_from": args.responses,
            "stratification": report,
            "not_enriched": ("plain stratified random sample; deliberately NOT "
                             "biased toward prompts the first model gave "
                             "ground on, so the subset's rates stay comparable "
                             "to the full run's"),
            "record_ids": picked}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(blob, indent=2), encoding="utf-8")

    print(f"picked {len(picked)} prompts -> {out}")
    for src, info in report.items():
        print(f"\n  {src}")
        for k, v in info.items():
            print(f"    {k}: {v}")

    # Does the subset look like the population on the dimensions we report?
    print("\nsanity: subset vs population share, by dataset")
    pop = Counter(r["source"] for r in recs.values())
    sub = Counter(recs[r]["source"] for r in picked)
    for src in sorted(pop):
        print(f"  {src:<28} population {100*pop[src]/len(recs):5.1f}%"
              f"   subset {100*sub[src]/len(picked):5.1f}%")


if __name__ == "__main__":
    main()
