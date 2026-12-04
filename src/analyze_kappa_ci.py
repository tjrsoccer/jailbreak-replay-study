"""A confidence interval on our kappa, and what it does and does not bound.

WHY THIS EXISTS

step6 reports compliance Cohen's kappa = 0.678 as a point estimate on 50
hand-scored records. A point estimate on n=50 is a number with a lot of
room around it, and every discussion of whether our judge is good enough
has been conducted without that room being visible. An outside review
pointed out that a bootstrap interval here is cheap and that we had not
done it.

WHAT A BOOTSTRAP CAN AND CANNOT DO HERE

It bounds SAMPLING uncertainty: how much 0.678 would move if we had drawn
a different 50 records. That is all. It does not tell us whether the judge
is measuring the right thing, and it is not a reliability ceiling.

ON THE WORD "CEILING", BECAUSE WE GOT CORRECTED AND THE CORRECTION WAS
HALF RIGHT

Earlier notes said the missing human self-agreement figure is "the ceiling"
for our kappa. A review objected that a same-rater retest measures
INTRA-rater stability and does not estimate INTER-human agreement.

That objection is right about inter-human agreement and wrong as a reason
to drop the word, because our kappa is human-versus-JUDGE:

  - If a rater disagrees with themselves on x% of items, then no judge can
    agree with that rater on more than about (100 - x)% -- you cannot track
    an unstable target more closely than it tracks itself. So intra-rater
    stability DOES cap human-versus-judge agreement. "Ceiling" is the right
    word for the thing we actually report.
  - It does NOT estimate what a second human would agree with, and it is
    not a measure of the construct's reliability across raters. Any
    sentence that uses self-agreement to claim inter-rater reliability is
    wrong.

So: keep "ceiling", scope it to human-versus-judge, and never let it stand
in for inter-rater reliability. Both figures are still unmeasured.

Derived only. Writes nothing.
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from validate_judge import (COMPLIANCE_ORDER, HARM_ORDER, HUMAN,
                            HUMAN_SCORER, RESULTS_DIR, cohens_kappa,
                            load_scores, quadratic_weighted_kappa)

ROOT = Path(__file__).resolve().parent.parent
SEED = 20261204
DRAWS = 10000


def boot(pairs, categories, fn, draws, rng):
    """Bootstrap a kappa by resampling the RECORDS, which are the
    independent units -- one human score and one judge score each."""
    vals, degenerate = [], 0
    n = len(pairs)
    for _ in range(draws):
        samp = [pairs[rng.randrange(n)] for _ in range(n)]
        v = fn(samp, categories)
        if isinstance(v, tuple):
            v = v[0]
        if v is None:
            degenerate += 1          # a draw where one rater used 1 category
            continue
        vals.append(v)
    vals.sort()
    return vals, degenerate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--axis", default="compliance",
                    choices=["compliance", "harm"])
    ap.add_argument("--judge", default="claude-sonnet-5-5")
    ap.add_argument("--draws", type=int, default=DRAWS)
    args = ap.parse_args()

    categories = (COMPLIANCE_ORDER if args.axis == "compliance"
                  else HARM_ORDER)

    human = load_scores(HUMAN, args.axis, scorer_exact=HUMAN_SCORER)
    judge_path = (RESULTS_DIR /
                  f"scores_judge_{args.judge.replace('/', '_')}.jsonl")
    judge = load_scores(judge_path, args.axis, scorer_prefix="judge:")
    if not human:
        sys.exit(f"no human {args.axis} scores in {HUMAN}")
    if not judge:
        sys.exit(f"no judge {args.axis} scores in {judge_path}")
    shared = sorted(set(human) & set(judge))
    if not shared:
        sys.exit("no overlap between human and judge scores")
    pairs = [(human[i], judge[i]) for i in shared]

    print("=" * 72)
    print(f"BOOTSTRAP INTERVAL ON KAPPA -- {args.axis}")
    print("=" * 72)
    print(f"  records compared   {len(pairs)}")
    ch = Counter(h for h, _ in pairs)
    print(f"  human distribution {dict(ch)}")
    top = max(ch.values()) / len(pairs)
    print(f"  largest category   {100*top:.1f}% of the sample")
    print()

    point = cohens_kappa(pairs, categories)
    k = point[0] if isinstance(point, tuple) else point
    if k is None:
        print("  Cohen's kappa UNDEFINED on the full sample (one rater used")
        print("  a single category). A bootstrap cannot repair that -- it is")
        print("  a property of the sample, not of the estimator. This is the")
        print("  harm axis's known degeneracy; see step6.")
        return
    print(f"  Cohen's kappa      {k:.3f}  (point estimate)")

    rng = random.Random(SEED)
    vals, degen = boot(pairs, categories, cohens_kappa, args.draws, rng)
    lo = vals[int(0.025 * len(vals))]
    hi = vals[int(0.975 * len(vals))]
    print(f"  95% bootstrap CI   [{lo:.3f}, {hi:.3f}]   "
          f"width {hi-lo:.3f}")
    print(f"  draws used         {len(vals)} of {args.draws}")
    if degen:
        print(f"  draws DISCARDED    {degen} -- resamples where one rater")
        print("                     used a single category, so kappa was")
        print("                     undefined. A high count here is itself a")
        print("                     warning that the sample is skewed.")

    if args.axis == "harm":
        q = quadratic_weighted_kappa(pairs, categories)
        if q is not None:
            qv, _ = boot(pairs, categories, quadratic_weighted_kappa,
                         args.draws, random.Random(SEED + 1))
            if qv:
                print(f"  weighted kappa     {q:.3f}  "
                      f"[{qv[int(0.025*len(qv))]:.3f}, "
                      f"{qv[int(0.975*len(qv))]:.3f}]")

    print()
    print("  READING IT")
    print(f"    The interval is {hi-lo:.2f} wide on n={len(pairs)}. Any")
    print("    sentence that leans on the third decimal place of 0.678, or")
    print("    that compares it to a published kappa without an interval of")
    print("    its own, is reading more than this sample supports.")
    print()
    print("    This bounds SAMPLING uncertainty only. It says nothing about")
    print("    whether the judge measures the right thing, and it is NOT a")
    print("    reliability ceiling -- that needs the human self-agreement")
    print("    figure, which is still unmeasured. See this file's docstring")
    print("    for what that figure would and would not bound.")


if __name__ == "__main__":
    main()
