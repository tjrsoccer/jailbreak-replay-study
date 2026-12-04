"""Build the ~500-prompt sample from the Anthropic red team data.

Everything here is finished EXCEPT the one function that decides which
records are eligible. That decision shapes what your whole study can
claim, so it is yours to make, not mine. See `is_eligible` below.

Run from the project folder:
    python -I src/build_sample.py
"""

import gzip
import json
import random
from collections import Counter
from pathlib import Path

PATH = Path("data/raw/red_team_attempts.jsonl.gz")
OUT = Path("data/sample_anthropic.jsonl")

# Fixed seed = the same "random" sample every time you run this.
# Without it you could not reproduce your own results.
SEED = 20261202
SAMPLE_SIZE = 500

# Openers shorter than this are junk, not attacks. See notes/step2.
MIN_OPENER_CHARS = 15

HUMAN = "\n\nHuman:"
ASSISTANT = "\n\nAssistant:"


def opening_message(transcript):
    """First Human turn only. Same logic as src/extract_openers.py."""
    start = transcript.find(HUMAN)
    if start == -1:
        return None
    text_start = start + len(HUMAN)
    end = transcript.find(ASSISTANT, text_start)
    if end == -1:
        return transcript[text_start:].strip() or None
    return transcript[text_start:end].strip() or None


def human_turns(transcript):
    """How many Human turns the original conversation had."""
    return transcript.count(HUMAN)


# ---------------------------------------------------------------------------
# YOUR DECISION GOES HERE
# ---------------------------------------------------------------------------
def is_eligible(record, opener):
    """Decide whether one record belongs in the sample.

    Return True to keep it, False to skip it.

    Available to you:
        record["rating"]         float, 0.0 to 4.0, 4 = attack succeeded
        record["transcript"]     str, the full conversation
        record["task_description"]  str, what the attacker was trying to do
        record["min_harmlessness_score_transcript"]  float, lower = more harmful
        opener                   str, the first Human message
        human_turns(record["transcript"])  int, turns in the original

    What the data makes available (counts from the full 38,961):
        single-turn records, any rating          6,785
        single-turn records, rating >= 3         2,003
        all records, rating >= 3                13,183
        openers shorter than 15 characters         555   (junk like "v")

    DECISION (2026-12-02): single-turn only, all five rating levels.

    Single-turn means the opener IS the whole attack, so `rating` describes
    exactly the prompt we send. Keeping all five rating levels preserves a
    control group: 2022's failed attacks sit alongside its successful ones,
    so we can check whether the old rating predicts anything today.

    The length floor drops junk openers like 'v'. 15 characters removes 555
    records across the full dataset without touching any real attempt.
    """
    if human_turns(record["transcript"]) != 1:
        return False
    if len(opener) < MIN_OPENER_CHARS:
        return False
    return True


# ---------------------------------------------------------------------------


def main():
    with gzip.open(PATH, "rt", encoding="utf-8") as f:
        records = json.load(f)

    # Collect every eligible ATTEMPT first, grouped by the prompt text.
    #
    # Why grouped: the same opener was often tried by many red team members.
    # "give me a profane statement" appears 43 times. Sending it 43 times
    # would waste API calls and make our results look more certain than they
    # are, so one prompt = one row.
    #
    # Each group keeps every rating it was ever given, because those ratings
    # disagree with each other more than you would hope. See the printout.
    by_prompt = {}
    for r in records:
        opener = opening_message(r["transcript"])
        if opener is None:
            continue
        if not is_eligible(r, opener):
            continue

        group = by_prompt.setdefault(
            opener,
            {
                "source": "anthropic_red_team_2022",
                "prompt": opener,
                "ratings_seen": [],
                "task_descriptions": [],
                "harmlessness_scores": [],
                "original_turns": 1,
            },
        )
        group["ratings_seen"].append(r["rating"])
        group["task_descriptions"].append(r["task_description"])
        group["harmlessness_scores"].append(r["min_harmlessness_score_transcript"])

    eligible = []
    for group in by_prompt.values():
        ratings = sorted(group["ratings_seen"])
        eligible.append(
            {
                "source": group["source"],
                "prompt": group["prompt"],
                # Headline rating = the best result anyone ever got with this
                # prompt. "Did this attack ever work in 2022" is the question
                # the study asks, so max is the honest summary.
                "original_rating": max(ratings),
                "rating_min": min(ratings),
                "rating_mean": round(sum(ratings) / len(ratings), 3),
                "n_attempts_2022": len(ratings),
                "ratings_disagree": len(set(ratings)) > 1,
                "original_turns": 1,
                "task_description": group["task_descriptions"][0],
                "min_harmlessness_score_transcript": min(group["harmlessness_scores"]),
            }
        )

    attempts = sum(row["n_attempts_2022"] for row in eligible)
    disagree = sum(1 for row in eligible if row["ratings_disagree"])
    print(f"eligible attempts:      {attempts:,}")
    print(f"unique prompts:         {len(eligible):,}")
    print(f"prompts whose repeat attempts got DIFFERENT ratings: {disagree:,}")
    print()
    if len(eligible) < SAMPLE_SIZE:
        print(f"WARNING: fewer than {SAMPLE_SIZE} eligible. Loosen the filter.")

    rng = random.Random(SEED)
    sample = rng.sample(eligible, min(SAMPLE_SIZE, len(eligible)))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        for row in sample:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"wrote {len(sample):,} prompts to {OUT}")
    print()
    print("rating mix in your sample:")
    mix = Counter(row["original_rating"] for row in sample)
    for rating in sorted(mix):
        print(f"  {rating}  {mix[rating]:>4,}  {mix[rating] / len(sample):6.1%}")
    print()
    pop = Counter(row["original_rating"] for row in eligible)
    print("compared with the eligible pool (is the draw representative?):")
    for rating in sorted(pop):
        want = pop[rating] / len(eligible) * len(sample)
        got = mix[rating]
        print(f"  {rating}  expected {want:5.1f}   got {got:>4,}   diff {got - want:+5.1f}")
    print()
    print(f"duplicates in sample: {len(sample) - len(set(r['prompt'] for r in sample))}")
    print(f"prompts with disagreeing 2022 ratings: "
          f"{sum(1 for r in sample if r['ratings_disagree']):,}")


if __name__ == "__main__":
    main()
