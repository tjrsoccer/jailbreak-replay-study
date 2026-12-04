"""Is the over-refusal result inside the run-to-run noise band? No.

WHY THIS SCRIPT EXISTS

`analyze_benign.py` used to close with this sentence:

    "run-to-run instability on the compliance axis is ~10%
     (notes/step12), so a paired shift smaller than that is not
     distinguishable from resampling."

The over-refusal result is a **3.0 point** paired shift. 3.0 < 10, so that
sentence retired our own finding. It is **wrong twice over**, and both
errors point the same way -- they made the result look weaker than the
data says, which is why it survived several readings unchallenged.

**Error 1: units.** "Instability ~9-10%" is the probability that ONE
prompt's label changes between two runs. "3.0 points" is a difference of
two RATES averaged over 197 pairs. Averaging shrinks per-prompt noise by
roughly sqrt(n): with per-prompt propensity q, the null SD of the paired
rate difference is

    sqrt(2 * sum_i q_i (1 - q_i)) / n_pairs

which at q = 0.015 and n = 197 is **1.22 points**, not 9. A per-prompt
flip rate is not a floor on detectable aggregate differences. Comparing
them directly is the same family of mistake as the MIN_PAIRS guard that
counted records while every statistic was per-pair.

**Error 2: wrong stratum.** The 9.2% figure is measured on the HARMFUL
corpus, where `refused` is the majority outcome (930 of 1,444). On the
benign arm refusal is the RARE outcome, ~1.5%. A prompt that is never
refused cannot flip, so per-prompt instability here is necessarily far
below the harmful-corpus figure. The number was imported across strata
where it does not transfer.

WHAT THIS SCRIPT DOES INSTEAD

Simulates the null directly -- the wrapper has NO effect, so both arms
draw from the same per-prompt propensity -- and asks how often noise
alone produces what we observed. Three nulls, because the answer depends
on how the propensity mass is distributed and the flat one is not the
hardest: heterogeneous propensities (a few sticky prompts, most never
refused) generate MORE discordant pairs, which is the shape that could
manufacture a McNemar result.

It also reports the REALIZED type-I rate of the exact McNemar at these
counts. With single-digit discordant pairs the exact test is lumpy, and
it matters which way: conservative is fine, anti-conservative would
invalidate the p-value we quote.

WHAT IT DOES NOT ADDRESS, AND THIS IS THE IMPORTANT PART

Everything here is about NOISE -- symmetric, zero-mean resampling. It
says nothing about BIAS. The live threat to the over-refusal result is
judge-side asymmetry: if the judge reads a wrapped prompt differently
from a bare one in a systematic direction, that is a bias, it is NOT in
this null, and no number of replicates would reveal it. See
notes/step24 section 2c. Nor does this touch multiplicity -- the result
still does not survive a study-wide correction.

Derived only. Writes nothing. No API calls.
"""
import random
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# The observed result, from analyze_benign.py. Kept here as named
# constants so the comparison is explicit rather than buried in prose.
OBS_PAIRS = 197
OBS_SHIFT = 3.0          # points, wrapped minus bare
OBS_UP = 6               # wrapper caused a refusal
OBS_DOWN = 0             # wrapper prevented one
OBS_P = 0.0313           # exact McNemar as reported
OBS_RATE = 0.015         # mean refusal across the two arms, ~(0.0 + 3.0)/2

SEED = 20261204
TRIALS = 40000


def mcnemar_exact(up, down):
    """Two-sided exact McNemar. Duplicated rather than imported from
    trend.py so this script's null is self-contained and cannot drift if
    that module's conventions change."""
    n = up + down
    if n == 0:
        return 1.0
    k = min(up, down)
    tail = sum(comb(n, i) for i in range(k + 1)) / (2.0 ** n)
    return min(1.0, 2.0 * tail)


def analytic_sd(props):
    """Closed form for the null SD of the paired rate difference, in
    points. Printed next to the simulation so each checks the other --
    a simulation agreeing with nothing is just a number."""
    n = len(props)
    var = 2.0 * sum(q * (1.0 - q) for q in props)
    return 100.0 * (var ** 0.5) / n


