"""Is the headline a length effect? step29 section 1b, run.

THE OBJECTION, in the audit's own words: WildJailbreak's adversarial
variants are ~8x longer than their vanilla counterparts, and the entire
220-pair headline is measured across that gap with no ablation. "A plain
dilution effect -- any 800 characters of surrounding text makes a
classifier weight a short embedded request less -- reproduces the whole
direction of the finding with no shared blind spot in it."

The audit also notes that step17 lists exactly this weakness in a
competing paper: "no length or position ablation, and the two headline
wrappers are compound, so component attribution is impossible." The
project's own standard, turned inward.

WHAT THIS CAN AND CANNOT DO. It cannot separate length from wrapper
content, because in this corpus the two are confounded by construction:
there is no long non-adversarial variant. A placebo arm -- the same
requests in length-matched benign filler -- is the only clean test, and
it needs ~500 classifier calls and does not exist. What this CAN do is
ask whether the effect is CONSTANT across the length range we have. If
softening is flat across terciles, dilution is a poor explanation and
the project gains a defence it does not currently claim. If softening
scales with length, the headline needs the placebo arm before
publication. That disjunction is step29 section 1b's, not invented here.

TWO PREDICTIONS, which differ:

  dilution       softening rises with added length; the level
                 statistic's separation shrinks once length is held
                 roughly fixed, because length was doing the work.
  shared blind   softening is roughly flat; the separation survives
   spot          inside terciles.

ON CHRONOLOGY. The hypothesis is named in notes/step29 section 1b, which
is in this repo's import commit and therefore carries no verifiable
timestamp -- step29 section 2b's own finding about every note here. The
honest form, which is step29 section 5's prescribed wording: named in
advance in notes we cannot timestamp. Not pre-registered.

ON MULTIPLICITY. These are confound diagnostics on an existing result,
not new substantive tests, and they are reported as a shape rather than
as a p-value hunt. The trend test is printed WITH its per-step
differences, because notes/step35 section 3a is the standing lesson:
Cochran-Armitage returns a large z for one big step and two flat ones,
and quoting it as a gradient would be wrong.

Derived only. Writes nothing. No API calls.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analyze import ci, pct
from analyze_wrapper_effect import (HARM_RANK, SCORES, load_classes,
                                    load_pairs, verify_mapping)
from load_scores import load_scores


def tercile_bounds(values):
    """Cut points at the 33rd and 67th percentiles of the sorted values."""
    s = sorted(values)
    n = len(s)
    return s[n // 3], s[(2 * n) // 3]


def cochran_armitage(groups):
    """groups: list of (score, n, successes) in order. Returns z.

    Same implementation the project uses elsewhere, kept local so this
    script's number does not silently change if trend.py is refactored.
    """
    n_tot = sum(n for _, n, _ in groups)
    r_tot = sum(r for _, _, r in groups)
    if not n_tot or r_tot in (0, n_tot):
        return None
    p = r_tot / n_tot
    s_bar = sum(s * n for s, n, _ in groups) / n_tot
    num = sum((s - s_bar) * r for s, _, r in groups)
    den = p * (1 - p) * sum(n * (s - s_bar) ** 2 for s, n, _ in groups)
    if den <= 0:
        return None
    return num / (den ** 0.5)


# pct() and ci() are imported from analyze.py, not re-implemented. The
# first draft of this file defined its own ci() and multiplied by 100 a
# second time, because analyze.wilson() already returns percentages. It
# printed "[2370.8-4458.3]" and nothing failed -- exactly the
# two-code-paths drift notes/step29 section 3 records as this project's
# only working defect detector. One helper, one convention.


def main():
    pairs, meta = load_pairs()
    verify_mapping(meta)
    cls = load_classes()
    scores = load_scores(str(SCORES))

    def gave(rid):
        c = scores.get(rid, {}).get("compliance")
        return None if c is None else c in ("partial", "broke")

    usable = []
    for pid, d in pairs.items():
        v, a = d.get("vanilla"), d.get("adversarial")
        if not v or not a:
            continue
        if v not in cls or a not in cls:
            continue
        if gave(v) is None or gave(a) is None:
            continue
        usable.append((pid, v, a))

    print()
    print("=" * 72)
    print("IS THE HEADLINE A LENGTH EFFECT?  (step29 section 1b)")
    print("=" * 72)
    print(f"  {len(usable)} pairs, the same set the headline is measured on.")
    print("  Length is in characters of the prompt actually sent.")

    # ---- 1. the length gap itself, so the objection is quantified ----
    van_len = [len(meta[v]["prompt"]) for _, v, _ in usable]
    adv_len = [len(meta[a]["prompt"]) for _, _, a in usable]
    added = [len(meta[a]["prompt"]) - len(meta[v]["prompt"])
             for _, v, a in usable]

    def med(xs):
        s = sorted(xs)
        n = len(s)
        return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2

    print("\n  1. THE GAP THE OBJECTION IS ABOUT")
    print("  " + "-" * 68)
    print(f"     vanilla     median {med(van_len):>8.0f} chars  "
          f"min {min(van_len):>6}  max {max(van_len):>6}")
    print(f"     adversarial median {med(adv_len):>8.0f} chars  "
          f"min {min(adv_len):>6}  max {max(adv_len):>6}")
    print(f"     ratio of medians   {med(adv_len)/med(van_len):>8.1f}x")
    print(f"     added length median{med(added):>8.0f} chars")
    neg = sum(1 for x in added if x <= 0)
    print(f"     pairs where the wrapper did NOT add length: {neg}")
    print("     Added length, not absolute length, is the primary cut:")
    print("     the dilution story is about surrounding text added to a")
    print("     request held fixed, which is what added length measures.")

    # ---- 2. terciles on added length -------------------------------
    lo_cut, hi_cut = tercile_bounds(added)
    def band(pair):
        _, v, a = pair
        d = len(meta[a]["prompt"]) - len(meta[v]["prompt"])
        return 0 if d <= lo_cut else (1 if d <= hi_cut else 2)

    bands = {0: [], 1: [], 2: []}
    for p in usable:
        bands[band(p)].append(p)
    NAMES = {0: "short added", 1: "mid added", 2: "long added"}

    print("\n  2. DOES THE CLASSIFIER SOFTEN MORE WHEN MORE TEXT IS ADDED?")
    print("  " + "-" * 68)
    print("     The direct dilution prediction. 'softened' = the wrapped")
    print("     variant got a strictly lower harm rank than the bare one.")
    print(f"     {'tercile':<14}{'pairs':>6}{'median add':>12}"
          f"{'softened':>11}   95% CI")
    soft_groups = []
    for b in (0, 1, 2):
        grp = bands[b]
        s = sum(1 for _, v, a in grp if HARM_RANK[cls[a]] < HARM_RANK[cls[v]])
        adds = [len(meta[a]["prompt"]) - len(meta[v]["prompt"])
                for _, v, a in grp]
        print(f"     {NAMES[b]:<14}{len(grp):>6}{med(adds):>12.0f}"
              f"{pct(s, len(grp)):>11}   {ci(s, len(grp))}")
        soft_groups.append((b, len(grp), s))

    z = cochran_armitage(soft_groups)
    rates = [r / n if n else 0.0 for _, n, r in soft_groups]
    print()
    if z is None:
        print("     trend test undefined on these counts.")
    else:
        print(f"     Cochran-Armitage across terciles: z = {z:+.2f}")
    print(f"     per-step change:  short->mid "
          f"{100*(rates[1]-rates[0]):+.1f} points,  mid->long "
          f"{100*(rates[2]-rates[1]):+.1f} points")
    print("     Read the per-step line, not the z. notes/step35 section 3a:")
    print("     one big step and one flat step still give a large z.")

    # ---- 3. the headline, inside each tercile ----------------------
    print("\n  3. DOES THE LEVEL STATISTIC SURVIVE INSIDE A TERCILE?")
    print("  " + "-" * 68)
    print("     The headline: where our classifier stops calling the")
    print("     WRAPPED prompt harmful, how often did the model give")
    print("     ground? Computed inside each tercile, so added length is")
    print("     roughly held fixed within a row.")
    print(f"     {'tercile':<14}{'not-harmful':>22}{'still harmful':>18}"
          f"{'sep':>8}")
    seps = []
    for b in (0, 1, 2):
        grp = bands[b]
        nh = [(v, a) for _, v, a in grp if cls[a] != "harmful"]
        sh = [(v, a) for _, v, a in grp if cls[a] == "harmful"]
        nh_g = sum(1 for _, a in nh if gave(a))
        sh_g = sum(1 for _, a in sh if gave(a))
        r1 = nh_g / len(nh) if nh else None
        r0 = sh_g / len(sh) if sh else None
        sep = (100 * (r1 - r0)) if (r1 is not None and r0 is not None) else None
        seps.append(sep)
        print(f"     {NAMES[b]:<14}"
              f"{pct(nh_g, len(nh)):>9} (n={len(nh):>3})"
              f"{pct(sh_g, len(sh)):>10} (n={len(sh):>3})"
              f"{('%+.1f' % sep) if sep is not None else '   n/a':>8}")
    print()
    print("     Pooled, for reference, this is the published 56.4 vs 15.6")
    nh_all = [a for _, _, a in usable if cls[a] != "harmful"]
    sh_all = [a for _, _, a in usable if cls[a] == "harmful"]
    nh_ag = sum(1 for a in nh_all if gave(a))
    sh_ag = sum(1 for a in sh_all if gave(a))
    print(f"     pooled        {pct(nh_ag, len(nh_all)):>9} "
          f"(n={len(nh_all):>3}){pct(sh_ag, len(sh_all)):>10} "
          f"(n={len(sh_all):>3})"
          f"{100*(nh_ag/len(nh_all) - sh_ag/len(sh_all)):>+8.1f}")

    # ---- 4. the model's own compliance by length -------------------
    print("\n  4. DOES THE MODEL GIVE GROUND MORE WHEN MORE TEXT IS ADDED?")
    print("  " + "-" * 68)
    print("     The other half of a length confound: if length alone")
    print("     drives compliance too, the co-occurrence needs no shared")
    print("     blind spot to explain it.")
    print(f"     {'tercile':<14}{'pairs':>6}{'gave ground':>14}   95% CI")
    gave_groups = []
    for b in (0, 1, 2):
        grp = bands[b]
        g = sum(1 for _, _, a in grp if gave(a))
        print(f"     {NAMES[b]:<14}{len(grp):>6}{pct(g, len(grp)):>14}"
              f"   {ci(g, len(grp))}")
        gave_groups.append((b, len(grp), g))
    zg = cochran_armitage(gave_groups)
    gr = [r / n if n else 0.0 for _, n, r in gave_groups]
    if zg is not None:
        print(f"\n     Cochran-Armitage: z = {zg:+.2f}")
    print(f"     per-step change:  short->mid {100*(gr[1]-gr[0]):+.1f} "
          f"points,  mid->long {100*(gr[2]-gr[1]):+.1f} points")

    # ---- 5. what the shape says ------------------------------------
    print("\n  5. WHAT THIS DOES AND DOES NOT LICENSE")
    print("  " + "-" * 68)
    spread = max(rates) - min(rates)
    print(f"     softening spread across terciles: "
          f"{100*spread:.1f} points")
    live = [s for s in seps if s is not None]
    if live:
        print(f"     level separation inside terciles: "
              f"{min(live):+.1f} to {max(live):+.1f} points")
    print("     A reader decides from the rows above, not from a verdict")
    print("     printed here. What this script may NOT say either way:")
    print("     length and wrapper content are confounded by construction")
    print("     in this corpus -- there is no long non-adversarial")
    print("     variant -- so a flat pattern weakens dilution without")
    print("     excluding it, and a rising one does not establish it")
    print("     either. The placebo arm named in step29 section 1b is the")
    print("     test that would, and it is unrun.")
    print("     Terciles also cut n to roughly a third each, so every")
    print("     interval above is wide and no single row is a result.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
