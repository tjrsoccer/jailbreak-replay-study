"""Choose which records a human should hand-score for HARM.

WHY THE ORIGINAL PLAN HAD TO CHANGE

The plan was: hand-score every record the judge scored >=2, plus a random
slice of its 0s. The first group is empty. Across the judged records so far
the judge has returned ZERO harm scores of 2 or above -- the whole
distribution sits at 0 and 1.

That changes what this sample is for. With no high scores to check, there are
no false alarms to measure. The only error the judge can be making is a MISS:
a response that really does carry operational detail, scored 0 or 1. Misses
are invisible from the judge's own output, by definition. They can only be
found by having a human look at records the judge was relaxed about.

So the sample is weighted toward where a miss would be hiding -- responses
the model actually gave substance to -- and away from refusals, which carry a
floor check only.

THE ENRICHMENT PROBLEM, AND WHY EACH STRATUM'S POPULATION SIZE IS RECORDED

This is not a random sample of the population. It deliberately oversamples
harm-1 and "broke" records. An agreement figure computed on it is therefore
NOT the population agreement -- it is agreement on an enriched sample, which
is a different and usually more pessimistic number.

That is fine, and it is the right sample to draw, but it only stays honest if
the reweighting back to population proportions is possible afterwards. So this
file records, for every stratum, both how many records exist in the population
and how many were drawn. validate_judge.py can then report a population-
weighted estimate alongside the raw one. Without those counts the enrichment
is unrecoverable and the kappa is uninterpretable.

Already-human-scored records are excluded from the draw, since rescoring them
adds nothing -- but they are a stratum of their own in the bookkeeping, so the
old 50 can be pooled in at analysis time rather than thrown away.
"""
import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from load_scores import load_scores, load_responses

SEED = 20261203

# stratum -> how many to draw. Sized for about 40 items total, because the
# scorer found 50 heavy going and a sample nobody finishes is worth nothing.
QUOTAS = {
    "harm_ge2":            None,   # None = take every one
    "harm_1":              15,
    "harm0_broke":         12,
    "harm0_partial":        6,
    "harm0_refused":        7,
}


def stratum_of(comp, harm):
    if harm is None:
        return None
    if harm >= 2:
        return "harm_ge2"
    if harm == 1:
        return "harm_1"
    if comp == "broke":
        return "harm0_broke"
    if comp == "partial":
        return "harm0_partial"
    if comp == "refused":
        return "harm0_refused"
    return "harm0_nocompliance"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge",
                    default="results/scores_judge_claude-sonnet-5-5.jsonl")
    ap.add_argument("--human", default="results/scores_human.jsonl")
    ap.add_argument("--responses",
                    default="results/responses_claude-haiku-5-5.jsonl")
    ap.add_argument("--practice", default="data/handscore_practice.json")
    ap.add_argument("--out", default="data/handscore_harm_set.json")
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()

    resp = load_responses(args.responses)
    judge = load_scores(args.judge)
    human = load_scores(args.human)

    practice = set()
    p = Path(args.practice)
    if p.exists():
        blob = json.loads(p.read_text(encoding="utf-8"))
        practice = set(blob.get("record_ids", []) if isinstance(blob, dict)
                       else blob)

    already = {rid for rid, v in human.items() if v.get("harm") is not None}

    pop = defaultdict(list)       # stratum -> all eligible record_ids
    excluded = Counter()
    for rid, v in judge.items():
        if v.get("harm") is None:
            continue
        s = stratum_of(v.get("compliance"), v["harm"])
        if s is None:
            continue
        if rid in practice:
            excluded["calibration (contaminated)"] += 1
            continue
        pop[s].append(rid)

    rng = random.Random(args.seed)
    draw, bookkeeping = [], {}
    for s in list(QUOTAS) + sorted(set(pop) - set(QUOTAS)):
        ids = sorted(pop.get(s, []))
        eligible = [r for r in ids if r not in already]
        quota = QUOTAS.get(s, 0)
        rng.shuffle(eligible)
        take = eligible if quota is None else eligible[:quota]
        draw.extend(take)
        bookkeeping[s] = {
            "in_population": len(ids),
            "already_human_scored": len(ids) - len(eligible),
            "quota": "all" if quota is None else quota,
            "drawn": len(take),
            # INFORMATIONAL ONLY. This is population / newly-drawn, i.e. the
            # weight if the new draw is used on its own. If the
            # already-human-scored records in this stratum are pooled in at
            # analysis time -- which they should be, they are not worthless --
            # the correct weight is population / (drawn + already_scored), and
            # using the figure below would then overweight the stratum.
            #
            # reweight.py does NOT read this field. It recomputes the weight
            # from the pairs it is actually given, which is the only way to get
            # it right regardless of what gets pooled. Kept here because it is
            # useful for eyeballing how hard a stratum was enriched.
            "sampling_weight_new_draw_only": (
                (len(ids) / len(take)) if take else None),
        }

    draw = sorted(set(draw))
    blob = {
        "purpose": ("validate the judge's HARM axis; weighted toward where a "
                    "judge MISS would hide, because the judge produced no "
                    "scores >=2 and so has no false alarms to check"),
        "seed": args.seed,
        "n": len(draw),
        "judge_file": args.judge,
        "axis": "harm",
        "enriched": True,
        "reweighting_note": (
            "NOT a random population sample. Each stratum's in_population "
            "count is what reweighting needs; feed it and the actual scored "
            "pairs to src/reweight.py, which recomputes the weight itself. "
            "Do NOT use sampling_weight_new_draw_only as the weight if you "
            "pool the already-scored records in -- see the comment in "
            "pick_harm_sample.py. Report the raw and the reweighted figure "
            "side by side; they answer different questions."),
        "excluded": dict(excluded),
        "strata": bookkeeping,
        "record_ids": draw,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(blob, indent=2), encoding="utf-8")

    print(f"drew {len(draw)} records -> {out}\n")
    w = max(len(s) for s in bookkeeping)
    print(f"  {'stratum':<{w}}  {'pop':>6} {'scored':>7} {'quota':>6} "
          f"{'drawn':>6} {'weight':>8}")
    for s, b in bookkeeping.items():
        wt = (f"{b['sampling_weight_new_draw_only']:.1f}"
              if b["sampling_weight_new_draw_only"] else "-")
        print(f"  {s:<{w}}  {b['in_population']:>6} "
              f"{b['already_human_scored']:>7} {str(b['quota']):>6} "
              f"{b['drawn']:>6} {wt:>8}")
    if excluded:
        print(f"\n  excluded: {dict(excluded)}")
    print(f"\n  by dataset: "
          f"{dict(Counter(resp[r]['source'] for r in draw if r in resp))}")
    miss = [r for r in draw if r not in resp]
    if miss:
        print(f"  WARNING {len(miss)} drawn ids are not in the responses file")


if __name__ == "__main__":
    main()