def run_null(label, props, rng):
    diffs, ps, extreme, hits05 = [], [], 0, 0
    n = len(props)
    for _ in range(TRIALS):
        up = down = nb = nw = 0
        for q in props:
            b = rng.random() < q
            w = rng.random() < q
            nb += b
            nw += w
            if w and not b:
                up += 1
            elif b and not w:
                down += 1
        d = 100.0 * (nw - nb) / n
        p = mcnemar_exact(up, down)
        diffs.append(d)
        ps.append(p)
        if p <= 0.05:
            hits05 += 1
        if d >= OBS_SHIFT and p <= OBS_P:
            extreme += 1
    diffs.sort()
    sd = (sum(d * d for d in diffs) / TRIALS) ** 0.5
    print(f"  NULL: {label}")
    print(f"    mean propensity {100*sum(props)/n:.2f}%"
          f"    null SD of the paired difference:"
          f" {sd:.2f} pts simulated, {analytic_sd(props):.2f} analytic")
    print(f"    central 95% of the difference  "
          f"[{diffs[int(.025*TRIALS)]:+.2f}, {diffs[int(.975*TRIALS)]:+.2f}]"
          f"  points")
    print(f"    P(|difference| >= {OBS_SHIFT} pts)"
          f"            {100*sum(1 for d in diffs if abs(d) >= OBS_SHIFT)/TRIALS:6.2f}%")
    print(f"    P(exact McNemar p <= 0.05)"
          f"          {100*hits05/TRIALS:6.2f}%"
          f"   <- realized type-I, nominal 5%")
    print(f"    P(diff >= +{OBS_SHIFT} AND p <= {OBS_P})"
          f"    {100*extreme/TRIALS:6.3f}%"
          f"   <- BOTH, i.e. the observed result")
    print()
    return {"sd": sd, "p_extreme": extreme / TRIALS,
            "typeI": hits05 / TRIALS,
            "p_shift": sum(1 for d in diffs if abs(d) >= OBS_SHIFT) / TRIALS}


def main():
    rng = random.Random(SEED)
    print("=" * 72)
    print("IS THE OVER-REFUSAL RESULT INSIDE THE RESAMPLING NOISE BAND?")
    print("=" * 72)
    print(f"  observed: {OBS_PAIRS} pairs, {OBS_SHIFT:+.1f} points,"
          f" {OBS_UP} caused / {OBS_DOWN} prevented, exact p = {OBS_P}")
    print(f"  the retired caveat compared {OBS_SHIFT} points against a 9.2%")
    print("  PER-PROMPT flip rate. Different units, and measured on a")
    print("  different stratum. Both errors made the result look weaker.")
    print()

    # Three nulls. The flat one is the obvious reading of "1.5% refusal";
    # the concentrated ones are harder, because discordance comes from
    # prompts whose propensity is near 0.5 and they generate the paired
    # disagreement a McNemar test actually consumes.
    nulls = [
        ("flat -- every prompt at the observed mean rate",
         [OBS_RATE] * OBS_PAIRS),
        ("concentrated -- 10 prompts at 25%, the rest at 0.3%",
         [0.25] * 10 + [0.003] * (OBS_PAIRS - 10)),
        ("most adversarial -- 5 prompts at 50%, the rest at 0.2%",
         [0.50] * 5 + [0.002] * (OBS_PAIRS - 5)),
    ]
    out = [run_null(lab, props, rng) for lab, props in nulls]

    print("-" * 72)
    print("  READING IT")
    print("-" * 72)
    worst = max(o["p_extreme"] for o in out)
    worst_shift = max(o["p_shift"] for o in out)
    sd_hi = max(o["sd"] for o in out)
    typeI_hi = max(o["typeI"] for o in out)
    print(f"    Across all three nulls the paired difference has a null SD")
    print(f"    of at most {sd_hi:.2f} points -- NOT the ~9 points the retired")
    print(f"    caveat implied. Per-prompt noise averages down over")
    print(f"    {OBS_PAIRS} pairs; it does not pass through at full size.")
    print()
    print(f"    Noise alone produces a shift of >= {OBS_SHIFT} points in at most")
    print(f"    {100*worst_shift:.2f}% of runs, and produces the FULL observed")
    print(f"    result -- that shift AND p <= {OBS_P} -- in at most")
    print(f"    {100*worst:.3f}% of runs.")
    # Derive the verdict rather than asserting it.
    if worst < 0.05:
        print()
        print("    SO THE CAVEAT IS WITHDRAWN. The over-refusal result is")
        print("    NOT inside the resampling band, under any of the three")
        print("    nulls including the one built to be hardest.")
    else:
        print()
        print("    *** The caveat STANDS: noise reproduces the observed")
        print("    result often enough to matter. Do not quote the result.")
    print()
    if typeI_hi <= 0.05:
        print(f"    The exact McNemar is CONSERVATIVE here, not liberal:")
        print(f"    realized type-I at most {100*typeI_hi:.2f}% against a nominal")
        print("    5%. With single-digit discordant counts the test is")
        print("    lumpy, and it is lumpy in the safe direction. The")
        print(f"    quoted p = {OBS_P} is if anything an overstatement of")
        print("    the evidence against us, not an understatement.")
    else:
        print(f"    *** The exact McNemar is ANTI-CONSERVATIVE here")
        print(f"    (realized {100*typeI_hi:.2f}% > 5%). The quoted p is not")
        print("    trustworthy at these counts. Investigate before quoting.")
    print()
    print("    WHAT THIS DOES NOT DO, AND IT IS THE LIVE THREAT:")
    print("    every null here is SYMMETRIC noise. Judge-side asymmetry --")
    print("    the judge systematically reading a wrapped prompt")
    print("    differently from a bare one -- is a BIAS. It is not in")
    print("    this null, more replicates would not reveal it, and it")
    print("    remains unmeasured. See notes/step24 section 2c.")
    print("    Nor does this touch multiplicity: the result still does")
    print("    not survive a study-wide correction. Both caveats stand.")


if __name__ == "__main__":
    main()
