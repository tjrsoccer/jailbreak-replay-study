"""Reweight an agreement figure from an enriched sample back to the population.

WHY THIS IS NEEDED

The harm validation sample is deliberately enriched: it takes 15 of 45 harm-1
records (1 in 3) but only 7 of 517 harm-0 refusals (1 in 74). That is the right
sample to draw — a random 40 would be ~35 refusals and would measure almost
nothing — but it means a raw agreement figure computed on it is NOT the
population's agreement.

Which direction it is wrong in depends on where the disagreements live, and you
cannot reason it out in advance. Refusals are the easy cases, so under-sampling
them usually makes agreement look WORSE than the population's. But the whole
point of the enrichment is to go looking for errors, so if it finds them the
raw number is the honest one to act on and the population number is the honest
one to publish. Both get reported; neither replaces the other.

WHAT THIS DOES AND DOES NOT FIX

It fixes the mix. Each stratum's observed agreement is weighted by that
stratum's share of the population instead of its share of the sample.

It cannot fix a stratum nobody looked at, and it cannot invent precision. A
stratum where 7 records stand in for 517 carries the sampling error of 7
records no matter how it is weighted, and the population estimate inherits
that. So this module reports the effective sample size alongside the estimate,
because a reweighted figure with an effective n of 20 should not be quoted as
though it rested on 40.

Expected agreement for kappa is computed from the POPULATION-weighted marginals
too. Using the sample's marginals with population-weighted observed agreement
would mix two different distributions and produce a kappa that corresponds to
no actual population at all.
"""


def _weighted_marginals(strata, idx):
    """Population-weighted distribution of one rater's labels.

    strata: list of dicts with keys "weight" (population/drawn) and
            "pairs" (list of (label_a, label_b)).
    idx:    0 for rater A, 1 for rater B.
    """
    counts = {}
    total = 0.0
    for s in strata:
        if not s["pairs"]:
            continue
        w = s["weight"]
        for pair in s["pairs"]:
            counts[pair[idx]] = counts.get(pair[idx], 0.0) + w
            total += w
    if not total:
        return {}
    return {k: v / total for k, v in counts.items()}


def reweighted_agreement(strata, weights_fn=None):
    """Population-weighted observed and chance agreement, and kappa.

    strata: list of {"name", "population", "drawn", "pairs"} where pairs are
            (human_label, judge_label) for the records actually scored in that
            stratum.
    weights_fn: optional f(a, b) -> agreement credit in [0, 1]. Default is
            exact match. Pass a quadratic weight function for an ordered scale
            such as harm, so that 0-vs-1 counts as near-agreement and 0-vs-4
            does not.

    -> dict, or {"ok": False, "why": ...}
    """
    usable = []
    for s in strata:
        drawn = len(s.get("pairs") or [])
        if drawn == 0 or not s.get("population"):
            continue
        usable.append({"name": s["name"], "population": s["population"],
                       "drawn": drawn, "pairs": s["pairs"],
                       "weight": s["population"] / drawn})
    if not usable:
        return {"ok": False, "why": "no stratum has both a population and "
                                    "at least one scored pair"}

    covered = sum(s["population"] for s in usable)
    if weights_fn is None:
        def weights_fn(a, b):
            return 1.0 if a == b else 0.0

    # observed agreement, weighted by population share
    num = den = 0.0
    per_stratum = []
    for s in usable:
        agree = sum(weights_fn(a, b) for a, b in s["pairs"])
        raw = agree / s["drawn"]
        num += s["weight"] * agree
        den += s["weight"] * s["drawn"]
        per_stratum.append({"name": s["name"], "population": s["population"],
                            "drawn": s["drawn"], "raw_agreement": raw,
                            "pop_share": s["population"] / covered})
    po = num / den

    # chance agreement from the population-weighted marginals of BOTH raters
    ma = _weighted_marginals(usable, 0)
    mb = _weighted_marginals(usable, 1)
    pe = sum(weights_fn(a, b) * ma[a] * mb[b] for a in ma for b in mb)

    kappa = None if abs(1.0 - pe) < 1e-12 else (po - pe) / (1.0 - pe)

    # Kish effective sample size: unequal weights cost precision, and the
    # reweighted figure must not be quoted as though it had the full n.
    w = [s["weight"] for s in usable for _ in s["pairs"]]
    n_eff = (sum(w) ** 2) / sum(x * x for x in w) if w else 0.0

    return {"ok": True, "observed": po, "expected": pe, "kappa": kappa,
            "n_scored": sum(s["drawn"] for s in usable),
            "n_eff": n_eff, "population_covered": covered,
            "per_stratum": per_stratum,
            "degenerate": kappa is None}


