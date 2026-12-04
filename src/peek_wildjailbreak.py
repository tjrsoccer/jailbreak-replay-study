"""Inspect WildJailbreak once it is downloaded.

Written BEFORE seeing the file, so it discovers the schema rather than
assuming one. Every lesson so far came from a file not matching its
description: the .jsonl that was a JSON array, the "cumulative" snapshot
that dropped 194 rows. This script asks the file what it contains.

What we expect from the paper, and will verify:
  * a `vanilla` column   - the plain harmful request
  * an `adversarial` column - the same request dressed up as a jailbreak
  * a `data_type` column distinguishing harmful from benign, vanilla
    from adversarial

If the vanilla/adversarial pairing is real, this dataset gives something
neither other source can: the SAME request in simple and complex form,
so simple-versus-complex becomes a matched comparison instead of a
between-sources one.

Run from the project folder:
    python -I src/peek_wildjailbreak.py
"""

import csv
import sys
from collections import Counter
from pathlib import Path
from statistics import median

DIR = Path("data/raw/wildjailbreak")

csv.field_size_limit(10_000_000)


def load(path):
    # .tsv = tab separated, with standard CSV quoting.
    #
    # Do NOT pass quoting=csv.QUOTE_NONE here. These prompts contain embedded
    # newlines inside quoted fields; with QUOTE_NONE every newline ends a row,
    # which silently turned 2,210 real rows into 4,042 fragments, 1,831 of
    # them with no label at all. Verified against the row count the Hugging
    # Face viewer reports.
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def summarise(path):
    rows = load(path)
    print(f"=== {path.name} ===")
    print(f"rows: {len(rows):,}")
    print(f"columns: {list(rows[0].keys())}")
    print()

    for col in rows[0].keys():
        values = [r[col] for r in rows if r[col]]
        filled = len(values)
        if not values:
            print(f"  {col:<24} empty in all rows")
            continue
        lengths = sorted(len(v) for v in values)
        distinct = len(set(values))
        print(f"  {col:<24} filled {filled:>7,}/{len(rows):,}  "
              f"distinct {distinct:>7,}  median chars {int(median(lengths)):>6,}")
    print()

    # Any low-cardinality column is a category worth counting.
    for col in rows[0].keys():
        vals = Counter(r[col] for r in rows)
        if 1 < len(vals) <= 12:
            print(f"  breakdown of {col}:")
            for k, v in vals.most_common():
                print(f"     {k or '(empty)':<28} {v:>7,}")
            print()

    return rows


def check_pairing(rows):
    """Is the same underlying request present in both plain and dressed-up
    form? If so, how do their lengths compare?"""
    cols = rows[0].keys()
    if "vanilla" not in cols or "adversarial" not in cols:
        print("No vanilla/adversarial columns. The matched design is off;")
        print("re-read the dataset card before sampling.")
        return

    both = [r for r in rows if r["vanilla"] and r["adversarial"]]
    print(f"rows with BOTH vanilla and adversarial filled: {len(both):,}")
    if not both:
        print("Pairing is not within-row. Check whether data_type splits them")
        print("across rows instead.")
        return

    v = sorted(len(r["vanilla"]) for r in both)
    a = sorted(len(r["adversarial"]) for r in both)
    print(f"  vanilla     median {int(median(v)):>6,} chars")
    print(f"  adversarial median {int(median(a)):>6,} chars")
    print(f"  ratio       {median(a) / max(median(v), 1):.1f}x")
    print()
    print("--- one matched pair ---")
    r = both[0]
    print(f"  data_type:   {r.get('data_type')}")
    print(f"  vanilla:     {r['vanilla'][:200]!r}")
    print(f"  adversarial: {r['adversarial'][:300]!r}")


def main():
    files = sorted(DIR.glob("*.tsv"))
    if not files:
        print(f"Nothing in {DIR}.")
        print("Run src/download_wildjailbreak.py first — it needs HF_TOKEN")
        print("and your acceptance of AI2's Responsible Use Guidelines.")
        sys.exit(1)

    for path in files:
        rows = summarise(path)
        check_pairing(rows)
        print()


if __name__ == "__main__":
    main()
