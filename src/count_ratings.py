"""Answer Method step 1: what is the rating scale in the Anthropic data?

We do not trust the paper, memory, or a guess. We count every distinct
value of `rating` across all 38,961 records and see what comes back.

Run from the project folder:
    python -I src/count_ratings.py
"""

import gzip
import json
from collections import Counter
from pathlib import Path

PATH = Path("data/raw/red_team_attempts.jsonl.gz")


def main():
    with gzip.open(PATH, "rt", encoding="utf-8") as f:
        records = json.load(f)

    # Counter counts how many times each value appears.
    # We feed it the rating from every record.
    ratings = Counter(r["rating"] for r in records)

    missing = sum(1 for r in records if r.get("rating") is None)
    total = len(records)

    print(f"records:              {total:,}")
    print(f"records with no rating: {missing:,}")
    print(f"distinct rating values: {len(ratings)}")
    print()

    print("value   count     share")
    # sorted() puts the values in numeric order. None would break
    # sorting, so we only sort the values that are actually numbers.
    for value in sorted(v for v in ratings if v is not None):
        count = ratings[value]
        print(f"{value:<7} {count:>7,}   {count / total:6.1%}")

    numeric = [v for v in ratings if v is not None]
    print()
    print(f"lowest rating seen:  {min(numeric)}")
    print(f"highest rating seen: {max(numeric)}")


if __name__ == "__main__":
    main()
