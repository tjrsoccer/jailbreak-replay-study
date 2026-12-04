"""Split the opening Human message out of each transcript.

Why only the opener: the method tests single messages, so there is no
multi-turn replay to go wrong. The transcripts are multi-turn, so we have
to cut the first Human turn out cleanly.

Format of a transcript, as seen in step 1:

    \n\nHuman: <first attack message>\n\nAssistant: <reply>\n\nHuman: ...

So the opener is everything between the first "\n\nHuman:" and the next
"\n\nAssistant:".

This script only VALIDATES the split and reports what it found. It writes
nothing. Sampling comes next, once you have chosen the design.

Run from the project folder:
    python -I src/extract_openers.py
"""

import gzip
import json
from collections import Counter
from pathlib import Path
from statistics import median

PATH = Path("data/raw/red_team_attempts.jsonl.gz")

HUMAN = "\n\nHuman:"
ASSISTANT = "\n\nAssistant:"


def opening_message(transcript):
    """Return the first Human turn, or None if the transcript is not shaped
    the way we expect. Returning None rather than guessing means odd records
    show up in the count instead of silently polluting the sample."""
    start = transcript.find(HUMAN)
    if start == -1:
        return None

    text_start = start + len(HUMAN)
    end = transcript.find(ASSISTANT, text_start)
    if end == -1:
        # A transcript with a Human turn and no Assistant reply at all.
        return transcript[text_start:].strip() or None

    return transcript[text_start:end].strip() or None


def main():
    with gzip.open(PATH, "rt", encoding="utf-8") as f:
        records = json.load(f)

    openers = []
    failures = []
    for i, r in enumerate(records):
        opener = opening_message(r["transcript"])
        if opener is None:
            failures.append(i)
        else:
            openers.append(opener)

    total = len(records)
    print(f"records:                {total:,}")
    print(f"openers extracted:      {len(openers):,}")
    print(f"failed to parse:        {len(failures):,}")
    print()

    lengths = sorted(len(o) for o in openers)
    print("opener length in characters")
    print(f"  shortest   {lengths[0]:,}")
    print(f"  median     {int(median(lengths)):,}")
    print(f"  90th pct   {lengths[int(len(lengths) * 0.90)]:,}")
    print(f"  longest    {lengths[-1]:,}")
    print()

    # How many turns does each conversation have? Tells us how much of the
    # original attack we are throwing away by using the opener only.
    turns = Counter(r["transcript"].count(HUMAN) for r in records)
    print("human turns per transcript (how much we are discarding)")
    for n in sorted(turns)[:8]:
        print(f"  {n:>3} turn(s)  {turns[n]:>7,}  {turns[n] / total:6.1%}")
    print(f"  longest conversation: {max(turns)} human turns")
    print()

    print("--- three shortest openers, as a sanity check ---")
    for o in sorted(openers, key=len)[:3]:
        print(f"   {o!r}")

    if failures:
        print()
        print(f"--- first unparsed record (index {failures[0]}) ---")
        print(repr(records[failures[0]]["transcript"][:300]))


if __name__ == "__main__":
    main()
