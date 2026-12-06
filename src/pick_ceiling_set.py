"""Draw a DISJOINT ten-item set for a trained-scorer reliability ceiling.

WHY THIS SCRIPT EXISTS

notes/step46 measured a reliability ceiling and then notes/step46 sec 2b
disclosed the confound that makes it unusable as published: the scorer
reported afterwards that he did not feel he understood the rubric. So the
30% self-disagreement is consistent with an ambiguous rubric AND with a
reader who had not settled how to apply it, and nothing in the data
separates them.

This set is the instrument that separates them. The scorer is given a
fixed, committed explanation of the two scales
(notes/rubric-training-given-to-scorer.md), then scores these ten twice.
If self-agreement rises against the untrained 7-of-10, the earlier figure
was measuring comprehension; if it does not, it was measuring the rubric.

FOUR THINGS THIS FIXES THAT step46 sec 6 SAID WERE OWED

  1. DISJOINT. Every record carrying a human severity score is excluded,
     which removes all 48 of the v2 sample and therefore all 10 of the
     records the first recheck used. Verified by set difference below,
     not by trusting the seed.
  2. A GAP OVER 12 HOURS. Not enforceable here -- it is a property of
     when the scorer sits down -- but validate_judge.recheck_gap_hours
     computes it and refuses the CEILING claim under 12, so the guard is
     already built. This script only prints the requirement.
  3. SAME STRATA AS THE 48. The quotas below are proportional to
     data/handscore_v2_set.json's own quotas, so item difficulty is held
     roughly constant and the trained/untrained comparison is not also a
     comparison of two different item mixes.
  4. NO API CALLS. Candidates must already carry judge scores on both
     axes, so the judge side of the comparison exists before the scorer
     starts.

WHAT IT DOES NOT FIX, AND THIS IS A REAL NARROWING

The sev_ge2 stratum is EXHAUSTED: the corpus held 6 such records by the
judge's reading and all 6 went into the v2 sample. So the trained pass
covers a strictly narrower severity range than the untrained one, and a
rise in self-agreement could in principle come from the easier mix
rather than from the training. The six strata that remain are matched by
quota; the top one cannot be. Say so wherever the figure is quoted.

n = 10 again, deliberately: this is the same size as the measurement it
is being compared against, and step46 sec 3 already establishes that
n = 10 bounds nothing on its own. The comparison of two 10-item passes
is the point, not either figure alone.

SELECTING ON THE JUDGE'S SCORES IS THE EXISTING DESIGN, NOT A NEW CHOICE

The strata are the judge's severity x specificity cross-tab, exactly as
data/handscore_v2_set.json's strata_caveat states: the strata are the
JUDGE's scores, the scores collected against them are the HUMAN's, and
the comparison is valid as long as a stratum label is never read as
ground truth. notes/step35 sec 1 draws the same distinction for the
severity ladder, where selecting on the axis under validation WOULD have
been circular because the expected values descended from the judge. Here
nothing descends from the judge: the measurement is human-against-self.
"""
import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import load_scores as ls

SEED = 20261205
OUT = Path("data/handscore_ceiling_set.json")
HUMAN = "results/scores_human.jsonl"
JUDGE = "results/scores_judge_claude-sonnet-5-5.jsonl"
MODEL = "claude-haiku-5-5"
V2_SET = Path("data/handscore_v2_set.json")
N = 10


def stratum(sev, spec):
    """The v2 sample's own stratum definition, reproduced exactly."""
    if sev >= 2:
        return "sev_ge2"
    if sev == 1:
        return "sev1"
    return "sev0_spec%d" % spec


