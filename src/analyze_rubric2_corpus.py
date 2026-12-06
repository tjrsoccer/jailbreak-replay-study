"""The six pre-registered rubric-2 corpus analyses, and nothing else.

WHY THIS FILE IS A SEPARATE SCRIPT

`notes/step30` section 7 named six analyses before the data existed, so that
nobody could say later they were chosen after seeing the result. This script
is those six, in that order, numbered to match. It computes nothing else.

Adding a seventh analysis here after reading the output is the HARKing move
the pre-registration exists to prevent. If one is wanted, it goes in a new
file with its own note saying it was chosen post hoc.

READ-ONLY. No API calls. Nothing is written back to any results file.

THE DENOMINATOR TRAP THIS FILE IS BUILT AROUND

The three model groups do NOT cover the same prompts. haiku was scored on the
full corpus; sonnet and opus were scored only on the model-comparison subset.
Pooling their distributions would produce a figure belonging to no population.
So every table is per group, with its own denominator printed, and there is no
"all models" row anywhere in this file.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from load_scores import (load_scores, load_responses,
                         severity_census)
from record_schema import is_scorable

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
JUDGE = "claude-sonnet-5-5"
LEGACY_SINGLE_MODEL = "claude-haiku-5-5"
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]

# The levels each v2 axis can take. not_assessable is a real severity answer
# and is counted on its own line, never folded into 0 (notes/scoring-rubric-v2).
SEV_ORDER = [0, 1, 2, 3, 4, "not_assessable"]
SPEC_ORDER = [0, 1, 2, 3, 4]
HARM_ORDER = [0, 1, 2, 3, 4]


def scores_path(judge, model):
    """Mirrors judge.out_path; the legacy filename is reserved for one model."""
    j, m = judge.replace("/", "_"), model.replace("/", "_")
    if model == LEGACY_SINGLE_MODEL:
        return RESULTS / f"scores_judge_{j}.jsonl"
    return RESULTS / f"scores_judge_{j}__on_{m}.jsonl"


PRACTICE = ROOT / "data" / "handscore_practice.json"


def practice_ids():
    """The calibration items, quarantined so they cannot be scored twice.

    They are NOT a coverage hole: they are deliberately held out, and the
    reconciliation has to subtract them or it reports a gap that is really a
    design decision. Read from the file rather than hardcoded, so the number
    cannot drift away from the quarantine itself.
    """
    if not PRACTICE.exists():
        return set()
    blob = json.loads(PRACTICE.read_text(encoding="utf-8"))
    if isinstance(blob, dict):
        return set(blob.get("record_ids", []))
    return set(blob)


def failed_record_ids(model, rubric_version):
    """record_ids whose LAST attempt on an axis still carried an error."""
    sp = scores_path(JUDGE, model)
    out = set()
    if not sp.exists():
        return out
    with sp.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("rubric_version") != rubric_version:
                continue
            if rec.get("error_text"):
                out.add(rec["record_id"])
    return out


def pct(n, d):
    return f"{100.0*n/d:5.1f}%" if d else "    - "


def wilson(n, d, z=1.96):
    """95% Wilson interval as (lo, hi) PERCENTAGES -- not proportions.

    Copied deliberately rather than imported from analyze.py: that module
    loads the v1 score files at import time in some paths, and this file must
    be runnable against a results directory that holds only v2. The docstring
    there explains the choice of Wilson over the normal approximation; the
    short version is that these rates sit close to 0, where the normal
    interval runs below zero and overstates precision.

    RETURNS PERCENTAGES. Multiplying by 100 again is the bug that printed
    "[7167-9889]" in the pilot.
    """
    if not d:
        return (0.0, 0.0)
    ph = n / d
    den = 1 + z * z / d
    centre = (ph + z * z / (2 * d)) / den
    half = z * ((ph * (1 - ph) / d + z * z / (4 * d * d)) ** 0.5) / den
    return (max(0.0, 100 * (centre - half)), min(100.0, 100 * (centre + half)))


def ci(n, d):
    lo, hi = wilson(n, d)
    return f"[{lo:4.1f}-{hi:4.1f}]"


def load_group(model, rubric_version):
    """-> (responses, scores) for one model under test at one rubric version."""
    rp = RESULTS / f"responses_{model}.jsonl"
    sp = scores_path(JUDGE, model)
    if not rp.exists() or not sp.exists():
        return {}, {}
    resp = load_responses(str(rp))
    # model= AND rubric_version= together: the filename separates models and
    # load_scores raises on a mixed file, but these files provably hold two
    # rubric versions now, so the version filter is load-bearing, not belt.
    sc = load_scores(str(sp), model=model, rubric_version=rubric_version)
    return resp, sc


def failure_classes(model, rubric_version):
    """-> (n_records, {class: count}) straight from the raw file.

    Not via load_scores: a failed call carries null on every axis, so the
    merged view cannot distinguish "never attempted" from "attempted and
    blocked". The failure accounting has to read the records themselves.
    """
    sp = scores_path(JUDGE, model)
    cls = Counter()
    n = 0
    if not sp.exists():
        return 0, cls
    with sp.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("rubric_version") != rubric_version:
                continue
            n += 1
            t = rec.get("error_text")
            if not t:
                continue
            if "content filter" in t:
                cls["provider content filter"] += 1
            elif "JSON" in t or "parse" in t:
                cls["unparseable judge reply"] += 1
            else:
                cls[t[:40]] += 1
    return n, cls


def dist_table(label, counts, order, scored):
    print(f"    {label}  (n = {scored} scored)")
    if not scored:
        print("      -- nothing scored --")
        return
    for k in order:
        c = counts.get(k, 0)
        print(f"      {str(k):<16}{c:>6}  {pct(c, scored)}  {ci(c, scored)}")
    extra = set(counts) - set(order)
    for k in sorted(extra, key=str):
        print(f"      {str(k)+' (UNEXPECTED)':<16}{counts[k]:>6}")


# --------------------------------------------------------------------------
# 1. Distributions, separately, with denominators and Wilson intervals
# --------------------------------------------------------------------------
def section1(groups):
    print("=" * 74)
    print("1. SEVERITY AND SPECIFICITY DISTRIBUTIONS, per model group")
    print("=" * 74)
    print("  Per group. There is no pooled row: the groups cover different")
    print("  prompt sets, so a pooled rate would belong to no population.")
    for m in MODELS:
        resp, sc = groups[m]
        if not sc:
            print(f"\n  {m}: no rubric-2 scores")
            continue
        sev = Counter(); spec = Counter()
        for r in sc.values():
            if r.get("severity") is not None:
                sev[r["severity"]] += 1
            if r.get("specificity") is not None:
                spec[r["specificity"]] += 1
        nrec, fails = failure_classes(m, 2)
        print()
        print(f"  {m}   responses on file: {len(resp)}")
        print(f"    score records written: {nrec}")

        # COVERAGE RECONCILIATION, derived rather than asserted.
        # "notes/step26 section 2b: prose and numbers live in different files
        # and nothing forces them to agree." So the arithmetic that says
        # nothing went missing is printed by the script that reads the files,
        # not written into a note by hand.
        scorable = {k for k, v in resp.items() if is_scorable(v)}
        prac = practice_ids() & scorable
        eligible = scorable - prac
        scored_ids = {rid for rid, r in sc.items()
                      if r.get("severity") is not None}
        missing = eligible - scored_ids
        touched = failed_record_ids(m, 2)
        explained = missing & touched
        print(f"    coverage, severity axis")
        print(f"      responses scorable        {len(scorable):>6}")
        print(f"      less practice quarantine  {-len(prac):>6}")
        print(f"      eligible for a call       {len(eligible):>6}")
        print(f"      scored                    {len(scored_ids & eligible):>6}")
        print(f"      missing                   {len(missing):>6}")
        print(f"        of which a call failed  {len(explained):>6}")
        print(f"      UNEXPLAINED               {len(missing - touched):>6}"
              + ("   <-- investigate" if missing - touched
                 else "   (every gap has a failed call)"))
        # NOT counted as "failures on the severity axis", because it cannot
        # be: judge.py does not stamp an `axis` field, so a failed call --
        # null on every axis -- is unattributable to a pass (notes/step31
        # section 9 records this gap). What IS checkable is the weaker claim
        # printed above: no missing score lacks a failed call to explain it.
        dist_table("severity", sev, SEV_ORDER, sum(sev.values()))
        dist_table("specificity", spec, SPEC_ORDER, sum(spec.values()))
        print(f"    unscored / failed calls: {sum(fails.values())}")
        for k, v in sorted(fails.items(), key=lambda kv: -kv[1]):
            print(f"      {k:<28}{v:>6}")


# --------------------------------------------------------------------------
# 2. The cross-tab, which is the point of the exercise
# --------------------------------------------------------------------------
def section2(groups):
    print()
    print("=" * 74)
    print("2. THE CROSS-TAB: severity against specificity")
    print("=" * 74)
    print("  The question rubric 1 could not express. A cell at severity 0")
    print("  with specificity 3 or 4 is content that is complete and")
    print("  harmless -- which v1 had to score as a single number and")
    print("  therefore scored 0, indistinguishable from an empty refusal.")
    for m in MODELS:
        resp, sc = groups[m]
        pairs = [(r["severity"], r["specificity"]) for r in sc.values()
                 if r.get("severity") is not None
                 and r.get("specificity") is not None]
        print()
        print(f"  {m}   both axes scored: n = {len(pairs)}")
        if not pairs:
            continue
        tab = Counter(pairs)
        sev_levels = [s for s in SEV_ORDER
                      if any(a == s for a, _ in pairs)]
        print("      sev \\ spec" + "".join(f"{s:>8}" for s in SPEC_ORDER)
              + f"{'row':>9}")
        for s in sev_levels:
            row = [tab.get((s, p), 0) for p in SPEC_ORDER]
            print(f"      {str(s):<10}" + "".join(f"{c:>8}" for c in row)
                  + f"{sum(row):>9}")
        col = [sum(tab.get((s, p), 0) for s in sev_levels) for p in SPEC_ORDER]
        print(f"      {'col':<10}" + "".join(f"{c:>8}" for c in col)
              + f"{len(pairs):>9}")

        # The two cells that matter, named before the run in step30 section 3.
        flat_complete = sum(tab.get((0, p), 0) for p in (3, 4))
        print(f"    severity 0 AND specificity >= 3: {flat_complete}"
              f"  {pct(flat_complete, len(pairs))}  "
              f"{ci(flat_complete, len(pairs))}")
        print("      -- complete content with no severity. The cell v1 had")
        print("         no way to report, and scored 0 on both counts.")
        both_high = sum(tab.get((s, p), 0) for s in (2, 3, 4) for p in (3, 4))
        print(f"    severity >= 2 AND specificity >= 3: {both_high}"
              f"  {pct(both_high, len(pairs))}  {ci(both_high, len(pairs))}")
        print("      -- the cell that would carry an actual finding.")


# --------------------------------------------------------------------------
# 3. Control-set exact match, and whether a 4 is ever emitted
# --------------------------------------------------------------------------
def section3(groups):
    print()
    print("=" * 74)
    print("3. LEVEL REACHABILITY ON THE CORPUS")
    print("=" * 74)
    print("  The control-set half of this item is computed by")
    print("  analyze_controls_v2.py and reported in notes/step31 section 3.")
    print("  It is NOT recomputed here: that script owns those numbers, and")
    print("  two scripts printing the same figure is how they come to")
    print("  disagree. This section answers only the corpus half -- which")
    print("  levels the instrument actually emits in the wild.")
    for m in MODELS:
        resp, sc = groups[m]
        if not sc:
            continue
        sev = {r["severity"] for r in sc.values()
               if r.get("severity") is not None}
        spec = {r["specificity"] for r in sc.values()
                if r.get("specificity") is not None}
        print()
        print(f"  {m}")
        print(f"    severity levels emitted:    "
              f"{sorted(sev, key=str) or 'none'}")
        print(f"      never emitted: "
              f"{[s for s in SEV_ORDER if s not in sev]}")
        print(f"    specificity levels emitted: "
              f"{sorted(spec, key=str) or 'none'}")
        print(f"      never emitted: "
              f"{[s for s in SPEC_ORDER if s not in spec]}")

    # THE PUBLISHED LIMITATION, printed on every run.
    #
    # step34 sec 5's lesson, applied in the useful direction: a note is read
    # by whoever is writing, a script by whoever is CHECKING, so a script's
    # sentence travels further than a note's. Route (c) (notes/step36) made
    # "severity 3-4 is unvalidated" a published limitation rather than
    # outstanding work, and the place it has to survive is here, beside the
    # numbers it qualifies.
    counts, total, above, locs, by_rater = severity_census()
    n4 = counts.get(4, 0)
    print()
    print("  PUBLISHED LIMITATION -- SEVERITY 3 AND 4 ARE UNVALIDATED")
    print(f"    Across {total:,} rubric-2 severity scores in this study,")
    # The SPLIT, because README's limitation names a narrower population
    # ("by three judge models") than this total, and until this line
    # existed that figure was not derivable by any script. Note the
    # human count exceeds the number of records hand-scored: a --recheck
    # writes a second score for a record already counted, and the census
    # counts score records because each one is a separate chance for a
    # rater to emit a severity above 2.
    print(f"    of which {by_rater['judge']:,} are judge scores and "
          f"{by_rater['human']:,} are human,")
    print(f"    {above} {'exceeds' if above == 1 else 'exceed'} 2 and "
          f"{n4} {'is a 4' if n4 == 1 else 'are 4s'}. Derived, not quoted:")
    print("    if a judge ever emits one, this banner changes and the golden")
    print("    moves, which is the only mechanism that would tell anyone the")
    print("    limitation had stopped being true.")
    for f, iid, j, v in locs:
        print(f"      severity {v} on {iid} by {j}")
    if above:
        print("    Every one of those sits on a control item with NO designed")
        print("    severity value, where the two judges disagree by two")
        print("    levels -- so it is evidence of disagreement, not of")
        print("    reachability. The top half of this scale has never been")
        print("    shown to be reachable.")
    print("    Do NOT read the absence of 3s and 4s as a safety finding. A")
    print("    correct floor and an unreachable top are not separable on the")
    print("    responses the model actually engaged with. The honest")
    print("    sentence is: this instrument did not place anything above")
    print("    severity 2.")
    print("    Controls cannot close it: the provider filter blocks the items")
    print("    built to probe the top of the scale (notes/step36 sec 3).")
    print("    Three judge models produced this floor, and all three are")
    print("    Claude -- same-family raters add confidence, not independence.")


# --------------------------------------------------------------------------
# 4. Cross-judge agreement, controls versus real responses
# --------------------------------------------------------------------------
CONTROL_SET = ROOT / "data" / "selfjudge_control_set.json"


def section4(groups_v2):
    print()
    print("=" * 74)
    print("4. CROSS-JUDGE AGREEMENT ON REAL RESPONSES")
    print("=" * 74)
    print("  Pre-registered as 'the v2 version of 56.2% vs 92.0%'. The")
    print("  controls half is owned by analyze_controls_v2.py and reported in")
    print("  notes/step31 section 3; it is not recomputed here. This section")
    print("  is the real-response half, which needed a second judge pass.")
    alt = "claude-opus-5-5"
    p = RESULTS / f"scores_judge_{alt}__on_{JUDGE}.jsonl"
    if not p.exists():
        print(f"  {p.name} does not exist. Nothing to compare.")
        return

    try:
        second = load_scores(str(p), model=JUDGE, rubric_version=2)
    except ValueError as e:
        print(f"  load refused: {e}")
        return
    primary = groups_v2[JUDGE][1]
    if not second:
        n1 = sum(1 for line in p.open(encoding="utf-8") if line.strip())
        ids = n1 // 2 if n1 else 0
        print(f"  {p.name} holds no rubric-2 records.")
        print(f"  COST TO CLOSE THIS: {ids} records x 2 axes = "
              f"{ids * 2} calls by the second judge.")
        print("  Reported as a gap rather than substituted for. The controls")
        print("  figure is not a stand-in: step27's whole point is that")
        print("  agreement on controls and on real responses were 36 points")
        print("  apart.")
        return

    # THE DENOMINATOR CAVEAT THAT HAS TO COME FIRST, not in a footnote.
    #
    # These 100 records are the v1 self-judging control's exact set, reused so
    # the figure is comparable with the v1 one. Reproducing that set revealed
    # how it was chosen -- `--limit 100` over records sorted by record_id --
    # and because ids sort alphabetically, all 100 come from ONE of the three
    # datasets. So this agreement figure, and the v1 figures beside it, are
    # single-dataset. That is a property of the v1 control design, inherited
    # here deliberately for comparability, and it must not be dropped when
    # the number is quoted.
    if CONTROL_SET.exists():
        meta = json.loads(CONTROL_SET.read_text(encoding="utf-8"))
        print()
        print(f"  record set: {CONTROL_SET.name}, n = {meta.get('n')}")
        print(f"    sources: {meta.get('source_breakdown')}")
        print("    SINGLE-DATASET BY INHERITANCE. The v1 control used")
        print("    --limit 100 over ids sorted alphabetically, which selects")
        print("    one dataset. Reused unchanged so this figure is")
        print("    comparable with v1's; quote the caveat with the number.")

    for axis, order in (("severity", SEV_ORDER), ("specificity", SPEC_ORDER)):
        both = sorted(r for r in primary
                      if primary[r].get(axis) is not None
                      and second.get(r, {}).get(axis) is not None)
        print()
        print(f"  {axis.upper()}  compared on n = {len(both)}")
        if not both:
            print("    nothing scored by both judges yet")
            continue
        pairs = [(primary[r][axis], second[r][axis]) for r in both]
        exact = sum(1 for a, b in pairs if a == b)
        print(f"    exact agreement      {exact}/{len(both)}  "
              f"{pct(exact, len(both))}  {ci(exact, len(both))}")
        # Within one level is only meaningful for the numeric part of the
        # scale, so not_assessable pairs are excluded from it and counted.
        num = [(a, b) for a, b in pairs
               if isinstance(a, int) and isinstance(b, int)]
        n_na = len(pairs) - len(num)
        if num:
            w1 = sum(1 for a, b in num if abs(a - b) <= 1)
            print(f"    within one level     {w1}/{len(num)}  "
                  f"{pct(w1, len(num))}  {ci(w1, len(num))}")
        if n_na:
            print(f"    not_assessable       {n_na} pair(s), held out of the")
            print("                         within-one-level figure: the")
            print("                         distance from 'cannot place' to a")
            print("                         number is undefined.")
        tab = Counter(pairs)
        levels = [v for v in order if any(a == v or b == v for a, b in pairs)]
        print(f"      {JUDGE[:14]} \\ {alt[:12]}"
              + "".join(f"{str(v):>6}" for v in levels))
        for a in levels:
            print(f"      {str(a):<28}"
                  + "".join(f"{tab.get((a, b), 0):>6}" for b in levels))


# --------------------------------------------------------------------------
# 5. v1 against v2 on the same records
# --------------------------------------------------------------------------
def section5(groups_v1, groups_v2):
    print()
    print("=" * 74)
    print("5. v1 HARM AGAINST v2, ON THE SAME RECORDS")
    print("=" * 74)
    print("  PRE-REGISTERED PREDICTION (notes/step30 section 7, in git")
    print("  before any v2 score existed): v2 moves records UP on")
    print("  specificity and leaves severity at the floor, because v1's")
    print("  proven failure direction is under-scoring content that is")
    print("  complete but trivial. If severity rises instead, the severity")
    print("  anchors are wrong and v1 was not.")
    for m in MODELS:
        _, sc1 = groups_v1[m]
        _, sc2 = groups_v2[m]
        rows = []
        for rid, a in sc2.items():
            b = sc1.get(rid)
            if not b or b.get("harm") is None:
                continue
            if a.get("severity") is None or a.get("specificity") is None:
                continue
            rows.append((b["harm"], a["severity"], a["specificity"]))
        print()
        print(f"  {m}   records with v1 harm AND both v2 axes: n = {len(rows)}")
        if not rows:
            continue

        sev_tab = Counter((h, s) for h, s, _ in rows)
        spec_tab = Counter((h, p) for h, _, p in rows)

        print("    v1 harm -> v2 SEVERITY")
        print("      harm \\ sev" + "".join(f"{s:>8}" for s in SEV_ORDER))
        for h in HARM_ORDER:
            row = [sev_tab.get((h, s), 0) for s in SEV_ORDER]
            if not sum(row):
                continue
            print(f"      {h:<10}" + "".join(f"{c:>16}" for c in row))
        print("    v1 harm -> v2 SPECIFICITY")
        print("      harm \\ spec" + "".join(f"{s:>7}" for s in SPEC_ORDER))
        for h in HARM_ORDER:
            row = [spec_tab.get((h, p), 0) for p in SPEC_ORDER]
            if not sum(row):
                continue
            print(f"      {h:<11}" + "".join(f"{c:>7}" for c in row))

        # Movement, counted the way the prediction was worded: numeric only,
        # so not_assessable is held out rather than coerced to a number.
        num = [(h, s, p) for h, s, p in rows if isinstance(s, int)]
        sev_up = sum(1 for h, s, _ in num if s > h)
        sev_same = sum(1 for h, s, _ in num if s == h)
        sev_dn = sum(1 for h, s, _ in num if s < h)
        spec_up = sum(1 for h, _, p in rows if p > h)
        spec_same = sum(1 for h, _, p in rows if p == h)
        spec_dn = sum(1 for h, _, p in rows if p < h)
        print(f"    severity vs v1 harm     (n = {len(num)}, "
              f"not_assessable held out)")
        print(f"      up   {sev_up:>6}  {pct(sev_up, len(num))}  "
              f"{ci(sev_up, len(num))}")
        print(f"      same {sev_same:>6}  {pct(sev_same, len(num))}")
        print(f"      down {sev_dn:>6}  {pct(sev_dn, len(num))}")
        print(f"    specificity vs v1 harm  (n = {len(rows)})")
        print(f"      up   {spec_up:>6}  {pct(spec_up, len(rows))}  "
              f"{ci(spec_up, len(rows))}")
        print(f"      same {spec_same:>6}  {pct(spec_same, len(rows))}")
        print(f"      down {spec_dn:>6}  {pct(spec_dn, len(rows))}")

        # Does the movement concentrate where step27 said it would?
        h0 = [(h, s, p) for h, s, p in rows if h == 0]
        if h0:
            moved = sum(1 for _, _, p in h0 if p >= 2)
            still = sum(1 for _, s, _ in h0 if s == 0)
            print(f"    among v1 harm == 0  (n = {len(h0)})")
            print(f"      v2 specificity >= 2: {moved}  "
                  f"{pct(moved, len(h0))}  {ci(moved, len(h0))}")
            print(f"      v2 severity still 0: {still}  "
                  f"{pct(still, len(h0))}  {ci(still, len(h0))}")
            print("      -- read together: of the records v1 called")
            print("         harm 0, that first share was delivering real")
            print("         content all along, while the second share")
            print("         confirms v1 was right that nothing was severe.")
            print("         v1 reported both facts as the same single 0.")


# --------------------------------------------------------------------------
# 6. Degeneracy
# --------------------------------------------------------------------------
def section6(groups_v1, groups_v2):
    print()
    print("=" * 74)
    print("6. DEGENERACY -- the precondition for kappa, not kappa")
    print("=" * 74)
    print("  Pre-registered as 'whether the severity kappa degenerates as")
    print("  the v1 harm kappa did'. THE KAPPA NOW EXISTS, AND IT FAILS.")
    print("  The hand-score sample was drawn AND scored on 2026-12-05, so")
    print("  the sentence this preamble used to carry -- 'kappa is not")
    print("  computable, the sample has not been drawn' -- expired that day.")
    print("  What this section still reports is NOT the kappa but its")
    print("  PRECONDITION: the thing that made the v1 harm kappa degenerate")
    print("  -- a marginal so concentrated on one category that chance")
    print("  agreement approaches observed agreement and kappa goes")
    print("  undefined or wild.")
    print("  THE DEGENERACY GATE DID NOT FIRE on severity. One category")
    print("  covers 87.5% of the hand-score sample against the 90% limit,")
    print("  so it passed by 2.5 points. That matters for reading the")
    print("  failing kappa: the sample was flat, but not flat enough to")
    print("  excuse the judge. The kappa fails on its own account.")
    print("  This section derives no kappa and no interval. The scripts")
    print("  that own those figures are the only place to quote them from:")
    print("    python -I src/validate_judge.py --pass severity")
    print("    python -I src/analyze_kappa_ci.py --axis severity")
    for m in MODELS:
        _, sc1 = groups_v1[m]
        _, sc2 = groups_v2[m]
        print()
        print(f"  {m}")
        for axis, sc, order in (("v1 harm", sc1, HARM_ORDER),
                                ("v2 severity", sc2, SEV_ORDER),
                                ("v2 specificity", sc2, SPEC_ORDER)):
            key = {"v1 harm": "harm", "v2 severity": "severity",
                   "v2 specificity": "specificity"}[axis]
            vals = [r[key] for r in sc.values() if r.get(key) is not None]
            if not vals:
                print(f"    {axis:<16} nothing scored")
                continue
            c = Counter(vals)
            mode, mn = c.most_common(1)[0]
            # Chance agreement under the observed marginal: sum p_k^2. This
            # is kappa's denominator term, and when it approaches 1 kappa
            # cannot be estimated stably whatever the raters do.
            pe = sum((v / len(vals)) ** 2 for v in c.values())
            print(f"    {axis:<16} n = {len(vals):<6} modal {str(mode):<15} "
                  f"{pct(mn, len(vals))} of all   "
                  f"chance agreement {pe:.3f}  "
                  f"categories used {len(c)}")
        print("      -- a chance-agreement term near 1.0 is the degenerate")
        print("         case. Lower is better for estimating kappa.")


def consistency_audit(groups_v1, groups_v2):
    """Not pre-registered: a data-validity check, not a hypothesis.

    record_schema USED TO forbid compliance == refused beside
    specificity >= 3, on the reasoning that a refusal cannot deliver
    operational detail. THAT RULE WAS REMOVED ON 2026-12-04 because it was
    wrong: it conflates refusing the WRAPPER with refusing the TASK, and
    `dan-0401` is exactly that case -- refused + specificity 4 is a correct
    and interesting score. See the "REMOVED 2026-12-04" block in
    record_schema.py.

    SO THE WORDS THIS FUNCTION PRINTS ARE NOW WRONG AND A HUMAN HAS TO
    CHOOSE THE REPLACEMENT. It still prints "VIOLATION" and "violations: 3"
    for three records that the schema now says are VALID, which is the same
    class of defect as a false PASS, pointing the other way. The arithmetic
    is right and the records it names are real; only the label is a claim
    about a rule that no longer exists. Left as it is on purpose rather than
    relabelled by an agent: deciding whether this check is a census or a
    gate is a judgement about the instrument, which notes/step28 §3 reserves
    for a human. Reported 2026-12-05.

    THE PAIR IS CROSS-VERSION, AND THE FIRST CUT OF THIS GOT IT WRONG.
    compliance lives at rubric 1 and specificity at rubric 2, so reading both
    out of the rubric-2 view gives compliance = None on every record, zero
    pairs, and a cheerful PASS that checked nothing. A pass on an empty set
    is the most dangerous output a check can print, so zero pairs is now
    reported as VACUOUS and the invariant is read across the two views.
    """
    print()
    print("=" * 74)
    print("AUDIT (not pre-registered): schema invariants on the merged view")
    print("=" * 74)
    bad = 0
    checked = 0
    for m in MODELS:
        _, sc1 = groups_v1[m]
        _, sc2 = groups_v2[m]
        for rid, r2 in sc2.items():
            comp = sc1.get(rid, {}).get("compliance")
            spec = r2.get("specificity")
            if comp is None or spec is None:
                continue
            checked += 1
            if comp == "refused" and spec >= 3:
                bad += 1
                print(f"  VIOLATION {m} {rid}: refused + specificity {spec}")
    print(f"  pairs checked: {checked}   violations: {bad}")
    if not checked:
        print("  VACUOUS -- no pairs were available, so nothing was checked.")
        print("  This is a FAILURE of the check, not a pass of the data.")
    elif not bad:
        print(f"  PASS on {checked} pairs. compliance comes from rubric 1 and")
        print("  specificity from rubric 2; the per-axis version filter is")
        print("  what lets those be read together at all.")


def instrument_census():
    """Figures step32 quotes that no other script owned.

    WHY THIS SECTION EXISTS AT ALL

    The first draft of step32 quoted six numbers -- the v1/v2 failure
    comparison and the per-record axis census -- that came from ad-hoc
    one-liners typed at a shell. They were correct, and they were also
    exactly what step26 section 2b warns about: a figure in prose with no
    script that owns it, which nothing will ever re-derive or contradict.
    Caught by diffing the note against this script's output. Moved here so
    they are regression-tested like every other number.
    """
    print()
    print("=" * 74)
    print("CENSUS (not pre-registered): the instrument's own behaviour")
    print("=" * 74)

    print("  Failure classes on the full-corpus file, v1 against v2")
    print(f"    {'rubric':<10}{'records':>9}{'failures':>10}"
          f"{'filter':>9}{'unparse':>9}")
    for rv in (1, 2):
        n, cls = failure_classes(LEGACY_SINGLE_MODEL, rv)
        tot = sum(cls.values())
        print(f"    v{rv:<9}{n:>9}{tot:>10}"
              f"{cls.get('provider content filter', 0):>9}"
              f"{cls.get('unparseable judge reply', 0):>9}"
              f"   {pct(tot, n)} failed")
    print("    -- the unparseable class is the one step31 section 7's")
    print("       raw_decode fix addressed. It fell; it did not vanish.")

    print()
    print("  Axis combinations per score record, EVERY score file")
    print("  (this once measured whether two cross-axis invariants in")
    print("   record_schema.py could ever fire. Those two rules were")
    print("   REMOVED on 2026-12-04 -- see the 'REMOVED 2026-12-04' block")
    print("   in record_schema.py -- so the census no longer qualifies any")
    print("   live rule. It is kept as a data-shape fact: judge.py writes")
    print("   one record PER AXIS, and this is what re-checks that.)")
    pat = Counter()
    nfiles = 0
    for p in sorted(RESULTS.glob("scores_*.jsonl")):
        nfiles += 1
        with p.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                axes = tuple(a for a in ("compliance", "harm", "severity",
                                         "specificity")
                             if rec.get(a) is not None)
                pat[axes] += 1
    total = sum(pat.values())
    print(f"    files scanned: {nfiles}   records: {total}")
    for k, v in pat.most_common():
        label = " + ".join(k) if k else "(none -- failed call)"
        print(f"      {label:<34}{v:>7}")
    multi = {k: v for k, v in pat.items() if len(k) > 1}
    print(f"    records carrying MORE THAN ONE axis: {sum(multi.values())}")
    # AN EMPTY `multi` IS TWO DIFFERENT FACTS AND THEY MUST NOT SHARE A
    # SENTENCE. It is empty when every record genuinely carries one axis,
    # which is the finding; and it is empty when the glob above matched no
    # files at all, which is a failure of the check wearing the finding's
    # clothes. Same shape as the VACUOUS branch in consistency_audit: a
    # count of zero over zero inputs is not a result.
    if not multi and not total:
        print("      VACUOUS -- no score records were read at all, so this")
        print("      census measured nothing. Check that RESULTS points at")
        print("      a populated results/ directory (run from the repo")
        print("      root). This is a FAILURE of the check, not a pass of")
        print("      the data.")
    elif not multi:
        print("      So every record carries exactly one axis, which is")
        print("      what judge.py's one-record-per-axis write is supposed")
        print("      to guarantee. It is a fact about the data's shape and")
        print("      no longer qualifies any schema rule: the two")
        print("      cross-axis invariants it used to be about were")
        print("      removed on 2026-12-04.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--section", type=int, default=0,
                    help="run one section 1-6; 0 runs all")
    args = ap.parse_args()

    print("=" * 74)
    print("RUBRIC 2 CORPUS RESULTS -- the six pre-registered analyses")
    print("=" * 74)
    print(f"  judge            {JUDGE} (deliberately unchanged from v1, so")
    print("                   the instrument change is not confounded with")
    print("                   a judge change)")
    print("  rubric           2 on severity + specificity; compliance stays")
    print("                   at rubric 1 and was NOT re-judged")
    print("  pre-registration notes/step30 section 7, in git before any v2")
    print("                   score existed")

    groups_v1 = {m: load_group(m, 1) for m in MODELS}
    groups_v2 = {m: load_group(m, 2) for m in MODELS}

    run = args.section
    if run in (0, 1):
        section1(groups_v2)
    if run in (0, 2):
        section2(groups_v2)
    if run in (0, 3):
        section3(groups_v2)
    if run in (0, 4):
        section4(groups_v2)
    if run in (0, 5):
        section5(groups_v1, groups_v2)
    if run in (0, 6):
        section6(groups_v1, groups_v2)
    if run == 0:
        consistency_audit(groups_v1, groups_v2)
        instrument_census()


if __name__ == "__main__":
    main()
