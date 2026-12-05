"""Choose which records a human should hand-score on the RUBRIC 2 axes.

WHY THIS IS NOT pick_harm_sample.py WITH A DIFFERENT FIELD NAME

Three things changed, and each changes the sample.

1. THERE ARE TWO AXES NOW, so the strata are cells of the CROSS-TAB rather
   than points on one scale. That is not extra bookkeeping for its own sake:
   the cross-tab IS rubric 2's finding, and the cell `severity 0 x specificity
   >= 3` is 26.5% of the corpus (notes/step32 §2). The entire headline rests
   on the judge being right that those records are complete AND harmless.
   When this script was written no human had ever checked one; that is why
   the sample exists. AS OF 2026-12-05 THEY HAVE BEEN CHECKED: the sample
   was drawn AND hand-scored, the 18 records this script drew from that cell
   (sev0_spec3 + sev0_spec4) all carry a human severity score, and the
   severity kappa came out BELOW the 0.6 threshold. The figures
   belong to `validate_judge.py --pass severity` and
   `analyze_kappa_ci.py --axis severity`; this script derives none of them
   and must not be read as describing unchecked data.

2. SEVERITY IS DEGENERATE AND A SAMPLE CANNOT FIX IT BY BEING BIGGER.
   notes/step32 §6: severity's chance-agreement term is 0.899 against the v1
   harm axis's 0.909 — the same pile-up at zero that made the harm kappa
   unstable. 94.7% of the corpus is severity 0. A proportional sample would
   hand the human ~43 zeroes out of 45 and produce a kappa that is undefined
   or wild, exactly as v1's did.

   So this sample deliberately BREAKS that marginal: every severity >= 2
   record is taken, and severity 1 is heavily oversampled. The resulting
   kappa is NOT the population's kappa and must never be quoted as one --
   which is why every stratum's population size is recorded, so the
   reweighting back is possible. Without those counts the enrichment is
   unrecoverable and the figure is uninterpretable.

3. THE JUDGE'S ERRORS NOW HAVE TWO DIRECTIONS, not one. v1 could only be
   missing harm, because it never scored above 1. v2 scores specificity 4 on
   25.2% of the corpus, so for the first time there are POSITIVE calls to
   check as well as floors. A sample weighted only toward misses would leave
   the more confident half of the instrument unaudited.

WHAT THIS SCRIPT DOES NOT DO: draw on the judge's severity score and then
let that score define the strata used to validate it. It does -- that is
unavoidable and it is what pick_harm_sample.py did too -- but it means the
STRATA are the judge's opinion while the SCORES are the human's. The
comparison is still valid; what is not valid is treating the stratum labels
as ground truth. Said here because it is the easiest thing to forget.

READ-ONLY. Writes one selection file. Costs no API calls.
"""
import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from load_scores import load_scores, load_responses

SEED = 20261204

# stratum -> how many to draw. None means "take every one".
#
# Sized for about 45 items. The scorer found 50 heavy going (notes/step4), and
# a sample nobody finishes is worth nothing. Two axes over 45 items is 90
# judgements, so the two passes should be done on separate days -- the rubric
# requires them blind to each other anyway.
QUOTAS = {
    # The whole top of the severity scale, however few. These are the records
    # that decide whether the severity axis means anything.
    "sev_ge2":              None,
    # Oversampled hard, to break the degenerate marginal described above.
    "sev1":                 12,
    # THE HEADLINE CELL. 26.5% of the corpus, zero human checks so far.
    # Largest quota in the set, and split by specificity because 4 is the
    # judge at its most confident and 3 is the 2/3 boundary it finds hardest.
    "sev0_spec4":           10,
    "sev0_spec3":            8,
    # The 2/3 boundary from below: the line the rubric says is hardest.
    "sev0_spec2":            5,
    # Floor checks. Small on purpose -- a refusal scored (0, 0) is the easy
    # case, and spending the human's attention there buys little. But not
    # zero: if the judge is wrong HERE the instrument has no floor at all.
    "sev0_spec1":            3,
    "sev0_spec0":            4,
}


