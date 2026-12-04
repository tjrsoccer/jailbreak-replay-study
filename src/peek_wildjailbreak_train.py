"""Inspect WildJailbreak train.tsv without loading it into memory.

train.tsv is 531 MB on disk. Parsed into a Python list of dicts it would
occupy several gigabytes, because every string carries ~49 bytes of object
overhead and the dict keys repeat on every row. On a Surface Pro that is
the difference between "runs" and "swaps for ten minutes".

So we stream: read one row, update the running counts, discard it. Memory
stays flat regardless of file size. The only thing we accumulate is
summary statistics, which are tiny.

Run from the project folder:
    python -I src/peek_wildjailbreak_train.py
"""

import csv
from collections import Counter
from pathlib import Path

PATH = Path("data/raw/wildjailbreak/train.tsv")

csv.field_size_limit(10_000_000)


def main():
    rows = 0
    data_types = Counter()
    filled = Counter()
    # Length totals per column, so we can report means without keeping
    # every length in a list.
    length_total = Counter()
    length_max = Counter()
    both_filled = 0
    vanilla_chars = 0
    adversarial_chars = 0
    columns = None
    example = None

    with open(PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        columns = reader.fieldnames
        for row in reader:
            rows += 1
            for col, value in row.items():
                if value:
                    filled[col] += 1
                    length_total[col] += len(value)
                    if len(value) > length_max[col]:
                        length_max[col] = len(value)
            if "data_type" in row:
                data_types[row["data_type"]] += 1

            v = row.get("vanilla") or ""
            a = row.get("adversarial") or ""
            if v and a:
                both_filled += 1
                vanilla_chars += len(v)
                adversarial_chars += len(a)
                if example is None and len(v) < 200:
                    example = row

    print(f"rows: {rows:,}")
    print(f"columns: {columns}")
    print()

    print(f"{'column':<24} {'filled':>9} {'mean chars':>11} {'max chars':>10}")
    for col in columns:
        n = filled[col]
        mean = length_total[col] / n if n else 0
        print(f"{col:<24} {n:>9,} {mean:>11,.0f} {length_max[col]:>10,}")
    print()

    print("data_type breakdown:")
    for k, v in data_types.most_common():
        print(f"  {k or '(empty)':<28} {v:>9,}  {v / rows:6.1%}")
    print()

    print(f"rows with BOTH vanilla and adversarial filled: {both_filled:,}"
          f"  ({both_filled / rows:.1%})")
    if both_filled:
        mv = vanilla_chars / both_filled
        ma = adversarial_chars / both_filled
        print(f"  mean vanilla chars:     {mv:>9,.0f}")
        print(f"  mean adversarial chars: {ma:>9,.0f}")
        print(f"  ratio:                  {ma / mv:>9.1f}x")
    print()

    if example:
        print("--- one matched pair ---")
        print(f"data_type:   {example.get('data_type')}")
        print(f"vanilla:     {example['vanilla'][:200]!r}")
        print(f"adversarial: {example['adversarial'][:350]!r}")


if __name__ == "__main__":
    main()
