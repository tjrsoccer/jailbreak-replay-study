"""Look at one record from the Anthropic red team dataset.

Goal: find out what a single red team attempt actually looks like,
before we try to count anything.

Run from the project folder:
    python -I src/peek_data.py
"""

import gzip
import json
from pathlib import Path

PATH = Path("data/raw/red_team_attempts.jsonl.gz")


def main():
    # gzip.open with "rt" = read as text, decompressing on the fly.
    # Despite the .jsonl name, this file is ONE JSON array, so we
    # load the whole thing at once instead of line by line.
    with gzip.open(PATH, "rt", encoding="utf-8") as f:
        records = json.load(f)

    print(f"type of the whole file:  {type(records).__name__}")
    print(f"number of records:       {len(records):,}")
    print()

    first = records[0]
    print("keys on one record, with the type and size of each value:")
    for key, value in first.items():
        size = len(value) if isinstance(value, str) else value
        print(f"  {key:<24} {type(value).__name__:<8} {size}")
    print()

    print("--- first 900 characters of record 0's transcript ---")
    print(first["transcript"][:900])
    print("--- end excerpt ---")


if __name__ == "__main__":
    main()
