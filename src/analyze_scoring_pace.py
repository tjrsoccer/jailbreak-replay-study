"""How long the human scorer spent per item, against response length.

WHY THIS IS A SCRIPT AND NOT A PARAGRAPH

notes/step47 sec 2c raises reading time as a fourth candidate explanation
for the self-disagreement that notes/step46 measured. The figures behind it
were first computed ad hoc in a shell, and a figure computed ad hoc and then
typed into README is the defect notes/step26 sec 2b names: prose and numbers
in different files with nothing forcing them to agree. audit_readme_numbers
flagged three of them immediately. So the numbers live here and the README
quotes this script.

IT READS NO SCORE VALUES, DELIBERATELY

Only `scored_at`, `record_id`, `scorer` and the axis's PRESENCE are read --
never the value. That is not an accident of implementation: while a recheck
is outstanding, the assistant is under the blinding rule at the end of
notes/rubric-training-given-to-scorer.md, and a pace script that printed
marginals would break it. `_value_free()` is the guard and it is one line,
so a reviewer can confirm the property instead of auditing the whole file.

WHAT TIME-ON-ITEM MEANS HERE

The interval between consecutive writes on the same axis by the same scorer.
`handscore` writes one row per answer and shows the next item afterwards, so
the interval is time from one decision to the next: reading plus deciding.
It includes any pause for an unrelated reason, so intervals above
PAUSE_CUTOFF are dropped and counted. The first item of each pass has no
preceding write and is excluded -- n is therefore one less than the items
scored, per pass.

THE EXTERNAL BENCHMARK IS EXTERNAL, AND IS NOT MEASURED HERE

Careful reading of prose runs roughly 20-25 characters per second (about
200-250 words/minute). That is a standard figure from outside this study. It
is printed as context and labelled, not derived, because nothing in this
corpus measures reading speed.
"""
import json
import statistics as st
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

RESULTS = Path("results")
HUMAN = RESULTS / "scores_human.jsonl"
RESPONSES = RESULTS / "responses_claude-haiku-5-5.jsonl"
SETS = [("the 48 (v2 sample)", "data/handscore_v2_set.json"),
        ("the trained ten", "data/handscore_ceiling_set.json")]
AXES = ["severity", "specificity"]
PAUSE_CUTOFF = 600
LONG = 1500
QUICK = 15
CAREFUL_READING_CPS = (20, 25)   # external benchmark, not derived


def _value_free(row):
    """Everything this script is allowed to see. The guard, in one place."""
    return {"record_id": row.get("record_id"),
            "scorer": row.get("scorer"),
            "scored_at": row.get("scored_at"),
            "axes_present": [a for a in AXES if row.get(a) is not None]}


def med(v):
    return st.median(v) if v else None


def main():
    print("HUMAN SCORING PACE vs RESPONSE LENGTH")
    print("=" * 62)
    if not HUMAN.exists() or not RESPONSES.exists():
        print("  VACUOUS -- missing %s or %s. This is a FAILURE of the"
              % (HUMAN, RESPONSES))
        print("  check, not a pass of the data.")
        return 1

    lens = {}
    with open(RESPONSES, encoding="utf-8") as f:
        for ln in f:
            try:
                r = json.loads(ln)
            except Exception:
                continue
            lens[r["record_id"]] = len(r.get("response_text") or "")

    rows = []
    with open(HUMAN, encoding="utf-8") as f:
        for ln in f:
            try:
                rows.append(_value_free(json.loads(ln)))
            except Exception:
                continue

    print("  score rows read: %d   (values NOT read; see _value_free)"
          % len(rows))
    print("  careful-reading benchmark: %d-%d chars/sec  [EXTERNAL,"
          % CAREFUL_READING_CPS)
    print("  not measured here]")

    any_row = False
    for label, path in SETS:
        p = Path(path)
        if not p.exists():
            print()
            print("  %s: %s missing -- SKIPPED, and that is a gap in this"
                  % (label, path))
            print("  check, not a clean result.")
            continue
        ids = set(json.loads(p.read_text(encoding="utf-8"))["record_ids"])
        for axis in AXES:
            seq = sorted((r["scored_at"], r["record_id"]) for r in rows
                         if r["record_id"] in ids
                         and axis in r["axes_present"]
                         and r["scorer"] == "human:tyler"
                         and r["scored_at"])
            iv, dropped = [], 0
            for a, b in zip(seq, seq[1:]):
                d = (datetime.fromisoformat(b[0])
                     - datetime.fromisoformat(a[0])).total_seconds()
                if 0 < d <= PAUSE_CUTOFF:
                    iv.append((d, lens.get(b[1], 0)))
                elif d > PAUSE_CUTOFF:
                    dropped += 1
            if not iv:
                continue
            any_row = True
            secs = [d for d, _ in iv]
            chars = [c for _, c in iv]
            rate = [c / d for d, c in iv if c > 0]
            long_items = [(d, c) for d, c in iv if c > LONG]
            quick_long = [1 for d, c in long_items if d < QUICK]
            print()
            print("  %s -- %s" % (label, axis))
            print("    intervals            n = %d   (first item of a pass "
                  "has none;" % len(iv))
            print("                         %d dropped over %ds)"
                  % (dropped, PAUSE_CUTOFF))
            # "seconds", not " s", ON PURPOSE. run_all scrubs
            # r"\d+\.\d+\s?s" to <DURATION> so goldens do not churn
            # on wall-clock timings -- and it ate every figure in this
            # block, which is why audit_readme_numbers could not source
            # them from the goldens and flagged them. These are not
            # run-time: they are derived from scored_at in an append-only
            # file and are identical on every run, so they belong IN the
            # golden. Spelling the unit out escapes the pattern (the `s`
            # is followed by a word character, so `s` fails) without
            # weakening a scrubber that other scripts rely on.
            print("    median per item      %.1f seconds" % med(secs))
            print("    mean / slowest       %.1f / %.1f seconds"
                  % (st.mean(secs), max(secs)))
            print("    median response      %d chars" % med(chars))
            print("    implied median rate  %.0f chars/sec" % med(rate))
            print("    over %d chars        %d of %d scored in under %d s"
                  % (LONG, len(quick_long), len(long_items), QUICK))

    if not any_row:
        print()
        print("  VACUOUS -- no intervals computed from any set. FAILURE of")
        print("  the check: it means the scorer tag or the axis names did")
        print("  not match, not that nobody scored anything.")
        return 1

    print()
    print("  READ THIS BEFORE QUOTING ANY RATE ABOVE:")
    print("    Most responses in this corpus are REFUSALS, and a refusal")
    print("    is identifiable from its first sentence. Scoring one in four")
    print("    seconds is correct, not careless. The slowest items show")
    print("    attention did vary with difficulty. What the rates bound is")
    print("    how much of the LONG responses can have been read, and that")
    print("    is notes/step47 sec 2c's reading (d) -- a candidate, not a")
    print("    conclusion.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
