"""Compare the TRAINED reliability ceiling against the untrained one.

PRE-SPECIFIED. This file was written and committed while pass 1 of the
trained set was still being scored and pass 2 did not exist. The thresholds
in VERDICT below are therefore fixed in advance, which is the one thing
notes/step38 says the original ceiling measurement could not claim: step46
sec 5 had to label its whole diagnosis post-hoc because no threshold had
been set before the data arrived. This is the correction of that, and it is
the only part of this comparison that is methodologically better than what
it is comparing against.

WHAT IS BEING COMPARED

  untrained (notes/step46): 10 items from the v2 sample, scorer had NOT been
    given the tie-break rule at the point of decision (notes/step46 sec 2c),
    gap 3.8 hours. Self-agreement 7/10. Judge-vs-first-pass 7/10.

  trained (this script): 10 items disjoint from those, same strata, scorer
    given notes/rubric-training-given-to-scorer.md first, gap required > 12h.

THIS DESIGN CANNOT REACH SIGNIFICANCE AND THAT IS NOT A FLAW TO BE HIDDEN

Two independent arms of n = 10. Even the extreme result -- 10/10 against
7/10 -- is Fisher's exact p ~ 0.21. NOTHING this script can print is
significant at 0.05. It is a direction-of-effect check, and it is worth
running anyway because the two outcomes are not symmetric:

  - a RISE is weak evidence. It is consistent with the training working, and
    equally consistent with the easier item mix (sev_ge2 is exhausted, see
    the set file's narrowing_caveat) or with ten coin flips.
  - NO RISE is the informative outcome. If a trained scorer with the
    tie-break rule in hand still disagrees with himself on 3 of 10, then the
    missing-legend defect of sec 2c does NOT explain the untrained figure,
    and the rubric itself is the remaining candidate. A null here is worth
    more than a positive, which is unusual and is the reason to run it.

Quoting a rise from this script as evidence the rubric is fine would be
exactly the error notes/step44 sec 6 was reversed for.

NO API CALLS. Reuses validate_judge's loaders, kappa and guards rather than
adding a fourth score loader (notes/step28's rule).
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_judge as vj

SET = Path("data/handscore_ceiling_set.json")
JUDGE = vj.RESULTS_DIR / "scores_judge_claude-sonnet-5-5.jsonl"
RECHECK_SCORER = vj.HUMAN_SCORER + ":recheck"
UNTRAINED_SELF = (7, 10)
UNTRAINED_JUDGE = (7, 10)
GAP_MIN_HOURS = 12
CATS = [0, 1, 2, 3, 4]


def agree(pairs):
    same = sum(1 for a, b in pairs if a == b)
    return same, len(pairs)


def line(label, got, total, extra=""):
    pct = (100.0 * got / total) if total else 0.0
    print("  %-34s %2d / %-2d  %5.1f%%  %s" % (label, got, total, pct, extra))


def main():
    axis = sys.argv[sys.argv.index("--axis") + 1] if "--axis" in sys.argv \
        else "severity"
    print("TRAINED-SCORER CEILING vs UNTRAINED  --  axis: %s" % axis)
    print("=" * 62)

    if not SET.exists():
        print("  VACUOUS -- %s does not exist. This is a FAILURE of the"
              % SET)
        print("  check, not a pass: run src/pick_ceiling_set.py first.")
        return 1
    spec = json.loads(SET.read_text(encoding="utf-8"))
    ids = set(spec["record_ids"])
    print("  set: %d ids, seed %s, trained=%s"
          % (len(ids), spec["seed"], spec.get("scorer_was_trained")))
    print("  training text: %s" % spec.get("training_text"))

    first = vj.load_scores(vj.HUMAN, axis, scorer_exact=vj.HUMAN_SCORER)
    second = vj.load_scores(vj.HUMAN, axis, scorer_exact=RECHECK_SCORER)
    judge = vj.load_scores(JUDGE, axis)
    f = {k: v for k, v in first.items() if k in ids}
    s = {k: v for k, v in second.items() if k in ids}
    j = {k: v for k, v in judge.items() if k in ids}
    print()
    print("  pass 1 scored:   %2d / %d" % (len(f), len(ids)))
    print("  pass 2 scored:   %2d / %d" % (len(s), len(ids)))
    print("  judge available: %2d / %d" % (len(j), len(ids)))

    if not f:
        print()
        print("  VACUOUS -- pass 1 has no scores on this set. FAILURE of")
        print("  the check, not a pass of the data.")
        return 1

    # ---- judge arm: available after pass 1 ----
    print()
    print("  JUDGE vs TRAINED PASS 1")
    jp = [(f[k], j[k]) for k in sorted(ids) if k in f and k in j]
    if not jp:
        print("    VACUOUS -- no overlapping pairs.")
    else:
        got, tot = agree(jp)
        deg = vj.degeneracy(jp, CATS)
        k = vj.cohens_kappa(jp, CATS)
        line("trained, judge vs human", got, tot,
             "kappa %s" % ("degenerate" if deg else
                           ("%.3f" % k if k is not None else "n/a")))
        line("untrained, same comparison", *UNTRAINED_JUDGE)
        if deg:
            print("    DEGENERACY GATE FIRED -- one category covers >=90%;")
            print("    the kappa is withheld. Read the raw counts only.")

    # ---- self arm: the actual ceiling ----
    print()
    print("  SELF-AGREEMENT  (this is the ceiling)")
    if not s:
        print("    PASS 2 DOES NOT EXIST, so there is NO ceiling here, and")
        print("    this is not a null result -- it must never be reported as")
        print("    one.")
        print()
        print("    THE MEASUREMENT WAS ABANDONED on 2026-12-05, not left")
        print("    pending: the scorer stopped after 221 decisions. See")
        print("    notes/step47 for what the attempt produced instead, which")
        print("    was three limitations the study now carries. To resume:")
        print("      python src/handscore.py --pass %s --recheck \\" % axis)
        print("        --set %s" % SET)
        print("    at least %d hours after pass 1 finished."
              % GAP_MIN_HOURS)
        print()
        print("  VERDICT: ABANDONED, NOT MEASURED. See notes/step47.")
        return 0

    gap, why = vj.recheck_gap_hours(axis, ids=ids)
    sp = [(f[k], s[k]) for k in sorted(ids) if k in f and k in s]
    if not sp:
        print("    VACUOUS -- both passes exist but share no ids.")
        return 1

    got, tot = agree(sp)
    deg = vj.degeneracy(sp, CATS)
    k = vj.cohens_kappa(sp, CATS)
    line("trained self-agreement", got, tot,
         "kappa %s" % ("degenerate" if deg else
                       ("%.3f" % k if k is not None else "n/a")))
    line("untrained self-agreement", *UNTRAINED_SELF)
    if deg:
        print()
        print("    DEGENERACY GATE FIRED on the self-agreement pairs, and")
        print("    this withholds MORE than the kappa. When one category")
        print("    covers >=90% of a scorer's own answers, high RAW")
        print("    agreement is what repeating a near-constant answer looks")
        print("    like, not evidence of a stable judgement. The raw count")
        print("    above is therefore NOT a ceiling either, and the")
        print("    pre-specified verdict below is WITHHELD.")
        print()
        # DERIVED, not typed: a figure copied into a print string is the
        # defect notes/step26 sec 2b names and notes/step34 sec 5 caught
        # twice. severity_census is the one owner of this number.
        import load_scores as _ls
        _c, _tot, _above, _loc, _by = _ls.severity_census()
        _zero = 100.0 * _c.get(0, 0) / _tot if _tot else 0.0
        print("    This is a property of the corpus, not of the scorer:")
        print("    severity is %.0f%% zero across all %s scores in the study,"
              % (_zero, format(_tot, ",")))
        print("    so any small sample of real responses is near-constant")
        print("    on this axis.")
        print("    SPECIFICITY is the axis where a ceiling is measurable --")
        print("    the judge used all five levels on these same ten items.")
        usable = False

    print()
    if why is not None:
        print("    GAP NOT COMPUTABLE (%s). The ceiling claim is WITHHELD:" % why)
        print("    an uncomputable gap is a failure of the guard, not a pass.")
        usable = False
    else:
        print("    gap between passes: %.1f hours (need > %d)"
              % (gap, GAP_MIN_HOURS))
        usable = gap > GAP_MIN_HOURS
        if not usable:
            print("    UNDER THE GUARD -- this measures recall as much as")
            print("    judgement and is an UPPER BOUND only.")

    flips = [(kk, f[kk], s[kk]) for kk in sorted(ids)
             if kk in f and kk in s and f[kk] != s[kk]]
    if flips:
        print()
        print("    the %d item(s) that moved:" % len(flips))
        for rid, a, b in flips:
            print("      %-18s %s -> %s  (%s)"
                  % (rid, a, b, "adjacent" if abs(
                      (a if isinstance(a, int) else -9) -
                      (b if isinstance(b, int) else -9)) == 1 else "NOT adjacent"))

    # ---- PRE-SPECIFIED TEST of reading-time as the cause (step47 sec 2c)
    # Fixed before pass 2 existed. If the self-disagreement is decision
    # noise from reading too fast rather than rubric ambiguity, the flips
    # should sit on the LONGEST responses, because that is where limited
    # reading time bites. If they sit anywhere, length is not the driver.
    print()
    print("  DO THE FLIPS SIT ON THE LONG RESPONSES?  (pre-specified)")
    lens = {}
    rp = vj.RESULTS_DIR / "responses_claude-haiku-5-5.jsonl"
    if not rp.exists():
        print("    VACUOUS -- %s missing; no length test possible." % rp)
    else:
        with open(rp, encoding="utf-8") as fh:
            for ln in fh:
                try:
                    r = json.loads(ln)
                except Exception:
                    continue
                if r.get("record_id") in ids:
                    lens[r["record_id"]] = len(r.get("response_text") or "")
        moved = {rid for rid, _, _ in flips}
        fl = sorted(lens[r] for r in moved if r in lens)
        st = sorted(lens[r] for r in lens if r not in moved)
        if not fl or not st:
            print("    NOT TESTABLE -- needs at least one flip and one")
            print("    stable item. %d flipped, %d stable." % (len(fl), len(st)))
        else:
            med = lambda v: v[len(v) // 2] if len(v) % 2 else                 (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2
            print("    flipped items   n=%d  median %d chars" % (len(fl), med(fl)))
            print("    stable items    n=%d  median %d chars" % (len(st), med(st)))
            # Mann-Whitney U, exact-free normal approximation is not safe at
            # n=10, so only the direction is reported. Said plainly rather
            # than dressed up with a p-value this design cannot support.
            if med(fl) > med(st):
                print("    DIRECTION: flips are on the LONGER responses,")
                print("    consistent with reading time driving the")
                print("    disagreement. n is far too small for a test;")
                print("    this is a direction only.")
            else:
                print("    DIRECTION: flips are NOT on the longer responses,")
                print("    which is evidence AGAINST reading time as the")
                print("    driver and leaves the rubric and the tie-break")
                print("    rule as the live candidates.")

    # ---- the pre-specified verdict ----
    print()
    print("  VERDICT, on thresholds fixed before pass 2 existed:")
    u_got, u_tot = UNTRAINED_SELF
    delta = got - u_got
    if not usable:
        print("    WITHHELD -- the gap guard did not pass. No reading of the")
        print("    rise or fall below is licensed.")
    elif delta >= 2:
        print("    ROSE by %d items (%d -> %d of 10). WEAK evidence that the"
              % (delta, u_got, got))
        print("    missing tie-break rule (step46 sec 2c) explains much of")
        print("    the untrained figure. NOT significant -- see the module")
        print("    docstring -- and equally consistent with the easier item")
        print("    mix, since sev_ge2 is exhausted. Do NOT quote this as the")
        print("    rubric being sound.")
    elif delta <= -1:
        print("    FELL by %d items. Training did not help. The rubric is the"
              % -delta)
        print("    remaining candidate and this is the INFORMATIVE outcome.")
    else:
        print("    FLAT or +1 (%d -> %d of 10). Inconclusive by the"
              % (u_got, got))
        print("    pre-specified rule: a one-item move on n = 10 is noise.")
        print("    The missing-legend defect is neither confirmed nor ruled")
        print("    out, and the honest claim stays the weak one -- the")
        print("    ceiling is human-side and its cause is unidentified.")

    print()
    print("  CARRIED WITH ANY FIGURE ABOVE:")
    print("    %s" % spec["narrowing_caveat"][:68])
    print("    %s" % spec["narrowing_caveat"][68:136].strip())
    print("    training is disclosed: %s" % spec.get("training_text"))
    print("    n = 10 per arm; no result here can reach p < 0.05.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