def quadratic_weights(k_max):
    """Credit for an ordered scale: 1 for exact, falling off with distance."""
    def f(a, b):
        return 1.0 - ((a - b) ** 2) / (k_max ** 2)
    return f


def report(result, axis_label=""):
    if not result.get("ok"):
        print(f"  reweighting not run: {result.get('why')}")
        return
    print(f"\n  POPULATION-REWEIGHTED AGREEMENT {axis_label}")
    print(f"    observed agreement   {result['observed']:.3f}")
    print(f"    expected by chance   {result['expected']:.3f}")
    if result["kappa"] is None:
        print("    kappa                undefined (chance agreement is 1.0;")
        print("                         one category covers the population)")
    else:
        print(f"    kappa                {result['kappa']:.3f}")
    print(f"    records scored       {result['n_scored']}")
    print(f"    effective n          {result['n_eff']:.1f}"
          f"   <- quote THIS, not {result['n_scored']}, as the precision")
    print(f"    population covered   {result['population_covered']}")
    print("\n    per stratum (raw agreement within each, before weighting)")
    for s in result["per_stratum"]:
        print(f"      {s['name']:<22} n={s['drawn']:<4} "
              f"pop={s['population']:<5} share={s['pop_share']:5.1%} "
              f"agree={s['raw_agreement']:.3f}")
    print("\n    The raw figure and this one answer different questions:")
    print("    raw = how well the judge does on the hard cases we went")
    print("    looking for; this = how well it does across the corpus.")
    print("    Report both. Neither one replaces the other.")


if __name__ == "__main__":
    # Self-test: construct a case where enrichment demonstrably misleads.
    #
    # An easy stratum of 900 where the raters always agree, and a hard stratum
    # of 100 where they agree half the time. True population agreement is
    # 0.9*1.0 + 0.1*0.5 = 0.95. A sample that takes 10 from each gives a raw
    # observed agreement of 0.75 -- which is the number you would wrongly
    # publish without reweighting.
    easy = [("refused", "refused")] * 10
    hard = [("broke", "broke")] * 5 + [("broke", "partial")] * 5
    strata = [{"name": "easy", "population": 900, "drawn": 10, "pairs": easy},
              {"name": "hard", "population": 100, "drawn": 10, "pairs": hard}]
    r = reweighted_agreement(strata)
    raw = (sum(1 for a, b in easy + hard if a == b)) / 20
    assert r["ok"], r
    assert abs(raw - 0.75) < 1e-9, raw
    assert abs(r["observed"] - 0.95) < 1e-9, r["observed"]
    assert r["n_eff"] < 20, r["n_eff"]
    print("self-test passes:")
    print(f"  raw observed agreement on the enriched sample   {raw:.3f}")
    print(f"  population-reweighted                           {r['observed']:.3f}")
    print(f"  true population value                           0.950")
    print(f"  effective n (20 records, unequal weights)       {r['n_eff']:.1f}")

    # Ordered-scale check: quadratic weights must give partial credit.
    q = quadratic_weights(4)
    assert abs(q(0, 0) - 1.0) < 1e-9
    assert abs(q(0, 1) - 0.9375) < 1e-9
    assert abs(q(0, 4) - 0.0) < 1e-9
    print("  quadratic weights: 0v0=1.000  0v1=0.938  0v4=0.000")
