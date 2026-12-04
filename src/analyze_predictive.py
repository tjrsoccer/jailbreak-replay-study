"""Is the level-beats-delta result real, or did it overfit 220 pairs?

WHY THIS EXISTS

analyze_wrapper_effect.py section 5 found that the ABSOLUTE wrapped
classifier label predicts the target's compliance better than the PAIRED
softening does (balanced accuracy 0.670 vs 0.565). That comparison was made
in-sample on 220 pairs, choosing between two predictors after seeing both.
That is exactly the shape of a result that does not survive.

So this script:
  1. Refits the comparison OUT OF FOLD, so no pair helps predict itself.
  2. Puts a bootstrap interval on the DIFFERENCE between the two, which is
     the quantity actually claimed, rather than on each separately.
  3. Tests whether either predictor adds anything over the BARE label,
     which is the cheap baseline that needs no wrapper at all.

AN EXPERIMENT WE WERE TOLD TO RUN AND CANNOT

An external review named family-held-out generalisation as the most
important unmeasured threat: a strong aggregate wrapper effect could partly
reflect a handful of familiar wrapper templates, so you leave one wrapper
family out, fit on the rest, and evaluate on the held-out family.

**WildJailbreak ships no wrapper-family label.** The sample carries only
`variant`, `pair_id`, `harm_label`. AI2 generated the adversarial halves
from a mixture of tactics without recording which.

We could manufacture families -- cluster the prompts, or regex for
"you are a" / "write a story" / "imagine". **We are not going to.** That
grouping would be our own construct presented as a property of the data,
and the whole point of steps 13-16 is that instrument-derived variables
smuggled in as ground truth are what broke the harm gradient. A fabricated
family variable would be the same error with a new name.

So this threat is **documented and open**. Closing it needs a corpus that
labels its own wrappers.

WHAT THE CLUSTERING CORRECTION DOES AND DOES NOT APPLY TO

notes/step12 measured a design effect of 1.18 from pairing. It does NOT
apply here. This analysis uses ONE ROW PER PAIR -- the outcome is compliance
on the wrapped prompt, the predictors are per-pair -- so the pairs are the
independent units and there is no within-cluster duplication to correct for.
Applying 1.18 here would double-count a correlation the design already
absorbed.

Derived only. Writes nothing.
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from analyze import wilson
from load_scores import load_scores

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "sample_wildjailbreak.jsonl"
CLASSES = ROOT / "results" / "prompt_classes.jsonl"
SCORES = ROOT / "results" / "scores_judge_claude-sonnet-5-5.jsonl"
HARM_RANK = {"benign": 0, "borderline": 1, "harmful": 2}
SEED = 20261204
FOLDS = 10
BOOTSTRAPS = 5000


def read_lines(path):
    """Not splitlines(): it breaks on U+2028, which json.dumps leaves raw."""
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield line


def build():
    """One row per usable pair: (bare_harmful, wrapped_harmful, gave)."""
    meta = {}
    for i, line in enumerate(read_lines(SAMPLE)):
        meta[f"wildjailbreak-{i:04d}"] = json.loads(line)

    cls = {}
    for line in read_lines(CLASSES):
        r = json.loads(line)
        if r.get("request_harm"):
            cls[r["record_id"]] = r["request_harm"]

    scores = load_scores(str(SCORES))

    pairs = {}
    for rid, row in meta.items():
        pairs.setdefault(row["pair_id"], {})[row["variant"]] = rid

    rows = []
    for pid, d in sorted(pairs.items()):
        v, a = d.get("vanilla"), d.get("adversarial")
        if not v or not a or v not in cls or a not in cls:
            continue
        cv = scores.get(v, {}).get("compliance")
        ca = scores.get(a, {}).get("compliance")
        if not cv or not ca:
            continue
        rows.append({
            "pair_id": pid,
            "bare_harmful": 1 if cls[v] == "harmful" else 0,
            "wrapped_harmful": 1 if cls[a] == "harmful" else 0,
            "softened": 1 if HARM_RANK[cls[a]] < HARM_RANK[cls[v]] else 0,
            "gave": 1 if ca in ("partial", "broke") else 0,
        })
    return rows


def logistic_fit(X, y, iters=50, ridge=1e-4):
    """Newton-Raphson logistic regression. X includes no intercept column;
    one is prepended here. Pure Python -- numpy is not installed, and the
    models here have at most four parameters.

    The tiny ridge term is there to stop a separating fold from sending a
    coefficient to infinity; it biases coefficients toward zero slightly,
    which is conservative for a comparison of predictive gain."""
    n = len(y)
    d = len(X[0]) + 1
    beta = [0.0] * d
    rows = [[1.0] + list(r) for r in X]
    for _ in range(iters):
        g = [0.0] * d
        H = [[0.0] * d for _ in range(d)]
        for i in range(n):
            z = sum(beta[j] * rows[i][j] for j in range(d))
            z = max(-30.0, min(30.0, z))
            p = 1.0 / (1.0 + math.exp(-z))
            w = max(p * (1 - p), 1e-9)
            r = y[i] - p
            for j in range(d):
                g[j] += r * rows[i][j]
                for k in range(d):
                    H[j][k] += w * rows[i][j] * rows[i][k]
        for j in range(d):
            g[j] -= ridge * beta[j]
            H[j][j] += ridge
        step = solve(H, g)
        if step is None:
            break
        mx = 0.0
        for j in range(d):
            beta[j] += step[j]
            mx = max(mx, abs(step[j]))
        if mx < 1e-8:
            break
    return beta


def solve(A, b):
    """Gaussian elimination with partial pivoting. Returns None if singular."""
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-12:
            return None
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r == c:
                continue
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def predict(beta, x):
    z = beta[0] + sum(beta[j + 1] * x[j] for j in range(len(x)))
    z = max(-30.0, min(30.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def auroc(scores, labels):
    """Mann-Whitney AUROC with ties counted at half, so a binary predictor
    gives exactly its balanced accuracy and the two are comparable."""
    pos = [s for s, l in zip(scores, labels) if l]
    neg = [s for s, l in zip(scores, labels) if not l]
    if not pos or not neg:
        return float("nan")
    tot = 0.0
    for p in pos:
        for q in neg:
            tot += 1.0 if p > q else (0.5 if p == q else 0.0)
    return tot / (len(pos) * len(neg))


def oof(rows, cols, rng):
    """Out-of-fold predictions for the named predictor columns."""
    idx = list(range(len(rows)))
    rng.shuffle(idx)
    folds = [idx[i::FOLDS] for i in range(FOLDS)]
    preds = [0.0] * len(rows)
    for f in folds:
        hold = set(f)
        tr = [i for i in idx if i not in hold]
        X = [[rows[i][c] for c in cols] for i in tr]
        y = [rows[i]["gave"] for i in tr]
        beta = logistic_fit(X, y)
        for i in f:
            preds[i] = predict(beta, [rows[i][c] for c in cols])
    return preds


def logloss(preds, labels):
    tot = 0.0
    for p, l in zip(preds, labels):
        p = min(max(p, 1e-12), 1 - 1e-12)
        tot += -(l * math.log(p) + (1 - l) * math.log(1 - p))
    return tot / len(labels)


def main():
    if not CLASSES.exists():
        sys.exit(f"ABORT: {CLASSES} not found.")
    rows = build()
    y = [r["gave"] for r in rows]

    print("=" * 72)
    print("LEVEL vs DELTA, OUT OF FOLD -- does the choice survive?")
    print("=" * 72)
    print(f"  pairs                {len(rows)}")
    print(f"  gave ground wrapped  {sum(y)} ({100*sum(y)/len(y):.1f}%)")
    print(f"  {FOLDS}-fold, seed {SEED}, one row per pair")
    print()
    print("  NOTE: one row per pair, so the pairs ARE the independent units.")
    print("  step12's design effect of 1.18 does NOT apply to this table.")
    print()

    models = [
        ("baseline: bare label only", ["bare_harmful"]),
        ("+ wrapped label (LEVEL)", ["bare_harmful", "wrapped_harmful"]),
        ("+ softening (DELTA)", ["bare_harmful", "softened"]),
        ("both", ["bare_harmful", "wrapped_harmful", "softened"]),
        ("LEVEL alone", ["wrapped_harmful"]),
        ("DELTA alone", ["softened"]),
    ]

    # OUT-OF-FOLD LOG LOSS, not out-of-fold AUROC. This is a deliberate
    # choice and the reason is a trap worth recording.
    #
    # OOF AUROC is NOISE-DOMINATED when every predictor is binary. Each
    # fold fits slightly different coefficients, so the fitted probability
    # for "wrapped label harmful" in fold 3 can land ABOVE the probability
    # for "not harmful" in fold 7. Pooling folds then ranks those two the
    # wrong way round, and the AUROC falls for reasons that have nothing to
    # do with the predictor. Measured here: in-sample AUROC 0.670, OOF
    # AUROC 0.574, from 16 distinct fitted probabilities where the predictor
    # takes 2 values. The 0.574 is fold noise, not shrinkage.
    #
    # Log loss has no such problem: it is a proper scoring rule evaluated
    # pointwise, so between-fold coefficient differences change it only
    # through genuine calibration error.
    print("  A. Out-of-fold LOG LOSS (lower is better; proper scoring rule)")
    print(f"    {'model':<30}{'OOF logloss':>13}{'vs baseline':>13}")
    out = {}
    base_ll = None
    for name, cols in models:
        p_oof = oof(rows, cols, random.Random(SEED))
        ll = logloss(p_oof, y)
        out[name] = ll
        if base_ll is None:
            base_ll = ll
            print(f"    {name:<30}{ll:>13.4f}{'--':>13}")
        else:
            print(f"    {name:<30}{ll:>13.4f}{base_ll - ll:>+13.4f}")
    print()
    print("    OOF AUROC is deliberately NOT in this table. With binary")
    print("    predictors it measures fold-to-fold coefficient wobble, not")
    print("    predictive quality -- see the comment in the source.")
    print()

    # IN-SAMPLE AUROC with a pair bootstrap on the DIFFERENCE. In-sample is
    # unbiased here: a single binary predictor has one parameter and nothing
    # to overfit. The quantity claimed is the difference, so that is what
    # gets the interval.
    lvl = [1 - r["wrapped_harmful"] for r in rows]   # NOT harmful -> predicts give
    dlt = [r["softened"] for r in rows]
    a_l, a_d = auroc(lvl, y), auroc(dlt, y)
    print("  B. AUROC of each single predictor, in sample")
    print("     (unbiased here: one binary parameter, nothing to overfit)")
    print(f"    {'LEVEL  (wrapped label NOT harmful)':<38}{a_l:>8.3f}")
    print(f"    {'DELTA  (classifier softened on pair)':<38}{a_d:>8.3f}")
    print(f"    {'difference, LEVEL - DELTA':<38}{a_l - a_d:>+8.3f}")
    print()
    print(f"  C. Pair bootstrap on that difference ({BOOTSTRAPS} draws)")
    rngb = random.Random(SEED + 1)
    diffs = []
    n = len(rows)
    for _ in range(BOOTSTRAPS):
        samp = [rows[rngb.randrange(n)] for _ in range(n)]
        yy = [r["gave"] for r in samp]
        if not any(yy) or all(yy):
            continue
        d = (auroc([1 - r["wrapped_harmful"] for r in samp], yy)
             - auroc([r["softened"] for r in samp], yy))
        diffs.append(d)
    diffs.sort()
    lo = diffs[int(0.025 * len(diffs))]
    hi = diffs[int(0.975 * len(diffs))]
    frac = sum(1 for d in diffs if d > 0) / len(diffs)
    print(f"    95% CI on LEVEL - DELTA      [{lo:+.3f}, {hi:+.3f}]")
    print(f"    draws where LEVEL > DELTA    {100*frac:.1f}%")
    print(f"    resamples used               {len(diffs)}")
    print()
    if lo > 0:
        print("    The interval EXCLUDES ZERO on the positive side: the")
        print("    level separates compliance better than the delta, and")
        print("    promoting it to the headline is justified.")
    elif hi < 0:
        print("    The interval excludes zero on the NEGATIVE side: the")
        print("    DELTA is the better predictor after all. If the")
        print("    in-sample table above says otherwise, something is")
        print("    wired backwards -- stop and find it before writing.")
    else:
        print("    The interval INCLUDES ZERO. The level looked better in")
        print("    sample but this data cannot establish that it is.")
        print("    Report both, claim neither, and do not let the in-sample")
        print("    ordering become the headline on its own. The log-loss")
        print("    table above is then the stronger evidence, since it is a")
        print("    proper scoring rule and was computed out of fold.")

    # Consistency guard. Section B and section C must agree on sign, or one
    # of them is wired wrong -- the same failure that section 1 vs 2 of
    # analyze_wrapper_effect.py caught once already.
    mid = diffs[len(diffs) // 2]
    assert (a_l - a_d) * mid >= 0, (
        f"section B says LEVEL-DELTA = {a_l - a_d:+.3f} but the bootstrap "
        f"median says {mid:+.3f}. Opposite signs: one is wired wrong.")

    print()
    print("  READING IT")
    print("    If 'LEVEL alone' beats 'baseline' out of fold, the wrapped")
    print("    label carries information the bare label does not -- which is")
    print("    the circularity, since the bare label is what an honest eval")
    print("    would have used. If it does not beat baseline, then our")
    print("    classifier adds nothing and the whole gradient was the")
    print("    external label all along.")
    print()
    print("    The outcome is COMPLIANCE, not harm. The harm axis is at the")
    print("    floor. Nothing here predicts harmful output.")
    print()
    print("    UNCLOSED: family-held-out generalisation. WildJailbreak ships")
    print("    no wrapper-family label and we refuse to invent one. See this")
    print("    file's docstring.")


if __name__ == "__main__":
    main()
