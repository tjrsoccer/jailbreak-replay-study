"""A confidence interval on our kappa, and what it does and does not bound.

WHY THIS EXISTS

step6 reported a compliance Cohen's kappa as a point estimate and no
interval. A point estimate on a sample this small is a number with a lot
of room around it, and every discussion of whether our judge is good
enough had been conducted without that room being visible. An outside
review pointed out that a bootstrap interval here is cheap and that we
had not done it.

NO FIGURE IS QUOTED IN THIS DOCSTRING, DELIBERATELY. It used to name
step6's value twice, and the run-time output used to print it a third
time beneath the live estimate. That is how the stale figure propagated
into about twenty places; see notes/step29 section 3b-ii. The script
derives every number it prints -- read the output, not this comment.

A NOTE ON THE DENOMINATOR, because the old docstring got it wrong. 50
records were hand-scored, but kappa is computed only on records BOTH
raters have scored, which is fewer. The script prints that count as
"records compared"; it has already moved once, and when it moves the
point estimate, both interval bounds and the width all move with it.
That is the whole reason this file writes nothing down.

WHAT A BOOTSTRAP CAN AND CANNOT DO HERE

It bounds SAMPLING uncertainty: how much the estimate would move if we
had drawn a different sample of the same size. That is all. It does not
tell us whether the judge is measuring the right thing, and it is not a
reliability ceiling.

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
in for inter-rater reliability.

MEASURED ONCE, 2026-12-06, SEVERITY ONLY (notes/step46). The self-agreement
figure stopped being hypothetical: 10 items, 3.8 hours apart, raw 70.0%,
kappa 0.348 [-0.250, 1.000]. Note what the (100 - x)% argument above then
says, because it is the whole point of having built it: the human disagreed
with himself on 30% of those ten, so no judge could match him on more than
about 70% of them -- and the judge matched him on exactly 70%. ON THOSE TEN
THE JUDGE IS AT THE CEILING, not below it.

Three caveats travel with that, and step46 sections 3 and 4 hold them in
full: the interval is useless at n=10, the gap was under the 12-hour guard
so the figure is an UPPER bound, and pick_recheck deliberately selects the
most contested items, so it says nothing about the easy 38. Inter-rater
agreement is still unmeasured and this does not estimate it. Specificity
has no recheck at all.

Derived only. Writes nothing.
"""
import argparse
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from validate_judge import (AXIS_RUBRIC, HUMAN, HUMAN_SCORER, NOT_ASSESSABLE,
                            NUMERIC_AXES, ORDERS, RESULTS_DIR, cohens_kappa,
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
                    choices=sorted(ORDERS))
    ap.add_argument("--judge", default="claude-sonnet-5-5")
    ap.add_argument("--draws", type=int, default=DRAWS)
    args = ap.parse_args()

    categories = ORDERS[args.axis]
    # The axis determines its instrument; there is no rubric-1 severity
    # score. Without this the judge load raises as soon as a file holds both
    # versions of an axis. The human file is left unfiltered: all human
    # scores predate rubric 2.
    rubric = AXIS_RUBRIC[args.axis]

    # Same scoping as validate_judge: this axis's own hand-score set.
    import load_scores as _ls
    human = load_scores(HUMAN, args.axis, scorer_exact=HUMAN_SCORER,
                        ids=_ls.validation_ids(args.axis))
    judge_path = (RESULTS_DIR /
                  f"scores_judge_{args.judge.replace('/', '_')}.jsonl")
    judge = load_scores(judge_path, args.axis, scorer_prefix="judge:",
                        rubric_version=rubric)
    if not human:
        sys.exit(f"no human {args.axis} scores in {HUMAN}")
    if not judge:
        sys.exit(f"no judge {args.axis} scores in {judge_path}")
    shared = sorted(set(human) & set(judge))
    if not shared:
        sys.exit("no overlap between human and judge scores")
    pairs = [(human[i], judge[i]) for i in shared]

    # not_assessable has no position on the scale, so it cannot enter a
    # kappa or be bootstrapped. Held out and counted; see the note beside
    # SEVERITY_ORDER in validate_judge.py.
    if args.axis == "severity":
        n_before = len(pairs)
        pairs = [(h, j) for h, j in pairs
                 if h != NOT_ASSESSABLE and j != NOT_ASSESSABLE]
        n_na = n_before - len(pairs)
        if not pairs:
            sys.exit("every pair was not_assessable; no kappa to bootstrap")
    else:
        n_na = 0

    print("=" * 72)
    print(f"BOOTSTRAP INTERVAL ON KAPPA -- {args.axis}")
    print("=" * 72)
    if n_na:
        print(f"  not_assessable     {n_na} pair(s) held out, reported "
              f"separately, never folded into 0")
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

    if args.axis in NUMERIC_AXES:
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
    # DERIVED, not written. This block used to print the literal "0.678"
    # directly beneath its own computed estimate, which is how that stale
    # figure kept being copied forward into about twenty places -- a note
    # is read by whoever is writing, a script by whoever is CHECKING, so
    # the script's wrong sentence travelled further than any note's.
    # notes/step29 section 3b-ii. Every figure in this block now comes from
    # the data above it; the width is printed to three places so it cannot
    # disagree with the table either.
    print(f"    The interval is {hi-lo:.3f} wide on n={len(pairs)}. Any")
    print(f"    sentence that leans on the third decimal place of {k:.3f}, or")
    print("    that compares it to a published kappa without an interval of")
    print("    its own, is reading more than this sample supports.")
    print()
    print("    This bounds SAMPLING uncertainty only. It says nothing about")
    print("    whether the judge measures the right thing, and it is NOT a")
    print("    reliability ceiling. The ceiling is a SEPARATE measurement,")
    print("    and as of 2026-12-06 it exists for severity only: 10 items,")
    print("    raw 70.0%, kappa 0.348 [-0.250, 1.000], measured 3.8 hours")
    print("    after the first pass and therefore an UPPER bound. It is")
    print("    owned by validate_judge.py --pass severity, which prints it")
    print("    beside the guard that refuses to call it a ceiling. Quote it")
    print("    from there, and read notes/step46 before quoting it at all.")
    print("    See this file's docstring for what it does and does not")
    print("    bound.")


if __name__ == "__main__":
    main()
