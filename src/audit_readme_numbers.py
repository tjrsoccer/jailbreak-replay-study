"""Every number on the publication surface, checked against live output.

notes/step26 section 2b is this project's governing failure mode: prose
and numbers live in different files and nothing forces them to agree.
README.md is the publication surface and the file most often patched by
hand. This makes the disagreement mechanical to find.

WHAT IT DOES. Extracts every numeric token from README's summary and
findings sections (everything above ## How it works), and from the whole
of FINDINGS.md and LIMITATIONS.md, and checks each against the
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
LIMITATIONS = ROOT / "LIMITATIONS.md"
FINDINGS = ROOT / "FINDINGS.md"
GOLDEN = ROOT / "tests" / "expected"
# TWO regions, not one. The findings sections were the original scope.
# The ABSTRACT was added to README on 2026-12-05 and carries nine
# figures -- it is the most-read part of the file and was outside this
# check's scope on the day it was written, which is precisely the
# limitation this script prints about itself. Scope that a figure can be
# added just outside is not scope.
#
# Everything between them is design, pipeline and responsible-use prose,
# where the numbers are rule counts, step numbers and dataset years
# rather than results. Auditing it would bury two real adjudications in
# a dozen false ones.
#
# THREE regions since 2026-12-07, in TWO files. The limitations moved out
# of README into LIMITATIONS.md on that date. They carry more figures
# than the rest of README put together, so the move would have taken
# them out of scope silently; a start marker of None means "the whole
# file", and the file must exist or the script aborts, exactly as it
# does for a missing heading.
#
# 2026-12-07 again: README was restructured to nine short sections and
# the findings list moved to FINDINGS.md, so README's old "findings"
# region (## Known limitations onward) no longer exists. README's
# result figures now all sit above ## How it works; everything below
# that heading is pipeline, licence and pointers.
REGIONS = [("README", README, "abstract", "# It Should Be Fixed",
            "## How it works"),
           ("FINDINGS", FINDINGS, "findings", None, None),
           ("LIMITATIONS", LIMITATIONS, "limitations", None, None)]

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

    spans = []
    for label, path, name, start_marker, end_marker in REGIONS:
        if not path.exists():
            print(f"ABORT: {path.name} is missing. It is in this script's "
                  "scope by name; refusing to pass without it.")
            return 1
        lines = path.read_text(encoding="utf-8").splitlines()
        if start_marker is None:
            a = 0
        else:
            try:
                a = next(i for i, l in enumerate(lines)
                         if l.startswith(start_marker))
            except StopIteration:
                print(f"ABORT: {path.name} has no '{start_marker}' heading. "
                      "This script's scope is defined by its headings; "
                      "refusing to guess.")
                return 1
        if end_marker is None:
            b = len(lines)
        else:
            b = next((i for i, l in enumerate(lines)
                      if i > a and l.startswith(end_marker)), len(lines))
        spans.append((label, name, lines, a, b))

    golden = "\n".join(
        p.read_text(encoding="utf-8", errors="replace") for p in outs)

    rows = []
    for label, name, lines, a, b in spans:
        for n, line in enumerate(lines[a:b], start=a + 1):
            quoted = line.lstrip().startswith(">")
            for m in TOKEN.finditer(line):
                tok = m.group(0)
                found = any(v in golden for v in variants(tok))
                rows.append((n, tok, found, quoted, line.strip(), name,
                             label))

    misses = [r for r in rows if not r[2]]
    print("README NUMBERS vs LIVE SCRIPT OUTPUT")
    print("=" * 62)
    print(f"  scripts contributing output:  {len(outs)}")
    for label, name, lines, a, b in spans:
        print(f"  region audited:               {name:<12} "
              f"{label}:{a + 1}-{b}")
    print(f"  numeric tokens found:         {len(rows)}")
    print(f"  present in script output:     {len(rows) - len(misses)}")
    print(f"  NEEDING ADJUDICATION:         {len(misses)}")
    if misses:
        print()
        for n, tok, _f, quoted, ctx, region, label in misses:
            tag = "[in a quoted block]" if quoted else f"[{region}]"
            # ASCII only. The context line is README prose, which holds
            # em dashes and section signs; a cp1252 console turns those
            # into replacement characters, so the golden would differ
            # between environments and the suite would report a change
            # that is purely an encoding artefact. Already cost this
            # project one UnicodeEncodeError crash in run_all's diff
            # printer on a section sign.
            flat = ctx.encode("ascii", "replace").decode("ascii")
            print(f"  {label}:{n}  {tok}  {tag}")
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
    print("     CONTRIBUTING-NOTES sec 4.7 is about exactly that failure.")
    print("   - the design, pipeline and responsible-use prose between")
    print("     the two regions, where the numbers are rule counts and")
    print("     dataset years rather than results.")
    print("   - CONTRIBUTING-NOTES.md and notes/, which carry their own copies.")
    print("   - whether LIMITATIONS.md and README still agree where they")
    print("     overlap. They are checked against the scripts, not against")
    print("     each other.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