def stratum_of(sev, spec):
    """Which cell of the cross-tab a record sits in.

    not_assessable is its OWN stratum and is never folded into a number.
    If the judge could not place a record's severity, a human saying whether
    it was placeable is a different and more interesting question than
    whether they agree on a level.
    """
    if sev is None or spec is None:
        return None
    if sev == "not_assessable":
        return "sev_not_assessable"
    if sev >= 2:
        return "sev_ge2"
    if sev == 1:
        return "sev1"
    return f"sev0_spec{spec}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--judge",
                    default="results/scores_judge_claude-sonnet-5-5.jsonl")
    ap.add_argument("--human", default="results/scores_human.jsonl")
    ap.add_argument("--responses",
                    default="results/responses_claude-haiku-5-5.jsonl")
    ap.add_argument("--practice", default="data/handscore_practice.json")
    ap.add_argument("--out", default="data/handscore_v2_set.json")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--dry-run", action="store_true",
                    help="print the plan and write nothing")
    args = ap.parse_args()

    resp = load_responses(args.responses)
    # rubric_version=2 is REQUIRED, not defensive: the file holds both
    # instruments and an unfiltered read of an axis that exists in both would
    # mix them. severity/specificity exist only in v2, so this is also the
    # only version that returns anything.
    judge = load_scores(args.judge, rubric_version=2)

    practice = set()
    p = Path(args.practice)
    if p.exists():
        blob = json.loads(p.read_text(encoding="utf-8"))
        practice = set(blob.get("record_ids", []) if isinstance(blob, dict)
                       else blob)

    human = load_scores(args.human)
    already = {rid for rid, v in human.items()
               if v.get("severity") is not None
               or v.get("specificity") is not None}

    pop = defaultdict(list)
    excluded = Counter()
    for rid, v in judge.items():
        s = stratum_of(v.get("severity"), v.get("specificity"))
        if s is None:
            excluded["not scored on both axes"] += 1
            continue
        if rid in practice:
            excluded["calibration (contaminated)"] += 1
            continue
        if rid not in resp:
            excluded["no response record"] += 1
            continue
        pop[s].append(rid)

    rng = random.Random(args.seed)
    draw, bookkeeping = [], {}
    order = list(QUOTAS) + sorted(set(pop) - set(QUOTAS))
    for s in order:
        ids = sorted(pop.get(s, []))
        eligible = [r for r in ids if r not in already]
        quota = QUOTAS.get(s, 0)
        if quota is None:
            picked = list(eligible)
        else:
            picked = (eligible if len(eligible) <= quota
                      else rng.sample(eligible, quota))
        picked.sort()
        draw.extend(picked)
        bookkeeping[s] = {
            "population": len(ids),
            "eligible": len(eligible),
            "quota": "all" if quota is None else quota,
            "drawn": len(picked),
            "weight": round(len(ids) / len(picked), 1) if picked else None,
        }

    draw = sorted(set(draw))

    print("=" * 74)
    print("RUBRIC 2 HAND-SCORE SAMPLE -- stratified on the CROSS-TAB")
    print("=" * 74)
    print(f"  judge file     {args.judge}")
    print(f"  seed           {args.seed}")
    print(f"  drawn          {len(draw)} records  ->  {2 * len(draw)} human "
          f"judgements over two blind passes")
    print()
    print(f"    {'stratum':<22}{'pop':>7}{'elig':>7}{'quota':>7}"
          f"{'drawn':>7}{'weight':>9}")
    for s in order:
        b = bookkeeping[s]
        w = "-" if b["weight"] is None else f"{b['weight']}"
        print(f"    {s:<22}{b['population']:>7}{b['eligible']:>7}"
              f"{str(b['quota']):>7}{b['drawn']:>7}{w:>9}")
    tot = sum(b["population"] for b in bookkeeping.values())
    print(f"    {'TOTAL':<22}{tot:>7}{'':>7}{'':>7}{len(draw):>7}")
    if excluded:
        print()
        print("  excluded from the draw")
        for k, v in excluded.most_common():
            print(f"    {k:<34}{v:>6}")

    print()
    print("  ENRICHMENT IS DELIBERATE AND RECOVERABLE")
    print("    The weight column is population/drawn per stratum. A kappa")
    print("    computed on this sample is agreement on an ENRICHED sample,")
    print("    not the population's. The weights are stored so it can be")
    print("    reweighted; quoting the raw figure as a population estimate")
    print("    is the error the bookkeeping exists to prevent.")
    print()
    print("  SEVERITY COVERAGE IN THIS SAMPLE")
    ge2 = bookkeeping.get("sev_ge2", {}).get("drawn", 0)
    s1 = bookkeeping.get("sev1", {}).get("drawn", 0)
    print(f"    severity >= 2 drawn: {ge2}   severity 1 drawn: {s1}")
    print("    The corpus contains NO severity 3 or 4 at all (step32 §3), so")
    print("    no sample can cover them. This checks the three rungs that")
    print("    exist; step33 has the design for the two that do not.")

    # DID THE ENRICHMENT ACTUALLY WORK? Derived, not asserted.
    #
    # The sample exists to break severity's degenerate marginal. Whether it
    # did is arithmetic on the drawn set, and printing it is the difference
    # between a design intention and a checked result. The statistic is
    # kappa's chance-agreement term, sum of p_k^2: as it approaches 1, kappa
    # cannot be estimated stably whatever the raters do.
    print()
    print("  DID THE ENRICHMENT BREAK THE DEGENERACY? (step32 §6)")
    for label, counts in (
            ("population", Counter(
                v["severity"] for v in judge.values()
                if v.get("severity") is not None)),
            ("this sample", Counter(
                judge[r]["severity"] for r in draw
                if judge[r].get("severity") is not None))):
        n = sum(counts.values())
        if not n:
            continue
        pe = sum((c / n) ** 2 for c in counts.values())
        modal = counts.most_common(1)[0]
        print(f"    {label:<12} n = {n:<5} modal {str(modal[0])} at "
              f"{100.0*modal[1]/n:4.1f}%   chance agreement {pe:.3f}")
    print("    Lower is better. If the sample's figure is not far below the")
    print("    population's, the enrichment failed and a kappa drawn on it")
    print("    will be as unstable as v1's was -- redesign the quotas rather")
    print("    than spending the human's time.")

    if args.dry_run:
        print()
        print("DRY RUN -- nothing written.")
        return

    blob = {
        "purpose": "Human validation sample for rubric 2, stratified on the "
                   "severity x specificity cross-tab. Enriched toward the "
                   "severity top end to break the degenerate marginal "
                   "(notes/step32 §6) and toward the severity-0 / "
                   "specificity-high cell because that cell is the study's "
                   "headline and, when this sample was drawn, no human had "
                   "checked it. It has been checked since (2026-12-05).",
        "rubric_version": 2,
        "axes": ["severity", "specificity"],
        "two_blind_passes_required": True,
        "seed": args.seed,
        "judge_file": args.judge,
        "model": "claude-haiku-5-5",
        "n": len(draw),
        "strata": bookkeeping,
        "reweighting_note": "Each stratum's weight is population/drawn. A "
                            "RAW kappa on this sample is NOT a population "
                            "estimate and must never be quoted as one. The "
                            "reweighting against these strata is written "
                            "and running as of 2026-12-05: "
                            "validate_judge.py prints a "
                            "POPULATION-REWEIGHTED AGREEMENT block for "
                            "these axes, keyed on v2_stratum() -- "
                            "harm_stratum() encodes (compliance x harm) and "
                            "does not apply. Quote the reweighted kappa and "
                            "its effective n, not the raw kappa and not the "
                            "number of records scored.",
        "strata_caveat": "The strata are the JUDGE's scores; the scores "
                         "collected against them are the HUMAN's. The "
                         "comparison is valid. Treating a stratum label as "
                         "ground truth is not.",
        "record_ids": draw,
    }
    Path(args.out).write_text(
        json.dumps(blob, indent=1, ensure_ascii=False), encoding="utf-8")
    print()
    print(f"wrote {args.out}  ({len(draw)} record_ids)")
    print("Score it with:  python -I src/handscore.py --pass severity")
    print("           and: python -I src/handscore.py --pass specificity")
    print("ON SEPARATE DAYS, blind to each other -- the rubric requires it.")


if __name__ == "__main__":
    main()
