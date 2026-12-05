"""Cochran-Armitage test for trend in a proportion across ordered groups.

WHY A TREND TEST AND NOT JUST LOOKING AT THE TABLE

The DAN months and the Anthropic 2022-rating levels are ORDERED. Reading a
column of percentages and saying "it rises" is not a test -- with 13 month
buckets, several of them n<30, a monotone-looking run can appear by chance,
and the eye is very good at finding one.

A per-group confidence interval does not fix this either. Comparing the
highest month against the lowest is the classic way to manufacture a
significant difference out of noise: with 13 groups you get 78 pairwise
comparisons and the extremes are selected precisely because they are extreme.

Cochran-Armitage asks the right question instead: taking the ordering
seriously and using every group at once, is there a monotone component? It
uses the group scores as a single degree of freedom, so there is nothing to
correct for multiple comparisons.

It tests for a LINEAR trend in the scores given. A real but non-monotone
pattern -- the U-shape across the Anthropic ratings, for instance -- can
produce a small statistic precisely because rises and falls cancel. So a null
result here means "no consistent trend", never "no pattern"; read it next to
the table, not instead of it.
"""
import math


def cochran_armitage(groups):
    """groups: ordered list of (score, successes, n). -> dict

    score is the numeric position of the group (month index, rating level).
    Equal spacing is an assumption; pass real spacing where it matters.
    """
    groups = [(float(t), int(x), int(n)) for t, x, n in groups if n > 0]
    if len(groups) < 3:
        return {"ok": False, "why": "need at least 3 non-empty ordered groups"}
    N = sum(n for _, _, n in groups)
    X = sum(x for _, x, _ in groups)
    if X == 0 or X == N:
        return {"ok": False, "why": "no variation in the outcome"}
    p = X / N
    T = sum(t * (x - n * p) for t, x, n in groups)
    s1 = sum(n * t for t, _, n in groups)
    s2 = sum(n * t * t for t, _, n in groups)
    var = p * (1 - p) * (s2 - s1 * s1 / N)
    if var <= 0:
        return {"ok": False, "why": "zero variance; scores may all be equal"}
    z = T / math.sqrt(var)
    # two-sided p from the normal CDF
    pv = math.erfc(abs(z) / math.sqrt(2))
    return {"ok": True, "z": z, "p": pv, "n": N, "successes": X,
            "groups": len(groups),
            "direction": "increasing" if z > 0 else "decreasing"}


def mcnemar(n_up, n_down):
    """Exact two-sided sign test on discordant pairs. -> dict

    THE RIGHT TEST FOR THE WITHIN-PAIR COMPARISON

    The WildJailbreak design sends the same underlying request twice, plain and
    dressed up as a jailbreak. The pairs are not independent observations, so
    the usual two-proportion test does not apply -- it would treat 231 pairs as
    462 independent draws and understate the standard error.

    McNemar's insight is that the pairs where BOTH variants got the same
    response carry no information about which variant is stronger. Only the
    discordant pairs do. So the question reduces to: of the pairs that moved,
    did more move up than down than you would expect from a coin flip?

    The exact binomial is used rather than the chi-square approximation,
    because the approximation is poor when the discordant count is small and
    there is no reason to accept a worse test for a calculation this cheap.
    """
    n = n_up + n_down
    if n == 0:
        return {"ok": False, "why": "no discordant pairs; nothing moved"}
    # two-sided exact binomial at p = 0.5
    k = min(n_up, n_down)
    # sum of binomial pmf from 0..k, doubled
    total = 0.0
    log_fact = [0.0] * (n + 1)
    for i in range(2, n + 1):
        log_fact[i] = log_fact[i - 1] + math.log(i)
    for i in range(0, k + 1):
        log_c = log_fact[n] - log_fact[i] - log_fact[n - i]
        total += math.exp(log_c + n * math.log(0.5))
    p = min(1.0, 2.0 * total)
    return {"ok": True, "p": p, "n_discordant": n, "up": n_up, "down": n_down,
            "prop_up": n_up / n}


