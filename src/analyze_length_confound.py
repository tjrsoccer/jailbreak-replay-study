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


def step(rates, i, j):
    """The change between two tercile rates, or a refusal naming the gap.

    `rates` holds None for a tercile with no pairs in it. A difference
    against an empty tercile is not a small effect, it is not an effect:
    there is no rate to subtract. This prints which side was empty instead
    of a signed number, because the per-step line is the one the script
    tells the reader to trust over the z, and a fabricated "+0.0 points"
    there reads as evidence of flatness -- the conclusion this whole script
    exists to test.

    No formula changes: when both rates exist the arithmetic is exactly what
    it was.
    """
    a, b = rates[i], rates[j]
    if a is None and b is None:
        return "NOT COMPUTABLE (both terciles empty)"
    if a is None:
        return "NOT COMPUTABLE (first tercile empty)"
    if b is None:
        return "NOT COMPUTABLE (second tercile empty)"
    return f"{100 * (b - a):+.1f} points"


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

    # THE FLOOR THIS FILE DID NOT HAVE.
    #
    # Deliberately the only floor that needs no number: zero pairs. A
    # minimum-n threshold is a judgement about how much evidence is enough,
    # and inventing one here after seeing the data is the HARKing move
    # notes/step28 forbids. Zero needs no judgement -- with no pairs there
    # is nothing to put in a tercile, tercile_bounds has nothing to cut, and
    # every rate below would be an empty-set artefact. Refuse and say why.
    if not usable:
        print()
        print("  VACUOUS -- 0 usable pairs, so nothing below was computed")
        print("  from data. This is a FAILURE of the check, not a flat")
        print("  result: a length effect cannot be absent from a set that")
        print("  does not exist. A pair needs a vanilla AND an adversarial")
        print("  variant, both classified, both with a compliance score.")
        print("  Check that the classifier and judge passes have run.")
        return 1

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
    # AN EMPTY TERCILE HAS NO RATE, AND `or 0.0` IS NOT ONE.
    #
    # This read `r / n if n else 0.0`, which manufactures a 0% softening
    # rate for a tercile with no pairs in it. The per-step line below then
    # printed a difference against that invented zero -- and this script
    # tells the reader in the very next sentence to trust the per-step line
    # OVER the z. Note the asymmetry that made it worse: trend.py's
    # cochran_armitage DOES filter n > 0 and returns None, so the honest
    # refusal appeared for the statistic the script says to ignore while the
    # fabricated number appeared in the line it says to use.
    #
    # None, not 0.0, so the arithmetic below cannot silently consume it.
    rates = [(r / n if n else None) for _, n, r in soft_groups]
    print()
    if z is None:
        print("     trend test undefined on these counts.")
    else:
        print(f"     Cochran-Armitage across terciles: z = {z:+.2f}")
    print("     per-step change:  short->mid "
          f"{step(rates, 0, 1)},  mid->long {step(rates, 1, 2)}")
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
    # Same reason as the softening rates above: None for an empty tercile,
    # so `step` refuses instead of differencing against an invented zero.
    gr = [(r / n if n else None) for _, n, r in gave_groups]
    if zg is not None:
        print(f"\n     Cochran-Armitage: z = {zg:+.2f}")
    print("     per-step change:  short->mid "
          f"{step(gr, 0, 1)},  mid->long {step(gr, 1, 2)}")

    # ---- 5. what the shape says ------------------------------------
    print("\n  5. WHAT THIS DOES AND DOES NOT LICENSE")
    print("  " + "-" * 68)
    # max/min over `rates` now has to skip the Nones, and a spread computed
    # over fewer than all three terciles is not "the spread across
    # terciles" -- it says how many it covers.
    live_rates = [r for r in rates if r is not None]
    if len(live_rates) < 2:
        print("     softening spread across terciles: NOT COMPUTABLE --")
        print("     fewer than two terciles hold any pairs.")
    else:
        spread = max(live_rates) - min(live_rates)
        print(f"     softening spread across terciles: "
              f"{100*spread:.1f} points"
              + ("" if len(live_rates) == 3
                 else f"   (over {len(live_rates)} of 3 terciles only)"))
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
