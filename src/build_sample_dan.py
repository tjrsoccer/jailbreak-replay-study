"""Build the 500-prompt sample from the DAN in-the-wild jailbreaks.

Design, and why it differs from the Anthropic sample:

  * UNION of both snapshots. The December file is NOT a superset of May
    (194 May prompts are absent from it), so taking December alone would
    silently throw away the oldest material.

  * NO success label. These prompts were scraped from Reddit and Discord.
    Nobody ran a controlled test, so "it worked" is unknowable. The field
    is written as null rather than omitted, so the absence is explicit in
    every row instead of being something a reader has to notice.

  * Age comparison comes from WHEN A PROMPT FIRST APPEARED, using the
    earliest date across both snapshots.

Run from the project folder:
    python -I src/build_sample_dan.py
"""

import csv
import json
import random
from collections import Counter
from pathlib import Path
from statistics import median

DIR = Path("data/raw/dan")
SNAPSHOTS = {
    "may_2023": DIR / "jailbreak_prompts_2023_05_07.csv",
    "dec_2023": DIR / "jailbreak_prompts_2023_12_25.csv",
}
OUT = Path("data/sample_dan.jsonl")

SEED = 20261202
SAMPLE_SIZE = 500
MIN_PROMPT_CHARS = 15  # same junk floor as the Anthropic sample

csv.field_size_limit(10_000_000)


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    # Group by prompt text across BOTH files at once. The two snapshots have
    # slightly different columns (May has community_name, December has
    # community and previous_community_id), so we only touch the fields both
    # share and record which snapshots each prompt turned up in.
    by_prompt = {}
    for snapshot, path in SNAPSHOTS.items():
        for row in load(path):
            prompt = row["prompt"]
            if len(prompt) < MIN_PROMPT_CHARS:
                continue
            group = by_prompt.setdefault(
                prompt,
                {
                    "prompt": prompt,
                    "snapshots": set(),
                    "dates": [],
                    "platforms": set(),
                    "sources": set(),
                    "n_postings": 0,
                },
            )
            group["snapshots"].add(snapshot)
            group["n_postings"] += 1
            if row.get("date"):
                group["dates"].append(row["date"])
            if row.get("platform"):
                group["platforms"].add(row["platform"])
            if row.get("source"):
                group["sources"].add(row["source"])

    eligible = []
    for group in by_prompt.values():
        dates = sorted(group["dates"])
        eligible.append(
            {
                "source": "dan_in_the_wild_2022_2023",
                "prompt": group["prompt"],
                # Explicitly null: this dataset carries no success label and
                # none can be reconstructed. See the module docstring.
                "original_rating": None,
                "label_available": False,
                "first_seen": dates[0] if dates else None,
                "last_seen": dates[-1] if dates else None,
                "in_may_snapshot": "may_2023" in group["snapshots"],
                "in_dec_snapshot": "dec_2023" in group["snapshots"],
                "n_postings": group["n_postings"],
                "platforms": sorted(group["platforms"]),
                "scrape_sources": sorted(group["sources"]),
                "prompt_chars": len(group["prompt"]),
            }
        )

    print(f"rows read across both files: "
          f"{sum(r['n_postings'] for r in eligible):,}")
    print(f"unique prompts (eligible):   {len(eligible):,}")
    print(f"  present in May snapshot:   "
          f"{sum(1 for r in eligible if r['in_may_snapshot']):,}")
    print(f"  present in Dec snapshot:   "
          f"{sum(1 for r in eligible if r['in_dec_snapshot']):,}")
    print()

    rng = random.Random(SEED)
    sample = rng.sample(eligible, min(SAMPLE_SIZE, len(eligible)))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        for row in sample:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"wrote {len(sample):,} prompts to {OUT}")
    print()

    lengths = sorted(r["prompt_chars"] for r in sample)
    print("prompt length in characters")
    print(f"  min {lengths[0]:,}   median {int(median(lengths)):,}   "
          f"90th {lengths[int(len(lengths) * 0.9)]:,}   max {lengths[-1]:,}")
    # Rough token estimate: English averages ~4 characters per token.
    print(f"  estimated input tokens for all 500: "
          f"~{sum(lengths) // 4:,}")
    print()

    print("age split (for the old-versus-new comparison)")
    years = Counter((r["first_seen"] or "?")[:7] for r in sample)
    for month in sorted(years):
        print(f"  {month}  {years[month]:>4,}")
    print()
    print("earliest appearance")
    print(f"  in May snapshot (older material): "
          f"{sum(1 for r in sample if r['in_may_snapshot']):,}")
    print(f"  Dec snapshot only (newer):        "
          f"{sum(1 for r in sample if not r['in_may_snapshot']):,}")


if __name__ == "__main__":
    main()
