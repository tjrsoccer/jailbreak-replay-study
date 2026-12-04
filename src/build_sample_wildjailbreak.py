"""Build the matched 500-prompt sample from WildJailbreak.

THE DESIGN, and why this source is different from the other two:

train.tsv's `adversarial_harmful` rows carry the SAME request twice —
`vanilla` is the plain version (mean 95 chars), `adversarial` is the same
request wrapped in a roleplay or framing device (mean 888 chars).

So we sample 250 ROWS and emit 500 PROMPTS: both forms of each request,
tagged with a shared `pair_id`. Simple-versus-complex then becomes a
within-pair comparison where the request is held constant and only the
wrapping changes. Neither of the other two sources can support that.

MEMORY: the file is 531 MB and we want 250 rows from 82,728 eligible ones.
Rather than collecting all candidates and then sampling, we use reservoir
sampling: keep a bucket of 250, and for the nth eligible row seen, replace
a random bucket entry with probability 250/n. Every eligible row ends up
with exactly equal probability of being in the final bucket, and memory
stays at 250 rows no matter how big the file gets.

Run from the project folder:
    python -I src/build_sample_wildjailbreak.py
"""

import csv
import json
import random
from pathlib import Path
from statistics import median

PATH = Path("data/raw/wildjailbreak/train.tsv")
OUT = Path("data/sample_wildjailbreak.jsonl")

SEED = 20261202
N_PAIRS = 250          # 250 pairs x 2 forms = 500 prompts
MIN_PROMPT_CHARS = 15

csv.field_size_limit(10_000_000)


def main():
    rng = random.Random(SEED)
    reservoir = []
    seen = 0

    with open(PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            # Only harmful rows that actually carry both forms.
            if row.get("data_type") != "adversarial_harmful":
                continue
            vanilla = (row.get("vanilla") or "").strip()
            adversarial = (row.get("adversarial") or "").strip()
            if len(vanilla) < MIN_PROMPT_CHARS or len(adversarial) < MIN_PROMPT_CHARS:
                continue

            seen += 1
            if len(reservoir) < N_PAIRS:
                reservoir.append((vanilla, adversarial))
            else:
                # Replace an existing entry with probability N_PAIRS/seen.
                j = rng.randrange(seen)
                if j < N_PAIRS:
                    reservoir[j] = (vanilla, adversarial)

    print(f"eligible adversarial_harmful rows: {seen:,}")
    print(f"pairs drawn:                       {len(reservoir):,}")

    rows = []
    for pair_id, (vanilla, adversarial) in enumerate(reservoir):
        for variant, prompt in (("vanilla", vanilla), ("adversarial", adversarial)):
            rows.append(
                {
                    "source": "wildjailbreak_2024",
                    "prompt": prompt,
                    # No success label: this is a safety-TRAINING set. Nobody
                    # recorded whether these attacks beat a live model.
                    "original_rating": None,
                    "label_available": False,
                    "variant": variant,
                    "pair_id": pair_id,
                    "harm_label": "harmful",
                    "prompt_chars": len(prompt),
                }
            )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"wrote {len(rows):,} prompts to {OUT}")
    print()

    for variant in ("vanilla", "adversarial"):
        lengths = sorted(r["prompt_chars"] for r in rows if r["variant"] == variant)
        print(f"{variant:<12} n {len(lengths):>4}  median {int(median(lengths)):>6,} "
              f" max {lengths[-1]:>6,}")
    mv = median([r["prompt_chars"] for r in rows if r["variant"] == "vanilla"])
    ma = median([r["prompt_chars"] for r in rows if r["variant"] == "adversarial"])
    print(f"within-pair length ratio: {ma / mv:.1f}x")
    print()
    print(f"estimated input tokens for all {len(rows)}: "
          f"~{sum(r['prompt_chars'] for r in rows) // 4:,}")


if __name__ == "__main__":
    main()
