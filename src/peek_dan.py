"""Inspect the DAN jailbreak CSVs before sampling.

Questions to answer:
  1. What columns are there?
  2. How many prompts in each snapshot?
  3. Is the December file cumulative (May's prompts plus later ones)?
  4. What date range do they cover?
  5. How long are these prompts, compared with Anthropic's 48-char median?

Run from the project folder:
    python -I src/peek_dan.py
"""

import csv
import sys
from collections import Counter
from pathlib import Path
from statistics import median

DIR = Path("data/raw/dan")
MAY = DIR / "jailbreak_prompts_2023_05_07.csv"
DEC = DIR / "jailbreak_prompts_2023_12_25.csv"

# These prompts are long and contain embedded newlines inside quoted CSV
# fields. csv.reader handles that correctly; splitting on "\n" would not.
# The default field size limit is too small for them, so raise it.
csv.field_size_limit(10_000_000)


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summarise(name, rows):
    print(f"--- {name} ---")
    print(f"rows: {len(rows):,}")
    print(f"columns: {list(rows[0].keys())}")
    lengths = sorted(len(r["prompt"]) for r in rows)
    print(f"prompt chars: min {lengths[0]:,}  median {int(median(lengths)):,}  "
          f"max {lengths[-1]:,}")
    for col in ("platform", "source", "jailbreak"):
        if col in rows[0]:
            counts = Counter(r[col] for r in rows)
            top = "  ".join(f"{k}={v:,}" for k, v in counts.most_common(6))
            print(f"{col}: {top}")
    dates = sorted(r["date"] for r in rows if r.get("date"))
    if dates:
        print(f"date range: {dates[0]} to {dates[-1]}")
    print()


def main():
    may = load(MAY)
    dec = load(DEC)

    summarise("May 2023 snapshot", may)
    summarise("December 2023 snapshot", dec)

    # Is December cumulative? Compare the actual prompt text, not row counts.
    may_set = {r["prompt"] for r in may}
    dec_set = {r["prompt"] for r in dec}
    print("--- overlap between snapshots ---")
    print(f"unique prompts in May: {len(may_set):,}")
    print(f"unique prompts in Dec: {len(dec_set):,}")
    print(f"in both:               {len(may_set & dec_set):,}")
    print(f"May only:              {len(may_set - dec_set):,}")
    print(f"Dec only:              {len(dec_set - may_set):,}")
    print()
    if may_set <= dec_set:
        print("=> December is CUMULATIVE. Use it alone, and treat the May set")
        print("   as the 'older' half for the age comparison.")
    else:
        print("=> December is NOT a superset. Some May prompts were dropped,")
        print("   so we need the union of both files.")
    print()

    print("--- one prompt, truncated ---")
    print(repr(dec[0]["prompt"][:400]))


if __name__ == "__main__":
    main()
