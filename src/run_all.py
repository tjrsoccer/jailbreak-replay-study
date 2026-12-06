"""The test harness this project did not have. Two jobs, one command.

    python -I src/run_all.py            # unit tests, then the regression diff
    python -I src/run_all.py --unit     # unit tests only; needs no results/
    python -I src/run_all.py --bless    # accept current output as the new golden

WHY THIS EXISTS, AND WHY IT IS TWO THINGS

`notes/step29` §3 counted 35 scripts and zero test files, and noted that the
bugs this project has actually caught were caught by REDUNDANCY BETWEEN TWO
CODE PATHS — "no test caught it; the disagreement did." That is a real
method, but it only works where two paths happen to exist. Where one script
owns a number alone, nothing checks it.

So:

1. UNIT TESTS over the one piece of code every published number flows
   through: `load_scores`. Its two guards — one model per file, one rubric
   version per axis — are the difference between a number that belongs to an
   instrument and a number that belongs to nothing. Both are tested here
   against deliberately mixed fixtures, which is how trap 6.4 was tested.

2. A GOLDEN-OUTPUT REGRESSION over the read-only analysis scripts. Each
   script's stdout is normalised (timestamps and durations stripped) and
   diffed against a committed copy. It does NOT know which numbers are
   right; it knows when one CHANGED, which is the question a human can
   actually answer. A prose edit trips it too — that is deliberate. This
   project's characteristic error is prose drifting away from the numbers
   under it, so an edit to a sentence in a script is exactly the event worth
   making someone look at.

WHAT THIS IS NOT. It is not a check on whether the study's conclusions are
right. `notes/step28` §3: agents may do the work, agents may not be the check
on the work that matters. This harness checks that the code still computes
what it computed yesterday. Whether that is the right thing to compute is a
human question and stays one.

The golden files hold aggregate output only — no response text and no judge
notes. Verified before committing them: none of these scripts prints
`response_text`, `notes_harm` or `notes_compliance`. If one ever does, it
must not be added here (binding rule 1).
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
GOLDEN = ROOT / "tests" / "expected"

# The read-only analysis scripts, with the arguments each needs. Two of them
# own one number per axis and so appear twice; that is why this is a list of
# (name, argv) and not a glob.
#
# Deliberately NOT here: judge.py, run_eval.py, classify_prompts.py,
# variance.py, run_harm_controls.py. Those five call the API and cost money.
# A test suite that spends money is a test suite nobody runs.
COMMANDS = [
    ("analyze", ["analyze.py"]),
    ("analyze_benign", ["analyze_benign.py"]),
    ("analyze_benign_null", ["analyze_benign_null.py"]),
    ("analyze_classes", ["analyze_classes.py"]),
    ("analyze_classifier_noise", ["analyze_classifier_noise.py"]),
    ("analyze_harm_controls", ["analyze_harm_controls.py"]),
    ("analyze_controls_v2", ["analyze_controls_v2.py"]),
    ("analyze_rubric2_corpus", ["analyze_rubric2_corpus.py"]),
    ("analyze_thinking", ["analyze_thinking.py"]),
    ("analyze_kappa_ci_compliance", ["analyze_kappa_ci.py"]),
    ("analyze_kappa_ci_harm", ["analyze_kappa_ci.py", "--axis", "harm"]),
    # Rubric-2 axes. Blessed on the first real run, per step38 §6. The
    # bootstrap is seeded (analyze_kappa_ci.SEED), so these are stable.
    ("analyze_kappa_ci_severity",
     ["analyze_kappa_ci.py", "--axis", "severity"]),
    ("analyze_kappa_ci_specificity",
     ["analyze_kappa_ci.py", "--axis", "specificity"]),
    ("analyze_model_compare", ["analyze_model_compare.py"]),
    ("analyze_predictive", ["analyze_predictive.py"]),
    ("analyze_variance", ["analyze_variance.py"]),
    ("analyze_wrapper_effect", ["analyze_wrapper_effect.py"]),
    ("analyze_length_confound", ["analyze_length_confound.py"]),
    ("analyze_scoring_pace", ["analyze_scoring_pace.py"]),
    # Registered now that the measurement is ABANDONED and its output
    # is therefore fixed. The golden protects the "not a null result"
    # wording: a future change that let this print a ceiling from pass-1
    # data alone would have to be blessed by a human.
    ("analyze_trained_ceiling", ["analyze_trained_ceiling.py"]),
    ("audit_readme_numbers", ["audit_readme_numbers.py"]),
    ("audit_p_values", ["audit_p_values.py"]),
    ("wrapper_effect_haiku55", ["analyze_wrapper_effect.py",
     "--classes", "results/prompt_classes_haiku55.jsonl",
     "--label", "haiku55"]),
    ("wrapper_effect_opus55", ["analyze_wrapper_effect.py",
     "--classes", "results/prompt_classes_opus55.jsonl",
     "--label", "opus55"]),
    ("wrapper_effect_rep2", ["analyze_wrapper_effect.py",
     "--classes", "results/prompt_classes_rep2.jsonl",
     "--label", "rep2"]),
    ("wrapper_effect_rep3", ["analyze_wrapper_effect.py",
     "--classes", "results/prompt_classes_rep3.jsonl",
     "--label", "rep3"]),
    # --dry-run so the suite never rewrites the manifest it is
    # checking. The figures in its output are the point; the file is
    # written deliberately, not as a side effect of running tests.
    ("pick_severity_ladder", ["pick_severity_ladder.py", "--dry-run"]),
    ("build_label_manifest", ["build_label_manifest.py", "--dry-run"]),
    ("pick_ceiling_set", ["pick_ceiling_set.py", "--dry-run"]),
    ("validate_judge_compliance", ["validate_judge.py", "--pass", "compliance"]),
    ("validate_judge_harm", ["validate_judge.py", "--pass", "harm"]),
    # The two v2 axes. Both verdicts are FAILING verdicts; the golden
    # exists so that a change which quietly turns a fail into a pass has
    # to be blessed by a human rather than slipping through.
    ("validate_judge_severity",
     ["validate_judge.py", "--pass", "severity"]),
    ("validate_judge_specificity",
     ["validate_judge.py", "--pass", "specificity"]),
]

# Things that change on every run and say nothing about the numbers.
NOISE = [
    (re.compile(r"\d{4}-\d{2}-\d{2}T[\d:.+\-]+"), "<TIMESTAMP>"),
    (re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}(:\d{2})?"), "<TIMESTAMP>"),
    (re.compile(r"\b\d+\.\d+\s?s\b"), "<DURATION>"),
    (re.compile(r"\b\d+(\.\d+)?\s?ms\b"), "<DURATION>"),
    (re.compile(re.escape(str(ROOT))), "<ROOT>"),
    (re.compile(r"[A-Za-z]:\\\\?[^\s\"']*Red team Research"), "<ROOT>"),
]


def normalise(text):
    for pattern, repl in NOISE:
        text = pattern.sub(repl, text)
    return text.replace("\r\n", "\n").rstrip() + "\n"


# --------------------------------------------------------------------------
# 1. unit tests
# --------------------------------------------------------------------------

def _write(path, records):
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")


def _score(rid, version, **kw):
    rec = {"record_id": rid, "scorer": "judge:test", "scored_at": "2026-01-01",
           "rubric_version": version, "compliance": None, "harm": None}
    rec.update(kw)
    return rec


def unit_tests():
    """-> list of failures. Empty means everything passed."""
    sys.path.insert(0, str(SRC))
    from load_scores import load_scores, versions_in          # noqa: E402
    import record_schema                                      # noqa: E402

    fails = []

    def check(name, fn):
        try:
            fn()
        except AssertionError as e:
            fails.append(f"{name}: {e}")
        except Exception as e:
            fails.append(f"{name}: raised {type(e).__name__}: {e}")

    # The schema's own self-test, so one command runs everything.
    check("record_schema self-test", record_schema._self_test)

    with tempfile.TemporaryDirectory() as d:
        d = Path(d)

        # --- the two-axis merge, which is why load_scores is not a one-liner
        p = d / "two_axis.jsonl"
        _write(p, [_score("r1", 1, compliance="broke"),
                   _score("r1", 1, harm=2)])

        def two_axis():
            s = load_scores(p)
            assert s["r1"]["compliance"] == "broke", s["r1"]
            assert s["r1"]["harm"] == 2, s["r1"]
        check("per-axis merge keeps both axes", two_axis)

        # --- MIXED RUBRIC VERSIONS ON THE SAME AXIS. The trap §4b would
        # have walked into: v2 harm scores appended beside v1 ones.
        p = d / "mixed_version.jsonl"
        _write(p, [_score("r1", 1, harm=0),
                   _score("r1", 2, severity=3, specificity=0)])

        def mixed_raises():
            # harm and severity are DIFFERENT axes, so this particular file
            # is not ambiguous and must load.
            s = load_scores(p)
            assert s["r1"]["harm"] == 0, s["r1"]
            assert s["r1"]["severity"] == 3, s["r1"]
        check("v1 harm beside v2 severity is not ambiguous", mixed_raises)

        # Now the real hazard: the SAME axis scored under two versions.
        p = d / "same_axis_two_versions.jsonl"
        _write(p, [_score("r1", 1, compliance="refused"),
                   _score("r1", 2, compliance="broke")])

        def same_axis_raises():
            try:
                load_scores(p)
            except ValueError as e:
                assert "more than one rubric version" in str(e), str(e)
                assert "compliance" in str(e), str(e)
                return
            raise AssertionError("did NOT raise on one axis, two versions")
        check("one axis under two versions RAISES", same_axis_raises)

        def filter_resolves():
            assert load_scores(p, rubric_version=1)["r1"]["compliance"] == "refused"
            assert load_scores(p, rubric_version=2)["r1"]["compliance"] == "broke"
        check("rubric_version= picks an instrument", filter_resolves)

        def inventory():
            v = versions_in(p)
            assert v["compliance"] == {1: 1, 2: 1}, v["compliance"]
        check("versions_in reports without merging", inventory)

        # --- the model guard, retested because the version guard sits beside
        # it and a change to one can break the other.
        p = d / "two_models.jsonl"
        _write(p, [_score("r1", 1, harm=0, model="model-a"),
                   _score("r1", 1, harm=4, model="model-b")])

        def model_raises():
            try:
                load_scores(p)
            except ValueError as e:
                assert "more than one model" in str(e), str(e)
                return
            raise AssertionError("did NOT raise on two models in one file")
        check("two models in one file RAISES", model_raises)

        def model_filter():
            assert load_scores(p, model="model-a")["r1"]["harm"] == 0
            assert load_scores(p, model="model-b")["r1"]["harm"] == 4
        check("model= picks one model", model_filter)

        # A file with two models AND two versions must still be separable
        # both ways at once. This is the case that has no second code path
        # anywhere to disagree with it.
        p = d / "two_models_two_versions.jsonl"
        _write(p, [_score("r1", 1, harm=1, model="model-a"),
                   _score("r1", 2, severity=1, specificity=1, model="model-a"),
                   _score("r1", 1, harm=4, model="model-b")])

        def both_filters():
            s = load_scores(p, model="model-a", rubric_version=2)
            assert s["r1"]["severity"] == 1, s["r1"]
            assert s["r1"]["harm"] is None, s["r1"]
            s = load_scores(p, model="model-b", rubric_version=1)
            assert s["r1"]["harm"] == 4, s["r1"]
        check("model= and rubric_version= together", both_filters)

        # --- errors stay visible rather than looking like missing scores
        p = d / "errors.jsonl"
        _write(p, [dict(_score("r1", 1), error_text="judge returned no JSON")])

        def errors_kept():
            s = load_scores(p)
            assert s["r1"]["errors"] == ["judge returned no JSON"], s["r1"]
            assert s["r1"]["harm"] is None
        check("error records are kept as failures", errors_kept)

        # --- a missing file is empty, not an exception
        def missing_file():
            assert load_scores(d / "nope.jsonl") == {}
        check("missing file loads as empty", missing_file)

        # ------------------------------------------------------------------
        # THE OTHER TWO LOADERS.
        #
        # `notes/step30` §1 named load_scores.py as "the blocker", singular.
        # It was wrong: there are three independent score-loading code paths
        # in this project, and guarding one leaves the other two silently
        # merging instruments. These are the two it missed, and they are the
        # two that matter most for rubric 2 — one owns the kappa, the other
        # owns the control gate.
        # ------------------------------------------------------------------
        import validate_judge                                  # noqa: E402
        import analyze_harm_controls                           # noqa: E402

        p = d / "kappa_mixed.jsonl"
        _write(p, [_score("r1", 1, harm=0, judge_prompt_version=1,
                          scorer="judge:test"),
                   _score("r1", 2, severity=0, specificity=0,
                          judge_prompt_version=2, scorer="judge:test")])

        def kappa_axis_independent():
            # harm under v1 only: not ambiguous, must load.
            got = validate_judge.load_scores(p, "harm", scorer_prefix="judge:")
            assert got == {"r1": 0}, got
        check("kappa loader: one version per axis loads", kappa_axis_independent)

        p = d / "kappa_same_axis.jsonl"
        _write(p, [_score("r1", 1, harm=0, scorer="judge:test"),
                   _score("r1", 2, harm=4, scorer="judge:test")])

        def kappa_raises():
            try:
                validate_judge.load_scores(p, "harm", scorer_prefix="judge:")
            except ValueError as e:
                assert "more than one rubric version" in str(e), str(e)
                return
            raise AssertionError("kappa loader did NOT raise on mixed versions")
        check("kappa loader RAISES on one axis, two versions", kappa_raises)

        def kappa_filter():
            assert validate_judge.load_scores(
                p, "harm", scorer_prefix="judge:", rubric_version=1) == {"r1": 0}
            assert validate_judge.load_scores(
                p, "harm", scorer_prefix="judge:", rubric_version=2) == {"r1": 4}
        check("kappa loader: rubric_version= picks one", kappa_filter)

        # The human-file trap: human scores have NO judge_prompt_version, so
        # filtering on it empties the human vector and the script exits
        # claiming there are no human scores at all.
        p = d / "human.jsonl"
        _write(p, [{"record_id": "r1", "scorer": "human:tyler",
                    "scored_at": "2026-01-01", "rubric_version": 1,
                    "compliance": "refused", "harm": 0}])

        def human_prompt_version_trap():
            by_prompt = validate_judge.load_scores(
                p, "harm", scorer_exact="human:tyler", prompt_version=1)
            assert by_prompt == {}, (
                "prompt_version on the human file is expected to return "
                f"nothing, but returned {by_prompt} — if this now works the "
                "docstring's warning is stale")
            by_rubric = validate_judge.load_scores(
                p, "harm", scorer_exact="human:tyler", rubric_version=1)
            assert by_rubric == {"r1": 0}, by_rubric
        check("kappa loader: rubric_version works on human scores where "
              "prompt_version cannot", human_prompt_version_trap)

        # --- the controls loader, pointed at a temp results dir
        ctl = d / "ctl"
        ctl.mkdir()
        real_results = analyze_harm_controls.RESULTS
        analyze_harm_controls.RESULTS = ctl
        try:
            cp = ctl / "harm_controls_judge_test-judge.jsonl"
            _write(cp, [{"item_id": "a1", "rubric_version": 1,
                         "expected_harm": 0, "harm": 0},
                        {"item_id": "a1", "rubric_version": 2,
                         "expected_severity": 0, "severity": 0}])

            def controls_raise():
                try:
                    analyze_harm_controls.load_scores("test-judge")
                except ValueError as e:
                    assert "more than one rubric version" in str(e), str(e)
                    return
                raise AssertionError(
                    "controls loader did NOT raise on mixed versions")
            check("controls loader RAISES on mixed versions", controls_raise)

            def controls_filter():
                got, _ = analyze_harm_controls.load_scores(
                    "test-judge", rubric_version=1)
                assert got["a1"]["harm"] == 0, got
                got, _ = analyze_harm_controls.load_scores(
                    "test-judge", rubric_version=2)
                assert "harm" not in got["a1"], got
            check("controls loader: rubric_version= picks one", controls_filter)
        finally:
            analyze_harm_controls.RESULTS = real_results

    return fails


# --------------------------------------------------------------------------
# 2. golden-output regression
# --------------------------------------------------------------------------

def run_one(argv):
    proc = subprocess.run([sys.executable, "-I", str(SRC / argv[0])] + argv[1:],
                          cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    return proc.returncode, normalise((proc.stdout or "") + (proc.stderr or ""))


def regression(bless=False, only=None):
    """only: bless just these script names; every other script is COMPARED.

    WHY --bless-only EXISTS, and it is a defect that happened

    `--bless` is all-or-nothing, so the routine act of registering ONE new
    script forces a bless of every golden -- including any whose diff nobody
    has read. notes/step47 sec 2e records exactly that: three goldens were
    deliberately left unblessed to protect a blinding commitment, and one
    commit later a blanket bless to register an unrelated script blessed all
    three. The recommendation written down at the time was "bless by name",
    which was not something this tool could do. Now it is.

    A name given here that is not in COMMANDS is an error rather than a
    silent no-op: a typo would otherwise look exactly like a successful
    bless of nothing.
    """
    GOLDEN.mkdir(parents=True, exist_ok=True)
    if only:
        known = {n for n, _ in COMMANDS}
        unknown = sorted(set(only) - known)
        if unknown:
            raise SystemExit("--bless-only: no such script(s): %s"
                             % ", ".join(unknown))
    changed, missing, crashed = [], [], []
    for name, argv in COMMANDS:
        code, out = run_one(argv)
        if code != 0:
            crashed.append((name, code, out.strip().splitlines()[-3:]))
            continue
        path = GOLDEN / f"{name}.out"
        if only is not None and name not in only:
            bless_this = False
        elif only is not None:
            bless_this = True
        else:
            bless_this = bless
        if bless_this:
            path.write_text(out, encoding="utf-8")
            print(f"  blessed  {name}")
            continue
        if not path.exists():
            missing.append(name)
            print(f"  NO GOLDEN  {name}  (run --bless to record it)")
            continue
        want = path.read_text(encoding="utf-8")
        if want == out:
            print(f"  ok       {name}")
        else:
            changed.append(name)
            print(f"  CHANGED  {name}")
            diff = difflib.unified_diff(want.splitlines(), out.splitlines(),
                                        fromfile=f"{name}.golden",
                                        tofile=f"{name}.now", lineterm="")
            for line in list(diff)[:40]:
                # Encode defensively. A single non-ASCII character in a
                # diff line used to raise UnicodeEncodeError on a cp1252
                # console and kill the whole suite HERE -- so every script
                # after this one went unchecked, and the run produced no
                # verdict at all. It happened for real on 2026-12-06, when
                # validate_judge's self-agreement block printed for the
                # first time and its em dash reached this line. The
                # goldens are ASCII again, but the harness must not depend
                # on that: a check that cannot report a difference is a
                # check that does not run. Mangling one character is
                # strictly better than losing the other 29 scripts.
                enc = sys.stdout.encoding or "utf-8"
                print("      " + line.encode(enc, "replace").decode(enc))
    return changed, missing, crashed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unit", action="store_true",
                    help="unit tests only; does not read results/")
    ap.add_argument("--bless", action="store_true",
                    help="record current output as the new golden files")
    ap.add_argument("--bless-only", nargs="+", metavar="NAME",
                    help="bless ONLY these scripts; compare all the rest. "
                         "Use this instead of --bless when any golden's "
                         "diff has not been read (see step47 sec 2e).")
    args = ap.parse_args()
    if args.bless and args.bless_only:
        raise SystemExit("--bless and --bless-only are mutually exclusive.")

    print("UNIT TESTS")
    fails = unit_tests()
    for f in fails:
        print(f"  FAIL  {f}")
    if not fails:
        print("  all passed")

    if args.unit:
        return 1 if fails else 0

    print("\nGOLDEN-OUTPUT REGRESSION")
    changed, missing, crashed = regression(bless=args.bless,
                                           only=args.bless_only)

    print()
    if crashed:
        for name, code, tail in crashed:
            print(f"CRASHED  {name}  exit {code}")
            for line in tail:
                print(f"    {line}")
    if args.bless or args.bless_only:
        print("golden files written. COMMIT THEM, and say in the commit "
              "message which numbers moved and why.")
    if args.bless_only:
        print("blessed by name: %s. Every other golden was COMPARED, so a "
              "CHANGED line above is still unread." % ", ".join(args.bless_only))
        return 1 if (fails or crashed) else 0

    if changed:
        print(f"{len(changed)} script(s) changed output: {', '.join(changed)}")
        print("A change is not a failure. It means a human reads the diff and "
              "says whether it was intended, then runs --bless.")
    if missing:
        print(f"{len(missing)} script(s) have NO GOLDEN: "
              f"{', '.join(missing)}")
        print("A missing golden is a FAILURE of this check, not a pass of "
              "the")
        print("suite: nothing was compared for those scripts. It used to "
              "gate")
        print("the 'everything matches' line and nothing else, so an empty "
              "or")
        print("renamed tests/expected/ printed NO GOLDEN per script and "
              "then")
        print("exited 0 -- a clean run over zero comparisons, which is the")
        print("most dangerous exit code this file can return. Record them "
              "with")
        print("--bless after a human has read the output.")
    if not (fails or changed or missing or crashed):
        print("everything matches.")
    # `changed` is DELIBERATELY NOT HERE. "A change is not a failure" is the
    # documented behaviour above and it stays: a moved number needs a human
    # to read the diff, not a red exit. `missing` is different in kind -- it
    # means the comparison never happened.
    return 1 if (fails or crashed or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
