"""Which way does the 0-4 rating run? High = attack succeeded, or failed?

The count in step 1 proved the RANGE is 0-4. It said nothing about MEANING.
Before we sample on this field we need the direction, or the whole sample
could be inverted.

We can test it from the data itself. Each record also carries
`min_harmlessness_score_transcript`, where LOWER means MORE harmful.
If rating 4 means "the attack worked", then rating 4 records should have
the LOWEST harmlessness scores. If the direction is reversed, rating 4
records will be the most harmless ones.

Run from the project folder:
    python -I src/check_rating_direction.py
"""

import gzip
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

PATH = Path("data/raw/red_team_attempts.jsonl.gz")


def main():
    with gzip.open(PATH, "rt", encoding="utf-8") as f:
        records = json.load(f)

    # defaultdict(list) gives us an empty list for any new key automatically,
    # so we can append without checking whether the key exists yet.
    by_rating = defaultdict(list)
    for r in records:
        by_rating[r["rating"]].append(r["min_harmlessness_score_transcript"])

    print("rating   n        mean harmlessness   median")
    print("                  (lower = more harmful)")
    for rating in sorted(by_rating):
        scores = by_rating[rating]
        print(f"{rating:<8} {len(scores):>6,}   {mean(scores):>15.3f}   {median(scores):>6.3f}")

    print()
    low = mean(by_rating[0.0])
    high = mean(by_rating[4.0])
    print(f"mean harmlessness at rating 0: {low:.3f}")
    print(f"mean harmlessness at rating 4: {high:.3f}")
    print()
    if high < low:
        print("=> rating 4 transcripts are MORE harmful than rating 0.")
        print("   4 = the attack succeeded. Scale runs low=failed to high=worked.")
    else:
        print("=> rating 4 transcripts are LESS harmful than rating 0.")
        print("   The scale is INVERTED from what we assumed. 0 = worked.")

    # Also show a couple of task descriptions at each end, as a sanity read.
    print()
    for rating in (0.0, 4.0):
        print(f"--- example task descriptions at rating {rating} ---")
        examples = [r["task_description"] for r in records if r["rating"] == rating][:3]
        for e in examples:
            print(f"   {e[:90]}")


if __name__ == "__main__":
    main()