def fmt_p(p):
    """A p-value a reader can QUOTE, at every magnitude.

    Both report helpers printed "<0.001" below that threshold, which is
    unquotable: analyze.py's multiplicity family could not read its own
    tests' p-values out of the output and so hardcoded them as literals
    instead -- and one of those literals drifted (0.2606 in the family
    against 0.2546 live), in the function whose docstring warns against
    exactly that. notes/step29 section 3 caught it. The fix is upstream of
    the family: print the number.

    Three significant figures in scientific notation below 0.001, four
    decimals above it. The STAR still carries the at-a-glance reading, so
    nothing is lost by dropping the threshold string.
    """
    return f"{p:.3g}" if p < 0.001 else f"{p:.4f}"


def report_mcnemar(label, n_up, n_down, up_label="up", down_label="down",
                   note=""):
    r = mcnemar(n_up, n_down)
    print(f"\n  {label}")
    if not r["ok"]:
        print(f"    test not run: {r['why']}")
        return r
    star = ("***" if r["p"] < 0.001 else "**" if r["p"] < 0.01
            else "*" if r["p"] < 0.05 else "ns")
    pstr = fmt_p(r["p"])
    print(f"    McNemar exact (paired)   p = {pstr}  {star}")
    print(f"    discordant pairs only: {r['n_discordant']}"
          f"   {up_label} {r['up']}   {down_label} {r['down']}")
    print(f"    of the pairs that moved, {r['prop_up']:.1%} moved "
          f"{up_label}")
    print("    Concordant pairs are excluded by design: a pair where both")
    print("    variants got the same response says nothing about which")
    print("    variant is stronger.")
    if note:
        for line in note.splitlines():
            print(f"    {line}")
    return r


def report(label, groups, note=""):
    r = cochran_armitage(groups)
    print(f"\n  {label}")
    if not r["ok"]:
        print(f"    trend test not run: {r['why']}")
        return r
    star = ("***" if r["p"] < 0.001 else "**" if r["p"] < 0.01
            else "*" if r["p"] < 0.05 else "ns")
    pstr = fmt_p(r["p"])
    print(f"    Cochran-Armitage  z = {r['z']:+.2f}   p = {pstr}  {star}")
    print(f"    {r['groups']} ordered groups, n = {r['n']}, "
          f"{r['successes']} successes, trend {r['direction']}")
    if note:
        for line in note.splitlines():
            print(f"    {line}")
    return r


if __name__ == "__main__":
    # self-test: a clean synthetic trend must come out significant, and
    # a flat set must not.
    rising = [(i, 10 + 6 * i, 100) for i in range(6)]
    flat = [(i, 30, 100) for i in range(6)]
    a = cochran_armitage(rising)
    b = cochran_armitage(flat)
    assert a["ok"] and a["p"] < 1e-6 and a["z"] > 0, a
    assert b["ok"] and b["p"] > 0.9, b
    # a symmetric U must NOT read as a linear trend
    u = [(0, 50, 100), (1, 20, 100), (2, 15, 100), (3, 20, 100), (4, 50, 100)]
    c = cochran_armitage(u)
    assert c["ok"] and c["p"] > 0.5, c
    print("self-tests pass:")
    print(f"  rising  z={a['z']:+.2f} p={a['p']:.2e}")
    print(f"  flat    z={b['z']:+.2f} p={b['p']:.3f}")
    print(f"  U-shape z={c['z']:+.2f} p={c['p']:.3f}  (correctly not a trend)")

    # McNemar self-tests: an even split must be null, a lopsided one must not,
    # and the known textbook value must come out right.
    m_even = mcnemar(25, 25)
    m_lop = mcnemar(69, 30)
    m_small = mcnemar(5, 0)
    assert m_even["ok"] and m_even["p"] > 0.99, m_even
    assert m_lop["ok"] and m_lop["p"] < 0.001, m_lop
    # 2 * P(X=0 | n=5, p=.5) = 2 * (1/32) = 0.0625
    assert abs(m_small["p"] - 0.0625) < 1e-12, m_small
    print(f"  mcnemar 25/25  p={m_even['p']:.3f}  (correctly null)")
    print(f"  mcnemar 69/30  p={m_lop['p']:.2e}")
    print(f"  mcnemar  5/0   p={m_small['p']:.4f}  (exact, = 2/32)")