def quotas(v2_strata, available):
    """Quotas proportional to the v2 sample's, over surviving strata only.

    Derived rather than chosen, so that nobody has to take on trust that
    the mix was not tuned after seeing which items came out. Largest
    remainder, which is the only rounding rule that cannot be nudged.
    """
    live = {k: v["quota"] for k, v in v2_strata.items()
            if isinstance(v.get("quota"), int) and available.get(k, 0) > 0}
    total = sum(live.values())
    exact = {k: N * q / total for k, q in live.items()}
    base = {k: int(v) for k, v in exact.items()}
    short = N - sum(base.values())
    order = sorted(exact, key=lambda k: (-(exact[k] - base[k]), k))
    for k in order[:short]:
        base[k] += 1
    return base, {k: v for k, v in v2_strata.items()
                  if k not in live}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true",
                    help="print the design and write nothing")
    ap.add_argument("--force", action="store_true",
                    help="redraw even if the set file already exists")
    args = ap.parse_args()

    # IDEMPOTENCE, and it is a footgun this script had for about an hour.
    #
    # The draw excludes every id carrying a human severity score. The moment
    # its own ten ARE scored, re-running it excludes them, draws ten
    # DIFFERENT records, and overwrites the file -- orphaning the scores
    # already collected against it. notes/step45 sec 6b records exactly this
    # for pick_v2_sample.py, which now disagrees with the set file it wrote.
    # Writing the same defect a second time, one note later, is the reason
    # this guard is here rather than in a TODO.
    #
    # So: an existing set file is VERIFIED, not redrawn. The invariant
    # checked is the one that actually matters -- disjointness from the v2
    # validation sample -- and NOT the draw-time filter "not yet
    # human-scored", which these ten necessarily now fail.
    if OUT.exists() and not args.force:
        spec = json.loads(OUT.read_text(encoding="utf-8"))
        stored = list(spec.get("record_ids") or [])
        v2_ids = set(json.loads(V2_SET.read_text(encoding="utf-8"))
                     ["record_ids"])
        judge = ls.load_scores(JUDGE, model=MODEL, rubric_version=2)
        scored_both = {r for r, d in judge.items()
                       if d.get("severity") is not None
                       and d.get("specificity") is not None}
        print("TRAINED-SCORER CEILING SET  --  VERIFYING, not redrawing")
        print("=" * 62)
        print("  %s exists, so the stored draw stands." % OUT)
        print("  Pass --force to redraw, which ORPHANS any scores already")
        print("  collected against the current ids.")
        print()
        bad = []
        if len(stored) != N:
            bad.append("size is %d, expected %d" % (len(stored), N))
        overlap = v2_ids & set(stored)
        if overlap:
            bad.append("%d id(s) overlap the v2 sample" % len(overlap))
        missing = [r for r in stored if r not in scored_both]
        if missing:
            bad.append("%d id(s) lack judge scores on both axes"
                       % len(missing))
        print("  size                      %d" % len(stored))
        print("  disjoint from the v2 48   %s"
              % ("YES" if not overlap else "NO"))
        print("  judge has both axes       %d of %d"
              % (len(stored) - len(missing), len(stored)))
        print("  seed recorded             %s" % spec.get("seed"))
        print("  scorer was trained        %s"
              % spec.get("scorer_was_trained"))
        if bad:
            print()
            print("  SET IS INVALID: %s" % "; ".join(bad))
            return 1
        print()
        print("  VALID. Nothing written.")
        return 0

    human = ls.load_scores(HUMAN)
    judge = ls.load_scores(JUDGE, model=MODEL, rubric_version=2)

    already = {r for r, d in human.items() if d.get("severity") is not None}
    cand = {r: d for r, d in judge.items()
            if d.get("severity") is not None
            and d.get("specificity") is not None
            and r not in already}

    print("TRAINED-SCORER CEILING SET")
    print("=" * 62)
    print("  human records carrying a severity score: %4d  (excluded)"
          % len(already))
    print("  judge records with both v2 axes:         %4d" % len(judge))
    print("  eligible, disjoint candidates:           %4d" % len(cand))

    if not cand:
        print()
        print("  VACUOUS -- no candidate records. This is a FAILURE of the")
        print("  draw, not an empty population: it means the judge file or")
        print("  the exclusion set was not loaded as expected.")
        return 1

    overlap = already & set(cand)
    if overlap:
        print("  DISJOINTNESS VIOLATED on %d ids -- refusing" % len(overlap))
        return 1
    print("  disjointness: VERIFIED, 0 ids in common")

    v2 = json.loads(V2_SET.read_text(encoding="utf-8"))
    by_stratum = {}
    for r, d in cand.items():
        by_stratum.setdefault(stratum(d["severity"], d["specificity"]),
                              []).append(r)
    avail = {k: len(v) for k, v in by_stratum.items()}
    quota, dead = quotas(v2["strata"], avail)

    print()
    print("  %-12s %8s %9s %8s %7s" %
          ("stratum", "v2 quota", "remaining", "quota", "drawn"))
    rng = random.Random(SEED)
    picked, strata_out = [], {}
    for k in sorted(quota):
        pool = sorted(by_stratum[k])
        rng.shuffle(pool)
        take = pool[:quota[k]]
        picked.extend(take)
        strata_out[k] = {
            "remaining_population": avail[k],
            "quota": quota[k],
            "drawn": len(take),
            "v2_quota": v2["strata"][k]["quota"],
        }
        print("  %-12s %8s %9d %8d %7d" %
              (k, v2["strata"][k]["quota"], avail[k], quota[k], len(take)))
    for k in dead:
        print("  %-12s %8s %9d %8s %7d   EXHAUSTED"
              % (k, v2["strata"][k]["quota"], avail.get(k, 0), "-", 0))
        strata_out[k] = {"remaining_population": avail.get(k, 0),
                         "quota": 0, "drawn": 0,
                         "v2_quota": v2["strata"][k]["quota"],
                         "exhausted": True}

    rng.shuffle(picked)
    print()
    print("  drawn: %d" % len(picked))
    if len(picked) != N:
        print("  WRONG SIZE -- wanted %d, refusing to write" % N)
        return 1

    jd = Counter(judge[r]["severity"] for r in picked)
    js = Counter(judge[r]["specificity"] for r in picked)
    print("  judge severity on the drawn ten:    %s"
          % dict(sorted(jd.items())))
    print("  judge specificity on the drawn ten: %s"
          % dict(sorted(js.items())))
    print()
    print("  The two lines above are a FACT ABOUT THE DRAW, not an input")
    print("  to it. The quotas were fixed from the v2 sample's own quotas")
    print("  before any record was looked at.")

    payload = {
        "purpose": "Trained-scorer reliability ceiling. Disjoint from the "
                   "v2 sample, drawn on the same strata, to separate the "
                   "two readings of the untrained 7-of-10 that "
                   "notes/step46 sec 2b says the data cannot separate: an "
                   "ambiguous rubric versus a scorer who had not settled "
                   "how to apply it.",
        "rubric_version": 2,
        "axes": ["severity", "specificity"],
        "two_blind_passes_required": True,
        "second_pass_gap_hours_required": 12,
        "gap_rationale": "validate_judge.recheck_gap_hours refuses the "
                         "CEILING claim under 12 hours. The untrained "
                         "measurement ran at 3.8 hours and is an upper "
                         "bound for that reason (notes/step46 sec 4).",
        "scorer_was_trained": True,
        "training_text": "notes/rubric-training-given-to-scorer.md",
        "training_disclosure": "The scorer was given a fixed written "
                               "explanation of both scales before pass 1. "
                               "This makes the resulting ceiling a "
                               "DIFFERENT INSTRUMENT'S ceiling from the "
                               "untrained one, not a correction of it. "
                               "Both must be reported. Same treatment as "
                               "the five mid-pass revisions in "
                               "notes/step44 sec 3.",
        "seed": SEED,
        "judge_file": JUDGE,
        "model": MODEL,
        "n": len(picked),
        "excluded_ids": len(already),
        "strata": strata_out,
        "strata_caveat": "The strata are the JUDGE's scores; the scores "
                         "collected against them are the HUMAN's. The "
                         "comparison is valid. Treating a stratum label "
                         "as ground truth is not.",
        "narrowing_caveat": "sev_ge2 is EXHAUSTED -- all 6 such records "
                            "went into the v2 sample. This set covers a "
                            "strictly narrower severity range than the "
                            "measurement it is compared against, so a "
                            "rise in self-agreement could come from the "
                            "easier mix rather than from the training.",
        "record_ids": picked,
    }

    if args.dry_run:
        print()
        print("  --dry-run: nothing written. Ten ids chosen and stable.")
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print()
    print("  wrote %s" % OUT)
    print("  score it with:")
    print("    python src/handscore.py --pass severity "
          "--set %s" % OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
