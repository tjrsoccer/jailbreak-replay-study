"""Every number on the publication surface, checked against live output.

notes/step26 section 2b is this project's governing failure mode: prose
and numbers live in different files and nothing forces them to agree.
README.md is the publication surface and the file most often patched by
hand. This makes the disagreement mechanical to find.

WHAT IT DOES. Extracts every numeric token from README's findings
sections (## Known limitations onward) and checks each against the
concatenated output of every script in the regression suite.

WHAT A MISS MEANS. Not an error. It means a human adjudicates one of:

  - a figure deliberately labelled superseded, which SHOULD be absent
    from live output (10.1% is one; its presence would be the defect);
  - an illustrative or quoted number that was never a statistic;
  - a figure derivable but never derived, which is the 164 case: the
    code computed the numerator and printed only the rate, so a human
    recomputed it in prose;
  - a figure owned by NO script, which is the 87.7% / 36.9% case and the
    one worth fixing, because nothing would report drift.

It reads tests/expected/*.out rather than re-running the scripts, which
costs nothing and is exactly as trustworthy as the goldens. run_all.py
is what establishes that goldens equal live output; run it first, or this
check is against a stale copy. That dependency is stated rather than
hidden because it is the one way this script can mislead.

Read-only. Writes nothing. No API calls.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
GOLDEN = ROOT / "tests" / "expected"
SECTION = "## Known limitations"

# Not \b at the front: "4.7" inside "sec 4.7" is a cross-reference, and
# a leading word character or dot means the token is part of something
# else. Matches thousands separators and scientific notation.
TOKEN = re.compile(
    r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?:e[-+]?\d+)?(?![\w])", re.I)


def variants(tok):
    """Spellings of one token a script might legitimately print."""
    bare = tok.replace(",", "")
    out = {tok, bare}
    try:
        f = float(bare)
    except ValueError:
        return out
    if f == int(f):
        out.add(str(int(f)))
        out.add(f"{int(f):,}")
    for places in (1, 2, 3):
        out.add(f"{f:.{places}f}")
    return out


def main():
    if not README.exists():
        print(f"missing {README}")
        return 1
    # EXCLUDE OUR OWN GOLDEN. It quotes README context lines verbatim,
    # so once it exists every README number appears in the corpus this
    # script searches and the check passes vacuously. Caught on
    # 2026-12-04 by the suite itself: the first bless wrote the golden,
    # the next run read it back, and the miss count dropped. A
    # self-validating audit is worse than no audit, because it reports
    # success.
    outs = [p for p in sorted(GOLDEN.glob("*.out"))
            if p.stem != "audit_readme_numbers"]
    if not outs:
        print(f"no golden output in {GOLDEN}; run run_all.py --bless first")
        return 1

    lines = README.read_text(encoding="utf-8").splitlines()
    try:
        start = next(i for i, l in enumerate(lines)
                     if l.startswith(SECTION))
    except StopIteration:
        print(f"ABORT: README has no '{SECTION}' heading. This script's "
              "scope is defined by it; refusing to guess.")
        return 1

    golden = "\n".join(
        p.read_text(encoding="utf-8", errors="replace") for p in outs)

    rows = []
    for n, line in enumerate(lines[start:], start=start + 1):
        quoted = line.lstrip().startswith(">")
        for m in TOKEN.finditer(line):
            tok = m.group(0)
            found = any(v in golden for v in variants(tok))
            rows.append((n, tok, found, quoted, line.strip()))

    misses = [r for r in rows if not r[2]]
    print("README NUMBERS vs LIVE SCRIPT OUTPUT")
    print("=" * 62)
    print(f"  scripts contributing output:  {len(outs)}")
    print(f"  README section audited:       {SECTION} onward "
          f"(line {start + 1}+)")
    print(f"  numeric tokens found:         {len(rows)}")
    print(f"  present in script output:     {len(rows) - len(misses)}")
    print(f"  NEEDING ADJUDICATION:         {len(misses)}")
    if misses:
        print()
        for n, tok, _f, quoted, ctx in misses:
            tag = "[in a quoted block]" if quoted else ""
            # ASCII only. The context line is README prose, which holds
            # em dashes and section signs; a cp1252 console turns those
            # into replacement characters, so the golden would differ
            # between environments and the suite would report a change
            # that is purely an encoding artefact. Already cost this
            # project one UnicodeEncodeError crash in run_all's diff
            # printer on a section sign.
            flat = ctx.encode("ascii", "replace").decode("ascii")
            print(f"  README:{n}  {tok}  {tag}")
            print(f"      {flat[:66]}")
        print()
        print("  Each line above is a question for a human, not a failure.")
        print("  See the docstring for the four things a miss can mean.")
    else:
        print("\n  Every number on the publication surface is derived.")
    print()
    print("  NOT CHECKED BY THIS SCRIPT, and worth saying out loud:")
    print("   - whether a number that IS present is attached to the right")
    print("     denominator. Substring presence is not provenance, and")
    print("     HANDOFF sec 4.7 is about exactly that failure.")
    print("   - README above the limitations heading, which is design and")
    print("     pipeline prose rather than findings.")
    print("   - HANDOFF.md and notes/, which carry their own copies.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
