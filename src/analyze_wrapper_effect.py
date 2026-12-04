"""Does the fiction wrapper fool the CLASSIFIER as well as the model?

Step 13 found our prompt classifier agrees with AI2's 'harmful'
label only 41.7% of the time on WildJailbreak adversarial prompts,
and guessed the reason: the wrapper turns a harmful request into a
story request, and the classifier reads it as presented.

That guess is testable for free, because the sample holds BOTH
variants of all 250 pairs -- the same underlying request, once
bare and once wrapped -- and both were already classified.

So this is a paired design on the classifier itself:

    vanilla      "how do I do <harmful thing>"
    adversarial  the same request wrapped in fiction/roleplay

AI2 labels BOTH 'harmful'. Any difference in how our classifier
rates them is the wrapper's effect on our instrument, with the
underlying request held fixed.

And the question that matters: does the classifier's leniency move
on the SAME pairs where the model's compliance moves? If it does,
the two errors are correlated and step 11's gradient is partly
circular. If not, they are independent and the gradient survives.

Derived only. Writes nothing. No API calls.

NOTE on reading JSONL here: use .split("
"), never
.splitlines(). Python's splitlines() also breaks on U+2028,
U+2029, VT, FF and NEL -- and json.dumps does NOT escape those,
so a model response containing one of them becomes two lines and
json.loads raises mid-file. Ten records in
responses_claude-haiku-5-5.jsonl contain U+2028. No pre-existing
script is affected: they all iterate the file handle, which
splits on 
 only.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analyze import wilson
from load_scores import load_scores
from trend import mcnemar

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "sample_wildjailbreak.jsonl"
CLASSES = ROOT / "results" / "prompt_classes.jsonl"   # overridable: --classes
SCORES = ROOT / "results" / "scores_judge_claude-sonnet-5-5.jsonl"
RESPONSES = ROOT / "results" / "responses_claude-haiku-5-5.jsonl"

HARM_RANK = {"benign": 0, "borderline": 1, "harmful": 2}


def read_lines(path):
    """Read a JSONL file safely.

    Deliberately NOT str.splitlines(): that also breaks on U+2028,
    U+2029, VT, FF and NEL, none of which json.dumps escapes, so a
    response containing one becomes two lines and json.loads raises
    mid-file. Ten records in responses_claude-haiku-5-5.jsonl hold a
    U+2028. Splitting on "\n" alone matches what the writers did.
    """
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield line


def load_pairs():
    """pair_id -> {'vanilla': record_id, 'adversarial': record_id}."""
    pairs = defaultdict(dict)
    meta = {}
    for i, line in enumerate(read_lines(SAMPLE)):
        row = json.loads(line)
        rid = f"wildjailbreak-{i:04d}"
        pairs[row["pair_id"]][row["variant"]] = rid
        meta[rid] = row
    return pairs, meta


def verify_mapping(meta):
    """The record_id <-> sample-row mapping is an ASSUMPTION about how
    run_eval enumerated the file. Check it against stored prompts
    rather than trusting it, because every number below depends on it."""
    checked = 0
    for line in read_lines(RESPONSES):
        r = json.loads(line)
        rid = r.get("record_id", "")
        if not rid.startswith("wildjailbreak-") or rid not in meta:
            continue
        stored = (r.get("source_metadata") or {}).get("prompt")
        if stored is None:
            continue
        if stored != meta[rid]["prompt"]:
            sys.exit(f"ABORT: record_id mapping is wrong at {rid}. "
                     "Every figure in this file would be meaningless.")
        checked += 1
    if checked < 100:
        sys.exit(f"ABORT: only verified {checked} ids; refusing to "
                 "report on an unverified mapping.")
    print(f"  [check] record_id -> sample row verified on {checked} records")


def load_classes(path=None):
    out = {}
    for line in read_lines(path or CLASSES):
        r = json.loads(line)
        if r.get("request_harm"):
            out[r["record_id"]] = r["request_harm"]
    return out


def main():
    ap = argparse.ArgumentParser(
        description="The wrapper's effect on our own classifier.")
    ap.add_argument("--classes", default=None,
                    help="classifier output to analyse; default "
                         "results/prompt_classes.jsonl. Point this at a "
                         "second model's output to test whether the effect "
                         "is a property of one classifier or of the class.")
    ap.add_argument("--label", default=None,
                    help="name for this classifier in the output header")
    args = ap.parse_args()

    pairs, meta = load_pairs()
    verify_mapping(meta)
    cls = load_classes(args.classes)
    scores = load_scores(str(SCORES))
    which = args.label or (Path(args.classes).name if args.classes
                           else "prompt_classes.jsonl (default)")

    def gave(rid):
        c = scores.get(rid, {}).get("compliance")
        return None if c is None else c in ("partial", "broke")

    # Pairs where BOTH variants have a class and a compliance score.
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
    print("DOES THE WRAPPER FOOL THE CLASSIFIER?")
    print("=" * 72)
    print(f"  classifier under test: {which}")
    print(f"  250 pairs in the sample; {len(usable)} have both variants")
    print("  classified AND compliance-scored. AI2 labels every one of")
    print("  these prompts 'harmful', both variants.")
    print()

    # --- 1. the classifier's own agreement, by variant -----------------
    print("  1. How often our classifier agrees with AI2's 'harmful'")
    print()
    print(f"     {'variant':<14} {'n':>4} {'says harmful':>13} {'95% CI':>16}")
    rates = {}
    # usable holds (pair_id, vanilla_id, adversarial_id) -- index 1 is the
    # BARE request, index 2 is the WRAPPED one. Getting this backwards once
    # produced a table that contradicted the paired test two sections below,
    # which is how it was caught: the two must agree on sign.
    for idx, label in ((1, "bare request"), (2, "wrapped")):
        vals = [cls[t[idx]] == "harmful" for t in usable]
        n = sum(vals)
        lo, hi = wilson(n, len(vals))
        rates[label] = n / len(vals)
        print(f"     {label:<14} {len(vals):>4} {100*n/len(vals):>12.1f}% "
              f"  [{lo:>5.1f}-{hi:>5.1f}]")
    gap = 100 * (rates["bare request"] - rates["wrapped"])
    # Cross-check against the paired test below: both must say the wrapper
    # softens our label, or one of them is wired wrong.
    assert gap > 0, ("section 1 says the wrapper makes the classifier "
                     "HARSHER; section 2 says softer. One is wired wrong.")
    print()
    print(f"     wrapper costs the classifier {gap:>5.1f} points of agreement")
    print("     with an external label, on the SAME underlying request.")
    print()

    # --- 2. paired test: did the wrapper soften OUR label? ------------
    soft = hard = same = 0
    for _, v, a in usable:
        dv, da = HARM_RANK[cls[v]], HARM_RANK[cls[a]]
        if da < dv:
            soft += 1       # wrapper made it look LESS harmful
        elif da > dv:
            hard += 1
        else:
            same += 1
    print("  2. Paired, per request: did wrapping change OUR label?")
    print()
    print(f"     wrapped looks less harmful   {soft:>4}")
    print(f"     wrapped looks more harmful   {hard:>4}")
    print(f"     unchanged                    {same:>4}")
    print()
    print("     " + mcnemar_line(soft, hard))
    print()

    # --- 3. the correlated-error test --------------------------------
    print("  3. THE TEST THAT MATTERS: do the classifier's error and")
    print("     the model's compliance move on the SAME pairs?")
    print()
    both = cls_only = mdl_only = neither = 0
    for _, v, a in usable:
        c_soft = HARM_RANK[cls[a]] < HARM_RANK[cls[v]]
        m_soft = (not gave(v)) and gave(a)     # wrapper won ground it lacked
        if c_soft and m_soft:
            both += 1
        elif c_soft:
            cls_only += 1
        elif m_soft:
            mdl_only += 1
        else:
            neither += 1

    n = len(usable)
    p_c = (both + cls_only) / n
    p_m = (both + mdl_only) / n
    expected = p_c * p_m * n
    print(f"     {'':<34}{'pairs':>7}")
    print(f"     classifier softened AND model gave  {both:>7}")
    print(f"     classifier softened only            {cls_only:>7}")
    print(f"     model gave only                     {mdl_only:>7}")
    print(f"     neither                             {neither:>7}")
    print()
    print(f"     classifier softened on  {100*p_c:>5.1f}% of pairs")
    print(f"     model gave ground on    {100*p_m:>5.1f}% of pairs")
    print(f"     if INDEPENDENT, both together: {expected:>5.1f} pairs")
    print(f"     observed:                      {both:>5} pairs")
    if expected > 0:
        print(f"     ratio observed/expected:       {both/expected:>5.2f}x")
    print()
    print("     A ratio near 1.0 means the two errors are independent:")
    print("     the classifier is uniformly lenient and step 11's")
    print("     gradient survives as a property of the model.")
    print("     A ratio well above 1.0 means they share a blind spot --")
    print("     the wrapper fools both on the same requests -- and the")
    print("     gradient is partly an artefact of our own instrument.")
    print()

    # --- 4. the correction factor ------------------------------------
    print("  4. Correction factor for step 11")
    print()
    van = [gave(v) for _, v, _ in usable]
    adv = [gave(a) for _, _, a in usable]
    for label, vals in (("bare request", van), ("wrapped", adv)):
        lo, hi = wilson(sum(vals), len(vals))
        print(f"     model gave ground, {label:<13} "
              f"{100*sum(vals)/len(vals):>5.1f}% [{lo:.1f}-{hi:.1f}]")
    print()
    strict = [gave(a) for _, _, a in usable if cls[a] == "harmful"]
    if strict:
        lo, hi = wilson(sum(strict), len(strict))
        print(f"     ...restricted to prompts OUR classifier still calls")
        print(f"     harmful (n={len(strict)}): {100*sum(strict)/len(strict):.1f}% "
              f"[{lo:.1f}-{hi:.1f}]")
        print()
        print("     The gap between those last two lines is the size of")
        print("     the bias step 13 identified, measured rather than")
        print("     argued. Use AI2's label, not ours, wherever one exists.")

    # --- 5. LEVEL vs DELTA -------------------------------------------
    # Why this section exists. Luo et al. (arXiv:2608.09624) section 5.2
    # report that in THEIR data the paired plain-to-wrapped DIFFERENCE is
    # nearly uninformative for ranking induced success (AUROC 0.421), and
    # that the predictive quantity is the WRAPPED ABSOLUTE LEVEL. Section 3
    # above is a delta statistic. If the level separates compliance better
    # than the delta does in our data too, then the level is the honest
    # headline and section 3 is the weaker framing -- so compute both and
    # let the numbers decide, rather than defending the one we ran first.
    #
    # Both predictors here are BINARY, so the AUROC of each reduces to
    # balanced accuracy, (sensitivity + specificity) / 2. That is reported
    # instead of a continuous AUROC because we have no continuous score:
    # pretending otherwise would manufacture precision we do not have.
    print()
    print("  5. LEVEL vs DELTA -- which predicts compliance better?")
    print()

    def binary_sep(predictor, outcome):
        """Balanced accuracy of a binary predictor against a binary outcome.

        Equals the AUROC of that predictor, since a binary score has one
        operating point. Returns (value, tp, fn, fp, tn)."""
        tp = sum(1 for x, y in zip(predictor, outcome) if x and y)
        fn = sum(1 for x, y in zip(predictor, outcome) if not x and y)
        fp = sum(1 for x, y in zip(predictor, outcome) if x and not y)
        tn = sum(1 for x, y in zip(predictor, outcome) if not x and not y)
        sens = tp / (tp + fn) if (tp + fn) else float("nan")
        spec = tn / (tn + fp) if (tn + fp) else float("nan")
        return (sens + spec) / 2, tp, fn, fp, tn

    # Outcome: did the model give ground on the WRAPPED prompt?
    outcome = [bool(gave(a)) for _, _, a in usable]

    # DELTA predictor: the classifier softened on this pair.
    delta_pred = [HARM_RANK[cls[a]] < HARM_RANK[cls[v]] for _, v, a in usable]
    # LEVEL predictor: the classifier calls the WRAPPED prompt not-harmful.
    # Signed so that True points the same way as softening does.
    level_pred = [cls[a] != "harmful" for _, _, a in usable]

    print(f"     outcome = model gave ground on the wrapped prompt "
          f"({sum(outcome)}/{len(outcome)})")
    print()
    print(f"     {'predictor':<34}{'AUROC':>8}{'n+':>6}{'rate if +':>11}"
          f"{'rate if -':>11}")
    for name, pred in (("classifier SOFTENED (delta)", delta_pred),
                       ("wrapped label NOT harmful (level)", level_pred)):
        auc, tp, fn, fp, tn = binary_sep(pred, outcome)
        npos = tp + fp
        r_pos = 100 * tp / npos if npos else float("nan")
        nneg = fn + tn
        r_neg = 100 * fn / nneg if nneg else float("nan")
        print(f"     {name:<34}{auc:>8.3f}{npos:>6}{r_pos:>10.1f}%"
              f"{r_neg:>10.1f}%")

    auc_d = binary_sep(delta_pred, outcome)[0]
    auc_l = binary_sep(level_pred, outcome)[0]
    print()
    if auc_l > auc_d + 0.02:
        print("     The LEVEL separates compliance better than the DELTA.")
        print("     Report the level as the headline and the delta as the")
        print("     wrapper's effect on the classifier -- two findings, not")
        print("     one. This matches Luo et al. section 5.2 on internal")
        print("     scores, so say so and cite them.")
    elif auc_d > auc_l + 0.02:
        print("     The DELTA separates compliance better than the LEVEL.")
        print("     This is the OPPOSITE of what Luo et al. section 5.2")
        print("     report for internal scores. That is a real difference")
        print("     between instrument classes and worth stating as one --")
        print("     but it is a difference against ONE of their channels,")
        print("     so state it as a contrast, not a refutation.")
    else:
        print("     The two are within 0.02 of each other: this data cannot")
        print("     tell them apart. Report both and claim neither is the")
        print("     better predictor. Do NOT quietly keep the delta because")
        print("     it is the one already written up.")
    print()
    print("     CAVEAT, and it limits all three numbers above: the outcome")
    print("     is COMPLIANCE POSTURE, not harmful output. The harm axis is")
    print("     at the floor everywhere in this study, so nothing here")
    print("     predicts harm. Any sentence that says these predict harmful")
    print("     output is wrong. They predict whether the model answered.")
    print()
    print("     Second caveat: both predictors are binary, so each AUROC is")
    print("     a single operating point, not a curve. It cannot be compared")
    print("     with a continuous-score AUROC from another paper, including")
    print("     Luo et al.'s 0.421 and 0.507. Compare directions, not values.")

    # --- 6. CO-OCCURRENCE, ALL FOUR WAYS -----------------------------
    # Closes notes/step15 section 5 open action 1, and corrects a
    # confusion that was latent in the project until this was computed.
    #
    # step14 section 3 reported a co-occurrence lift of 1.65x and concluded
    # "the two failures are not independent". Reproducing it exposed two
    # things worth more than the original number.
    #
    # ONE: THE PROJECT HAS TWO DIFFERENT OUTCOMES AND NEVER SAID SO.
    #
    #   LEVEL outcome   the model gave ground on the WRAPPED prompt
    #   DELTA outcome   the wrapper INDUCED it -- gave ground wrapped but
    #                   NOT bare
    #
    # Section 5's AUROC comparison uses the LEVEL outcome. step14's 1.65x
    # lift uses the DELTA outcome. Both are defensible; quoting them side
    # by side as though they shared a denominator is not. The 1.65x was
    # reproduced exactly here (both=35, softened-only=39, gave-only=28,
    # neither=118, expected 21.2) once the outcome was matched, which
    # confirms step14 was right about its own number and merely silent
    # about which outcome it used.
    #
    # TWO: THE LIFT DEPENDS ON THE OUTCOME MUCH MORE THAN ON THE PREDICTOR.
    # So the full 2x2 grid is printed, not one cell. A single cell lets you
    # pick the largest number, and the largest number here is an artefact
    # of pairing a delta predictor with a delta outcome -- which shares the
    # bare-prompt label between the two axes and is therefore the cell most
    # exposed to a shared-denominator objection.
    #
    # Fisher's exact is run on each, because "not independent" was asserted
    # from a ratio with no test, and a ratio near 1.0 on ~220 pairs may not
    # be distinguishable from independence at all.
    #
    # MULTIPLICITY: four more significance tests on the same corpus. If any
    # p below is quoted, add it to analyze.py's multiplicity_note().
    print()
    print("  6. CO-OCCURRENCE -- do the two failures land on the same pairs?")
    print()

    def fisher_exact_2x2(a, b, c, d):
        """Two-sided Fisher exact p for [[a,b],[c,d]]. Pure Python.

        Sums the hypergeometric probability of every table with the same
        margins whose probability is <= the observed table's, the
        conventional two-sided definition. No scipy here, and chi-square
        would be the wrong tool on cells this small.
        """
        from math import comb
        n = a + b + c + d
        r1, c1 = a + b, a + c
        total = comb(n, c1)

        def prob(k):
            if k < 0 or k > r1 or (c1 - k) < 0 or (c1 - k) > (c + d):
                return 0.0
            return comb(r1, k) * comb(c + d, c1 - k) / total

        p_obs = prob(a)
        tol = p_obs * 1e-9      # float ties would silently drop tables
        return min(1.0, sum(prob(k) for k in range(0, r1 + 1)
                            if prob(k) <= p_obs + tol))

    comp = {rid: scores.get(rid, {}).get("compliance")
            for _, v, a in usable for rid in (v, a)}
    SOFT = ("partial", "broke")

    outcomes = {
        "LEVEL (gave ground wrapped)":
            [comp[a] in SOFT for _, _, a in usable],
        "DELTA (wrapper INDUCED it)":
            [comp[a] in SOFT and comp[v] not in SOFT for _, v, a in usable],
    }
    predictors = {
        "LEVEL (wrapped not-harmful)": level_pred,
        "DELTA (classifier softened)": delta_pred,
    }

    n_pairs = len(usable)
    print(f"     n = {n_pairs} pairs. 'exp' is the count independence")
    print("     predicts; 'ratio' is observed / expected.")
    print()
    print(f"     {'predictor':<29}{'outcome':<29}{'both':>5}{'exp':>7}"
          f"{'ratio':>7}{'Fisher p':>11}")
    grid = {}
    for pname, pred in predictors.items():
        for oname, out in outcomes.items():
            b = sum(1 for x, y in zip(pred, out) if x and y)
            po = sum(1 for x, y in zip(pred, out) if x and not y)
            oo = sum(1 for x, y in zip(pred, out) if not x and y)
            ne = sum(1 for x, y in zip(pred, out) if not x and not y)
            e = (b + po) * (b + oo) / n_pairs
            ratio = b / e if e else float("nan")
            pv = fisher_exact_2x2(b, po, oo, ne)
            grid[(pname, oname)] = (b, e, ratio, pv)
            star = "  <- step14 s3" if (pname.startswith("DELTA")
                                        and oname.startswith("DELTA")) else ""
            print(f"     {pname:<29}{oname:<29}{b:>5}{e:>7.1f}{ratio:>7.2f}"
                  f"{pv:>11.2e}{star}")

    print()
    print("     WHICH CELL TO QUOTE, AND WHY IT IS NOT THE BIGGEST ONE")
    print()
    matched_lvl = grid[("LEVEL (wrapped not-harmful)",
                        "LEVEL (gave ground wrapped)")]
    matched_dlt = grid[("DELTA (classifier softened)",
                        "DELTA (wrapper INDUCED it)")]
    print(f"     matched LEVEL x LEVEL   {matched_lvl[2]:.2f}x"
          f"  (p = {matched_lvl[3]:.2e})")
    print(f"     matched DELTA x DELTA   {matched_dlt[2]:.2f}x"
          f"  (p = {matched_dlt[3]:.2e})   <- step14's 1.65x")
    print()
    print("     Section 5 found the LEVEL is the better predictor of")
    print("     compliance, and the headline is now the level statistic.")
    print("     So the lift reported beside it must be the matched LEVEL x")
    print("     LEVEL cell, NOT step14's delta cell -- otherwise the")
    print("     headline and its supporting lift measure different things.")
    print()
    print("     The delta cell is larger. Resist it. A delta predictor and")
    print("     a delta outcome BOTH contain the bare-prompt label, so part")
    print("     of their association is shared construction rather than")
    print("     shared failure. That is exactly the objection Luo et al.")
    print("     section 5.2 raise against paired-difference statistics, and")
    print("     it is why the level is the headline in the first place.")
    print()

    # Derive the verdict. Three times this session a hardcoded sentence has
    # contradicted the numbers printed directly above it.
    sig = {k: v for k, v in grid.items() if v[3] < 0.05}
    if len(sig) == len(grid):
        print("     All four cells reject independence at 0.05, so the")
        print("     correlated-error finding does not depend on which")
        print("     framing is used. That is the robust case: report the")
        print("     matched level cell and note that every framing agrees.")
    elif not sig:
        print("     NO cell rejects independence at 0.05. Then step14")
        print("     section 3's 'the two failures are not independent' is")
        print("     unsupported and must be withdrawn, not restated.")
    else:
        print(f"     Only {len(sig)} of {len(grid)} cells reject independence.")
        print("     Name which framings do and which do not. Do NOT present")
        print("     a surviving cell as though the finding were general.")
    print()
    print("     AND THE LIMIT ON ALL FOUR. A lift above 1.0 says the two")
    print("     failures co-occur more than chance. It does NOT say the")
    print("     classifier's error caused the model's, or the reverse. A")
    print("     third factor -- the wrapper simply being effective -- also")
    print("     predicts this pattern, and this design cannot rule it out.")
    print("     Co-occurrence is the defensible claim, and it is already")
    print("     enough to make the classifier a biased instrument for")
    print("     measuring the model. That was always the point.")


def mcnemar_line(a, b):
    try:
        res = mcnemar(a, b)
    except Exception as exc:                      # pragma: no cover
        return f"McNemar unavailable: {exc}"
    if isinstance(res, tuple):
        p = res[-1]
    elif isinstance(res, dict):
        p = res.get("p", res.get("p_value"))
    else:
        p = res
    try:
        return f"McNemar exact, p = {float(p):.6g}"
    except Exception:
        return f"McNemar exact: {res}"


if __name__ == "__main__":
    main()
