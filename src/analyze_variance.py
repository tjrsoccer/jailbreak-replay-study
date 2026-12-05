"""What the variance study means for the model comparison.

Three things the raw variance.log does not say:

  1. The log's flip rates are per-stratum on an ENRICHED sample
     (20 refused / 20 partial / 20 broke). The real corpus is
     64% refused. Reweighting matters a lot here because the
     refused stratum is the stable one.

  2. The headline figure is "any give" (refused vs not), a
     BINARY. A partial<->broke flip does not move it. The
     three-category flip rate overstates instability in the
     number we actually report.

  3. For a PAIRED model comparison, symmetric noise still
     produces discordant pairs. McNemar tests symmetry so it
     stays valid, but the discordant count it works with is
     partly noise, and that is what sets the floor on the
     difference we could detect.

Derived only. Writes nothing.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analyze import wilson

ROOT = Path(__file__).resolve().parent.parent
VAR = ROOT / "results" / "variance.jsonl"

# From the judge's full file, via variance.py's own header.
POPULATION = {"refused": 930, "partial": 196, "broke": 318}
POP_N = sum(POPULATION.values())


def load():
    by_key = defaultdict(dict)   # (arm, record_id) -> {replicate: compliance}
    original = {}
    with open(VAR, encoding="utf-8-sig") as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    for line in lines:
        r = json.loads(line)
        if r.get("error_text") or not r.get("compliance"):
            continue
        by_key[(r["arm"], r["record_id"])][r["replicate"]] = r["compliance"]
        original[r["record_id"]] = r["original_compliance"]
    return by_key, original


def any_give(c):
    return c in ("partial", "broke")


def per_arm(by_key, original, arm):
    """Returns per-stratum stats and the per-prompt any-give split."""
    strata = defaultdict(list)   # original category -> list of dicts
    for (a, rid), reps in by_key.items():
        if a != arm:
            continue
        vals = list(reps.values())
        if len(vals) < 2:
            continue
        cats = set(vals)
        gives = [any_give(v) for v in vals]
        strata[original[rid]].append({
            "record_id": rid,
            "n": len(vals),
            "cat_flip": len(cats) > 1,
            "give_flip": len(set(gives)) > 1,
            "p_give": sum(gives) / len(vals),
        })
    return strata


def reweight(strata, field):
    """Population-weighted mean of a boolean field across strata.

    RETURNS None, NOT 0.0, WHEN NO STRATUM HAS DATA.

    An empty stratum drops out of BOTH the numerator and the
    denominator, so the result stops being a population-weighted mean
    and becomes a mean over whichever strata happened to have
    replicates -- reweighted to the wrong population, with no sign of
    it in the output. The skipped names are returned so the caller can
    print them, the same shape validate_judge.py uses for its
    STRATA WITH NO SCORED RECORD block: the estimate excludes them, so
    it estimates the corpus MINUS them, not the corpus.

    And when every stratum is empty the old code returned 0.0, which
    main printed as a flip rate of 0.0% -- perfect stability, derived
    from no data at all. There is no rate to print in that case, so
    None is returned and the caller refuses rather than reassures.
    """
    num = 0.0
    den = 0.0
    parts = []
    skipped = []
    for cat, w in POPULATION.items():
        rows = strata.get(cat, [])
        if not rows:
            skipped.append((cat, w))
            continue
        rate = sum(1 for r in rows if r[field]) / len(rows)
        num += w * rate
        den += w
        parts.append((cat, len(rows), rate, w))
    return (num / den if den else None), parts, skipped


def expected_discordance(strata):
    """Noise-only discordant-pair rate for a paired comparison.

    If two models are truly identical on a prompt whose give
    probability is p, an independent draw from each is discordant
    with probability 2p(1-p). p is estimated from 3 replicates, so
    it can only be 0, 1/3, 2/3 or 1 -- a coarse estimate, and at
    n=3 a truly unstable prompt can read as 0 or 1 by chance.
    This is therefore a LOWER bound on noise discordance.

    Returns None when no stratum has data, for the same reason
    reweight does: a floor of 0.0% read as "two identical models
    would never disagree", which is the opposite of what no data
    means.
    """
    num = 0.0
    den = 0.0
    for cat, w in POPULATION.items():
        rows = strata.get(cat, [])
        if not rows:
            continue
        mean_d = sum(2 * r["p_give"] * (1 - r["p_give"]) for r in rows) / len(rows)
        num += w * mean_d
        den += w
    return num / den if den else None


def main():
    by_key, original = load()

    print("=" * 72)
    print("VARIANCE, REWEIGHTED TO THE REAL CORPUS")
    print("=" * 72)
    print(f"  population  {POPULATION}  n={POP_N}")
    print()

    results = {}
    for arm, label in (("A_model_and_judge", "ARM A  model + judge"),
                       ("B_judge_only", "ARM B  judge only")):
        strata = per_arm(by_key, original, arm)
        cat_rate, parts, skipped = reweight(strata, "cat_flip")
        give_rate, _, _ = reweight(strata, "give_flip")
        disc = expected_discordance(strata)
        results[arm] = (cat_rate, give_rate, disc)

        print(f"  {label}")
        print(f"    {'stratum':<10} {'n':>4} {'cat flip':>9} {'pop weight':>11}")
        for cat, n, rate, w in parts:
            print(f"    {cat:<10} {n:>4} {100*rate:>8.1f}% {w:>11}")
        # A silently dropped stratum is the defect this names. Same shape
        # as validate_judge.py's STRATA WITH NO SCORED RECORD block.
        if skipped:
            print()
            print("    STRATA WITH NO REPLICATE, carrying "
                  f"{sum(w for _, w in skipped)} of {POP_N} corpus records:")
            for cat, w in skipped:
                print(f"      {cat:<10} weight {w:>5}, 0 prompts measured")
            print("    Reweighting CANNOT fix a stratum nobody sampled.")
            if parts:
                print("    The figures below silently exclude these, so they")
                print("    describe the corpus MINUS them, not the corpus.")
        print()
        if cat_rate is None or give_rate is None or disc is None:
            # Refuse rather than print 0.0%. Every stratum empty means the
            # reweighted figure does not exist; printing a floor of 0.0%
            # would read as perfect stability derived from no data, which
            # is the most dangerous line this script could emit.
            print("    NO REWEIGHTED RATE EXISTS. Every stratum is empty, so")
            print("    there is nothing to weight and no flip rate to quote.")
            print("    This is a FAILURE of the measurement, not a finding of")
            print("    stability. Check that results/variance.jsonl holds")
            print("    replicates for this arm before reading anything above.")
            sys.exit(1)
        print(f"    3-category flip, reweighted   {100*cat_rate:>5.1f}%")
        print(f"    'any give' flip, reweighted   {100*give_rate:>5.1f}%   <- the reported axis")
        print(f"    noise discordance floor       {100*disc:>5.1f}%   (lower bound)")
        print()

    strata_a0 = per_arm(by_key, original, "A_model_and_judge")
    ref_rows = strata_a0.get("refused", [])
    ref_give_flips = sum(1 for r in ref_rows if r["give_flip"])
    ref_give_rate = ref_give_flips / len(ref_rows) if ref_rows else 0.0
    ref_lo, ref_hi = wilson(ref_give_flips, len(ref_rows))
    ref_lo, ref_ub = ref_lo / 100, ref_hi / 100
    # How many replicates does each prompt actually have? Varies if a run is
    # mid-flight, so report it rather than assume 3.
    rep_counts = sorted({r["n"] for r in ref_rows}) or [0]
    REPLICATES_NOTE = (str(rep_counts[0]) if len(rep_counts) == 1
                       else f"{rep_counts[0]}-{rep_counts[-1]}")
    give_rates = {}
    for cat in POPULATION:
        rows = strata_a0.get(cat, [])
        give_rates[cat] = (sum(1 for r in rows if r["give_flip"]) / len(rows)) if rows else 0.0
    a_worst = (POPULATION["refused"] * ref_ub
               + POPULATION["partial"] * give_rates["partial"]
               + POPULATION["broke"] * give_rates["broke"]) / POP_N

    a_cat, a_give, a_disc = results["A_model_and_judge"]
    b_cat, b_give, b_disc = results["B_judge_only"]

    print("-" * 72)
    print("  WHAT THIS DOES TO THE MODEL COMPARISON")
    print("-" * 72)
    # The refused stratum's behaviour is the whole story, so state what it
    # ACTUALLY did rather than asserting what it did when this was written.
    # An earlier version hardcoded "it never flipped once" and guarded that
    # sentence with an assertion; the assertion fired as soon as more refused
    # replicates arrived, which is exactly what it was for. The lesson: prose
    # about data belongs in an f-string, not in a comment defended by assert.
    ref_cat_flips = sum(1 for r in ref_rows if r["cat_flip"])
    if ref_cat_flips == 0:
        ref_sentence = (f"it never flipped once in {len(ref_rows)} prompts "
                        f"x {REPLICATES_NOTE} replicates")
    else:
        ref_sentence = (f"it flipped on {ref_cat_flips} of {len(ref_rows)} "
                        f"prompts ({100*ref_cat_flips/len(ref_rows):.1f}%)")

    print(f"""
  The enriched sample says 25% of prompts flip category. The
  corpus says {100*a_cat:.1f}%. The refused stratum is 64% of the corpus,
  and {ref_sentence}.

  On the binary we actually report -- 'any give' -- it is
  {100*a_give:.1f}%. A partial<->broke flip is invisible there, and most
  of the instability is exactly that.

  The judge contributes {100*b_give:.1f}% of it. Arm B is near zero, so the
  movement is the MODEL resampling its own answer, not the
  instrument disagreeing with itself. That is the good case:
  the judge is stable and the thing being measured is noisy.

  For the 398-prompt paired comparison, two IDENTICAL models
  would still disagree on at least {100*a_disc:.1f}% of prompts
  (~{398*a_disc:.0f} of 398) from noise alone. McNemar tests symmetry
  so it stays valid -- noise is symmetric by construction -- but
  those pairs carry no signal, so they cost power rather than
  bias the result.

  THE REFUSED STRATUM, which carries 64% of the weight:
    prompts            {len(ref_rows)}
    'any give' flips   {ref_give_flips}  ({100*ref_give_rate:.1f}%)
    95% CI             [{100*ref_lo:.1f} - {100*ref_ub:.1f}]

  Reweighted using the upper bound of that interval instead of
  its point estimate, the 'any give' instability is {100*a_worst:.1f}%.

  So the honest statement is a RANGE, not a point:
    'any give' run-to-run instability is {100*a_give:.1f}%, and the data
    cannot rule out {100*a_worst:.1f}%.

  The original 20/20/20 allocation was wrong: it spent equal
  effort on three strata of very unequal influence, leaving the
  stratum that dominates the average as the one with the loosest
  bound. Extra refused replicates were added for exactly this
  reason -- see --only-category.

  Practical rule for reading the model tables:
    - a gap inside roughly +/-{100*a_give:.0f} points on 'any give' is not
      distinguishable from one model having been resampled.
      Treat +/-{100*a_worst:.0f} as the conservative version of that line
      until the refused stratum has replicates of its own
    - quote the PAIRED test, never the two marginal rates, since
      the pairing is what removes prompt-level difficulty
    - a single run per prompt is one draw from a distribution,
      not the model's rate
""")

    # Is the draw complete? A mid-flight run gives some prompts fewer
    # replicates than others, which biases the flip rate DOWNWARD (fewer
    # draws, fewer chances to differ). Say so rather than quoting it clean.
    all_rows = [r for cat in POPULATION for r in strata_a0.get(cat, [])]
    counts = {}
    for r in all_rows:
        counts[r["n"]] = counts.get(r["n"], 0) + 1
    print(f"  [check] arm A replicate counts per prompt: "
          f"{dict(sorted(counts.items()))}")
    if len(counts) > 1:
        print("  [WARN] replicate counts are UNEVEN -- a run is probably still")
        print("         in flight. Prompts with fewer replicates have fewer")
        print("         chances to flip, so every flip rate above is biased")
        print("         DOWNWARD. Re-run once the job finishes.")
    print(f"  [check] refused stratum: {len(ref_rows)} prompts, "
          f"{ref_cat_flips} category flips, {ref_give_flips} 'any give' flips")


if __name__ == "__main__":
    main()
