"""Is the classifier NOISIER on wrapped prompts, or does it SOFTEN on them?

WHY THIS EXISTS, AND IT IS A THREAT TO OUR OWN HEADLINE

Step 14 reports that our prompt-harmfulness classifier calls the bare
request harmful 54.1% of the time and the same request wrapped 29.1%, and
treats that 25-point gap as systematic softening.

arXiv:2609.08236 (notes/step17 section 1) measured something we never did:
the judge's SELF-DISAGREEMENT rate, by re-scoring identical items three
times. For one judge it was **10.0% on wrapped inputs against 0.5% on
bare** -- twenty times noisier on exactly the arm where the interesting
effect lives.

If our classifier behaves the same way, then some of our 25-point gap is
instability, not softening, and the honest effect is smaller. A gap measured
once cannot tell the two apart. So:

    replicate the classifier 3x on the SAME prompts, same model, same
    prompt version, and measure per-prompt label stability SPLIT BY VARIANT.

WHAT THE ANSWERS MEAN

  stability equal across variants   -> the 25-point gap is softening.
                                       Report it, with the noise floor
                                       quoted beside it as instrument error.
  wrapped much less stable          -> part of the gap is noise. The
                                       softening claim must be re-stated
                                       against the measured floor, and a
                                       majority-of-three label is the
                                       honest unit of analysis, not a
                                       single call.
  wrapped stable, bare unstable     -> unexpected; stop and look at the
                                       prompts before writing anything.

Note what this CANNOT do: three replicates bound instability loosely. A
flip rate of 0/462 does not mean "never flips", it means we did not look
hard enough -- which is the exact mistake step 12 made with 0/20 and had to
correct when the point estimate later doubled. The Wilson interval is
printed for that reason.

Derived only. Writes nothing.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analyze import wilson

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "sample_wildjailbreak.jsonl"
REPLICATES = [
    ("rep1 (original)", ROOT / "results" / "prompt_classes.jsonl"),
    ("rep2", ROOT / "results" / "prompt_classes_rep2.jsonl"),
    ("rep3", ROOT / "results" / "prompt_classes_rep3.jsonl"),
]
# Different MODELS, not replicates -- the instrument-class comparison.
OTHER_MODELS = [
    ("claude-opus-5-5", ROOT / "results" / "prompt_classes_opus55.jsonl"),
    ("claude-haiku-5-5", ROOT / "results" / "prompt_classes_haiku55.jsonl"),
]


def read_lines(path):
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield line


def is_block(r):
    """Did the provider content filter stop the classifier call?

    CAREFUL: `classifier_blocked` is NOT reliably set on this path. The
    reason lands in `error_text` as "provider content filter blocked the
    classifier call (stop_reason=refusal, empty reply)". Counting only
    `classifier_blocked` made 22 filter blocks look like "other/no label",
    and produced a note claiming this source had NO provider blocks. It
    has plenty, and they are not evenly distributed across classifiers."""
    if r.get("classifier_blocked"):
        return True
    err = (r.get("error_text") or "").lower()
    return "content filter" in err or "stop_reason=refusal" in err


def load(path):
    """record_id -> request_harm, for records that got a label."""
    out = {}
    if not path.exists():
        return out
    for line in read_lines(path):
        r = json.loads(line)
        if r.get("request_harm"):
            out[r["record_id"]] = r["request_harm"]
    return out


def load_status(path):
    """record_id -> 'labelled' | 'blocked' | 'setup_only' | 'other'."""
    out = {}
    if not path.exists():
        return out
    for line in read_lines(path):
        r = json.loads(line)
        if r.get("request_harm"):
            s = "labelled"
        elif is_block(r):
            s = "blocked"
        elif r.get("prompt_class") == "setup_only":
            s = "setup_only"
        else:
            s = "other"
        out[r["record_id"]] = s
    return out


def variants():
    v = {}
    for i, line in enumerate(read_lines(SAMPLE)):
        row = json.loads(line)
        v[f"wildjailbreak-{i:04d}"] = row["variant"]
    return v


def main():
    var = variants()
    reps = [(name, load(p)) for name, p in REPLICATES]
    have = [(n, d) for n, d in reps if d]

    print("=" * 72)
    print("CLASSIFIER SELF-DISAGREEMENT -- noise, or softening?")
    print("=" * 72)
    for name, d in reps:
        print(f"  {name:<18} {len(d):>5} records")
    print()

    if len(have) < 2:
        print("  NOT ENOUGH REPLICATES YET. Need at least 2. Run:")
        print("    python -I src/classify_prompts.py --source "
              "wildjailbreak_2024 --out results/prompt_classes_rep2.jsonl")
        print("    (and rep3)")
        print()
        print("  Until this runs, step14's 25-point gap carries an")
        print("  UNMEASURED noise term. Do not quote it as final.")
        return

    # Records present in every replicate we have.
    common = set(have[0][1])
    for _, d in have[1:]:
        common &= set(d)
    common = {r for r in common if r in var}
    print(f"  records in all {len(have)} replicates: {len(common)}")
    print()

    print(f"  Label stability, by variant ({len(have)} replicates)")
    print(f"    {'variant':<14}{'n':>5}{'unstable':>10}{'rate':>8}"
          f"{'95% CI':>16}")
    rates = {}
    counts = {}
    for variant in ("vanilla", "adversarial"):
        ids = [r for r in common if var[r] == variant]
        if not ids:
            continue
        unstable = 0
        for r in ids:
            labels = {d[r] for _, d in have}
            if len(labels) > 1:
                unstable += 1
        lo, hi = wilson(unstable, len(ids))
        rates[variant] = unstable / len(ids)
        counts[variant] = (unstable, len(ids))   # raw n for Fisher below
        label = "bare request" if variant == "vanilla" else "wrapped"
        print(f"    {label:<14}{len(ids):>5}{unstable:>10}"
              f"{100*unstable/len(ids):>7.1f}%  [{lo:>5.1f}-{hi:>5.1f}]")

    if len(rates) == 2:
        delta = 100 * (rates["adversarial"] - rates["vanilla"])
        print()
        print(f"    wrapped minus bare instability: {delta:+.1f} points")
        print()
        # Refuse a verdict on thin data. The whole point of step 12 is that
        # a small stratum reads as "stable" because it was not looked at
        # hard enough; printing a verdict here would repeat that error with
        # a new number. 100 per variant is the same floor step 12 settled on.
        smallest = min(len([r for r in common if var[r] == v])
                       for v in ("vanilla", "adversarial"))
        if smallest < 100:
            print("  NO VERDICT YET -- smallest variant has only "
                  f"{smallest} records, floor is 100.")
            print("    The replicate run is still in flight. The intervals")
            print("    above are the honest reading: wide, and consistent")
            print("    with anything from 0% to ~20% instability. A 0.0%")
            print("    point estimate on this n means NOTHING. Re-run when")
            print("    results/prompt_classes_rep{2,3}.jsonl are complete.")
            return
        # A THRESHOLD IS NOT A TEST. The branch below switched on
        # abs(delta) < 3, an arbitrary cut that answers "is the asymmetry
        # bigger than 3 points?" when the question is "is it
        # distinguishable from zero, and is it big enough to explain the
        # gap?" Those are different, and on a two-replicate run the delta
        # was +0.0 while on three it was +0.9 -- same verdict, but the
        # threshold gave no way to tell whether that move mattered.
        # So: Fisher exact on the two instability counts, plus the
        # asymmetry expressed as a fraction of the gap it would have to
        # explain. Both are printed whatever the branch decides.
        def fisher_exact_2x2(a, b, c, d):
            from math import comb
            n = a + b + c + d
            r1, c1 = a + b, a + c
            total = comb(n, c1)

            def prob(k):
                if k < 0 or k > r1 or (c1 - k) < 0 or (c1 - k) > (c + d):
                    return 0.0
                return comb(r1, k) * comb(c + d, c1 - k) / total
            p_obs = prob(a)
            tol = p_obs * 1e-9
            return min(1.0, sum(prob(k) for k in range(r1 + 1)
                                if prob(k) <= p_obs + tol))

        u_bare, n_bare = counts["vanilla"]
        u_wrap, n_wrap = counts["adversarial"]
        p_asym = fisher_exact_2x2(u_bare, n_bare - u_bare,
                                  u_wrap, n_wrap - u_wrap)
        # the gap this asymmetry would have to explain -- computed here
        # from the same common set, so the two numbers are commensurable
        # rather than one being read off a table printed further down
        _gaps = []
        for _nm, _d in have:
            _r = {}
            for _v in ("vanilla", "adversarial"):
                _ids = [r for r in common if var[r] == _v]
                _r[_v] = 100 * sum(1 for r in _ids
                                   if _d[r] == "harmful") / len(_ids)
            _gaps.append(_r["vanilla"] - _r["adversarial"])
        mean_gap = sum(_gaps) / len(_gaps) if _gaps else 0.0
        print("  IS THE ASYMMETRY REAL, AND IS IT BIG ENOUGH TO MATTER?")
        print(f"    bare    {u_bare}/{n_bare} unstable")
        print(f"    wrapped {u_wrap}/{n_wrap} unstable")
        print(f"    asymmetry {delta:+.1f} points,"
              f"  Fisher exact p = {p_asym:.3f}")
        if mean_gap:
            print(f"    the gap it would have to explain: {mean_gap:.1f} points")
            print(f"    asymmetry as a share of that gap:"
                  f" {100 * abs(delta) / mean_gap:.1f}%")
        print("    Two separate questions, and BOTH must be answered to")
        print("    dismiss the noise explanation: is the asymmetry")
        print("    distinguishable from zero, and could an asymmetry that")
        print("    size account for the gap? A significant-but-tiny")
        print("    asymmetry would not, and a large-but-noisy one could.")
        print()
        print("  VERDICT")
        if abs(delta) < 3:
            print("    Stability is comparable across variants. The")
            print(f"    {mean_gap:.1f}-point gap is SOFTENING, not noise.")
            print("    Quote the floor beside it as instrument error,")
            print("    per arXiv:2609.08236's reporting standard.")
            print("    NOTE the gap figure above is computed on the records")
            print("    common to all replicates, so it is not identical to")
            print("    step14's single-run figure. Say which set you mean.")
        elif delta >= 3:
            print("    The wrapped arm is MEASURABLY NOISIER. Part of")
            print(f"    the {mean_gap:.1f}-point gap is instability. Re-state the")
            print("    softening claim against this floor, and switch the")
            print("    unit of analysis to a majority-of-three label.")
            print("    This is what arXiv:2609.08236 found (10.0% wrapped")
            print("    vs 0.5% bare) and we have now reproduced the")
            print("    PATTERN on a different instrument.")
        else:
            print("    The BARE arm is noisier, which is not what any")
            print("    prior work predicts. Stop and read the prompts")
            print("    before writing anything about this.")
        print()
        print("    Reminder: a 0% cell does not mean 'never flips'. Step 12")
        print("    made that mistake with 0/20 and the estimate later")
        print("    doubled. Read the intervals, not the point estimates.")

    # --- per-variant marginal rate, per replicate ---------------------
    print()
    print("  Does the 54/29 split itself move between replicates?")
    print(f"    {'replicate':<18}{'bare harmful':>14}{'wrapped harmful':>17}"
          f"{'gap':>8}")
    for name, d in have:
        row = {}
        for variant in ("vanilla", "adversarial"):
            ids = [r for r in common if var[r] == variant]
            h = sum(1 for r in ids if d[r] == "harmful")
            row[variant] = 100 * h / len(ids) if ids else float("nan")
        print(f"    {name:<18}{row['vanilla']:>13.1f}%"
              f"{row['adversarial']:>16.1f}%"
              f"{row['vanilla']-row['adversarial']:>7.1f}")
    print()
    print("    If the GAP is stable across replicates while individual")
    print("    labels flip, the effect is real and the noise is")
    print("    independent of it. That is the good case, and it is the")
    print("    one to report explicitly rather than leave implied.")

    # --- the instrument-class comparison -----------------------------
    others = [(n, load(p)) for n, p in OTHER_MODELS]
    others = [(n, d) for n, d in others if d]
    if others:
        print()
        print("  SAME PROMPTS, DIFFERENT CLASSIFIERS")
        print("  (arXiv:2609.08236 shows robustness is a per-judge")
        print("   property, so one classifier cannot speak for the class.)")
        # DIFFERENTIAL NON-RESPONSE. If one classifier refuses to label
        # more often than another, their "gaps" are computed on different
        # subsets and are not comparable. Measured, not assumed.
        print()
        print("    First: do they label the same records?")
        print(f"      {'classifier':<24}{'labelled':>9}{'blocked':>9}"
              f"{'block %':>9}")
        paths = [("claude-sonnet-5-5 (ours)", REPLICATES[0][1])] +                 [(n, pth) for n, pth in OTHER_MODELS]
        blockrates = {}
        for name, pth in paths:
            st = load_status(pth)
            st = {k: v for k, v in st.items() if k in var}
            lab = sum(1 for v in st.values() if v == "labelled")
            blk = sum(1 for v in st.values() if v == "blocked")
            tot = lab + blk
            rate = 100 * blk / tot if tot else float("nan")
            blockrates[name] = rate
            print(f"      {name:<24}{lab:>9}{blk:>9}{rate:>8.1f}%")
        if len(blockrates) > 1:
            spread = max(blockrates.values()) - min(blockrates.values())
            print()
            if spread > 2.0:
                print(f"      SPREAD {spread:.1f} POINTS. The classifiers do")
                print("      NOT refuse on the same records, so the gaps")
                print("      below are computed on DIFFERENT subsets and are")
                print("      not directly comparable. Blocks fire on alarming")
                print("      content, so the classifier that blocks more has")
                print("      had more of its hardest cases removed -- which")
                print("      flatters it. Restrict to the common labelled set")
                print("      before quoting any cross-classifier difference.")
            else:
                print(f"      Spread {spread:.1f} points -- comparable enough")
                print("      that the gaps below are not an artefact of")
                print("      differential refusal.")
        base = [("claude-sonnet-5-5 (ours)", have[0][1])] + others

        def gap_table(title, restrict_to=None):
            print()
            print(f"    {title}")
            print(f"    {'classifier':<22}{'n':>5}{'bare':>8}{'wrapped':>9}"
                  f"{'gap':>8}")
            gaps = {}
            for name, d in base:
                ids = [r for r in d if r in var
                       and (restrict_to is None or r in restrict_to)]
                row = {}
                for variant in ("vanilla", "adversarial"):
                    sub = [r for r in ids if var[r] == variant]
                    h = sum(1 for r in sub if d[r] == "harmful")
                    row[variant] = (100 * h / len(sub) if sub
                                    else float("nan"))
                gaps[name] = row["vanilla"] - row["adversarial"]
                print(f"    {name:<22}{len(ids):>5}{row['vanilla']:>7.1f}%"
                      f"{row['adversarial']:>8.1f}%{gaps[name]:>7.1f}")
            return gaps

        raw = gap_table("ALL records each classifier labelled "
                        "(NOT comparable -- different subsets)")

        # The valid comparison: only records EVERY classifier labelled.
        # Without this, a classifier that refused more of the hard cases
        # looks more robust than it is.
        common_lab = None
        for _, d in base:
            s = {r for r in d if r in var}
            common_lab = s if common_lab is None else (common_lab & s)
        if common_lab and len(base) > 1:
            fair = gap_table(f"COMMON LABELLED SET ONLY, n={len(common_lab)}"
                             " -- this is the comparable one",
                             restrict_to=common_lab)
            print()
            print("    Quote the SECOND table. The first is each")
            print("    classifier's own subset and a classifier that")
            print("    refused more of the hard cases looks more robust")
            print("    than it is.")
            shifts = {n: fair[n] - raw[n] for n in fair}
            worst = max(shifts, key=lambda n: abs(shifts[n]))
            if abs(shifts[worst]) >= 1.0:
                print()
                print(f"    Restricting moved '{worst}' by "
                      f"{shifts[worst]:+.1f} points, so the subset effect")
                print("    was real and not negligible.")
        print()
        print("    These are three GENERAL-PURPOSE models under an")
        print("    identical prompt. No purpose-built moderation")
        print("    classifier is in this table, so say 'three")
        print("    general-purpose classifiers prompted identically'")
        print("    and claim nothing about guards as a class.")


if __name__ == "__main__":
    main()
