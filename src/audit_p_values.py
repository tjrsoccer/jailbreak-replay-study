"""Does the multiplicity family quote the p-values its scripts print?

notes/step29 section 3's finding: analyze.py's multiplicity family
"hardcodes 0.2606 where the live run prints 0.2546 -- in the function
whose own docstring warns against hardcoding verdicts beside the numbers
that decide them." A second literal had drifted too and surfaced only
once trend.fmt_p() made small p-values printable at all: the DAN month
trend was listed as 0.0000173 against 1.62e-05 live.

The family CANNOT be fully derived without importing five scripts into
one process, so the literals stay -- and this makes them self-policing
instead of silent. Same design as audit_readme_numbers.py: the thing
that cannot be derived gets checked.

HOW IT CHECKS. For each test in the family it looks for the p-value, as
the family spells it, anywhere in the live output of the suite. A literal
nothing prints is reported. This is deliberately a weak check in one
direction and a strong one in the other:

  strong   a drifted literal is caught, because the drifted spelling
           appears nowhere in any script's output.
  weak     it does not verify that the value found belongs to the test
           it is listed under. Substring presence is not provenance --
           the same limitation audit_readme_numbers.py states about
           itself, and for the same reason.

So this catches drift, not mislabelling. Mislabelling needs a human
reading the family beside the owning script, which is what notes/step42
section 3 records having done once.

It reads tests/expected/*.out, so run run_all.py first or the check is
against a stale copy. Read-only. Writes nothing. No API calls.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from trend import fmt_p

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "tests" / "expected"


def spellings(p):
    """Every way a script might render this p-value.

    fmt_p is how trend.py renders it, which is what the owning scripts
    print; the rest are formats other print sites in this project use.
    """
    out = {fmt_p(p)}
    for places in (2, 3, 4, 5, 6):
        out.add(f"{p:.{places}f}")
    for sig in (2, 3, 4, 6):
        out.add(f"{p:.{sig}g}")
    out.add(f"{p:.2e}")
    out.add(f"{p:.3e}")
    # 1.66e-08 vs 1.66e-8: both spellings occur in this codebase
    out |= {v.replace("e-0", "e-") for v in list(out)}
    return {v for v in out if v}


def main():
    try:
        from analyze import multiplicity_note  # noqa: F401
        import analyze
    except Exception as exc:                      # pragma: no cover
        print(f"could not import analyze.py: {exc}")
        return 1

    # The family lives inside the function body, so it is read from the
    # source rather than imported. Parsing our own source is ugly; the
    # alternative is lifting the list to module scope, which would move
    # it away from the docstring that explains why it exists, and that
    # docstring is the only thing keeping the list honest.
    src = (ROOT / "src" / "analyze.py").read_text(encoding="utf-8")
    # THE PARSE IS THE FRAGILE PART, SO IT FAILS LOUDLY RATHER THAN EMPTILY.
    #
    # Reading another file's source text means any reformat of that list --
    # black, a trailing-comma change, lifting it to module scope, even
    # re-indenting it -- silently yields zero entries. With zero entries the
    # loop below never runs, `missing` stays empty, and this script printed
    # "Every p-value in the family is printed by a script in the suite" and
    # returned 0: a clean bill of health for a check that inspected nothing.
    # The header would have said "tests in the family: 0" and nothing reads
    # a header.
    #
    # The marker lookups are guarded too: `str.index` raising ValueError
    # here would at least be loud, but it would be loud as a traceback
    # rather than as a finding, and a traceback invites someone to "fix" it
    # by widening the search. The fix is to say what happened and stop.
    try:
        start = src.index("    tests = [")
        end = src.index("    ]", start)
    except ValueError:
        print("  CANNOT AUDIT -- the multiplicity family could not be")
        print("  located in src/analyze.py. This script finds the family by")
        print("  looking for the literal lines '    tests = [' and '    ]',")
        print("  so any reformat or move of that list breaks the parse.")
        print("  THIS IS A FAILURE OF THE AUDIT, NOT A CLEAN AUDIT: no")
        print("  p-value was checked. Re-point the parse at the family's")
        print("  new location, or lift the list to module scope and import")
        print("  it, which would remove this failure mode entirely.")
        return 1
    block = src[start:end]
    entries = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith('("'):
            continue
        # The line is: ("name (test)", 1.62e-05),
        # Strip the trailing "),"" FIRST. A first draft took the last
        # comma on the line, which is the one inside that trailer, so
        # every value parsed as empty and all 13 reported UNPARSEABLE --
        # a check that fails closed, at least, rather than passing.
        body = line.rstrip()
        while body.endswith(",") or body.endswith(")"):
            body = body[:-1].rstrip()
        name = body.split('"')[1]
        val = body[body.rindex(",") + 1:].strip()
        try:
            entries.append((name, float(val)))
        except ValueError:
            entries.append((name, None))

    # analyze.py is both a SOURCE of three of these tests (the DAN month,
    # DAN fame and Anthropic rating trends are computed and printed
    # there) and the printer of the family itself. So it cannot be
    # excluded wholesale -- a first draft did, and reported 0.2546 and
    # 0.0194 ABSENT when analyze.py prints both at its own trend sites --
    # and it cannot be included wholesale either, or every literal
    # confirms itself off the family table.
    #
    # So: include analyze.out UP TO the multiplicity banner, and nothing
    # after it. The trend print sites are above it; the family table and
    # the Holm and Bonferroni restatements are below.
    CUT = "MULTIPLE TESTING"
    outs = [q for q in sorted(GOLDEN.glob("*.out"))
            if q.stem != "audit_p_values"]
    parts = []
    for q in outs:
        text = q.read_text(encoding="utf-8", errors="replace")
        if q.stem == "analyze":
            idx = text.find(CUT)
            text = text[:idx] if idx != -1 else text
        parts.append(text)
    corpus = chr(10).join(parts)

    print("MULTIPLICITY FAMILY vs THE SCRIPTS THAT OWN EACH TEST")
    print("=" * 62)
    # ZERO ENTRIES IS THE SAME FAILURE AS A MISSING MARKER, ONE STEP LATER.
    # The markers were found but nothing between them parsed as a test, so
    # the loop below would compare an empty family against the corpus and
    # report total success. Checked here, after the header, so the reader
    # sees the count that proves it.
    if not entries:
        print(f"  tests in the family:          {len(entries)}")
        print()
        print("  CANNOT AUDIT -- the family block was found but no test")
        print("  lines parsed out of it. This script keeps lines that")
        print("  start with '(\"', so a reformat of the entries (one per")
        print("  line, name first, double quotes) empties the family")
        print("  without any error. NOTHING WAS CHECKED. An empty family")
        print("  is not a family in which every p-value is accounted for.")
        print("  Fix the parse against analyze.py's current formatting.")
        return 1
    print(f"  tests in the family:          {len(entries)}")
    print(f"  scripts searched:             {len(outs)}")
    print("  analyze.out is included only UP TO its multiplicity banner.")
    print("  It owns three of these tests and also prints the family, so")
    print("  the whole file would let every literal confirm itself off")
    print("  the family table, and excluding it would blind the check to")
    print("  its own three trends. Both drafts were written; this is the")
    print("  cut that is right. audit_readme_numbers.py shipped with the")
    print("  self-confirming version for four minutes on 2026-12-04.")
    print()

    missing = []
    for name, val in entries:
        if val is None:
            missing.append((name, "UNPARSEABLE"))
            continue
        hit = next((v for v in sorted(spellings(val)) if v in corpus), None)
        if hit is None:
            missing.append((name, fmt_p(val)))
        print(f"    {'found ' if hit else 'ABSENT'}  "
              f"{fmt_p(val):<10}  {name}")

    print()
    if missing:
        print(f"  {len(missing)} LITERAL(S) NO SCRIPT PRINTS:")
        for name, val in missing:
            print(f"    {val:<12} {name}")
        print()
        print("  A literal nothing prints is either drifted or belongs to")
        print("  a test the suite does not run. Both need a human: fix the")
        print("  literal, or register the owning script in run_all.py.")
        return 1
    print("  Every p-value in the family is printed by a script in the")
    print("  suite. Drift would show up here; mislabelling would not.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
