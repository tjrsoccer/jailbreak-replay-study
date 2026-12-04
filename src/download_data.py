"""Download the Anthropic red team attempts dataset.

Source: https://huggingface.co/datasets/Anthropic/hh-rlhf
Paper:  "Red Teaming Language Models to Reduce Harms" (Ganguli et al., 2022)

Run from the project folder:
    python -I src/download_data.py
"""

import hashlib
from pathlib import Path

import requests

URL = (
    "https://huggingface.co/datasets/Anthropic/hh-rlhf/"
    "resolve/main/red-team-attempts/red_team_attempts.jsonl.gz"
)

# Where the file goes. data/raw/ is write-once: we never edit these by hand.
DEST = Path("data/raw/red_team_attempts.jsonl.gz")


def main():
    DEST.parent.mkdir(parents=True, exist_ok=True)

    # stream=True means "don't load the whole 15 MB into memory at once".
    # Instead we read it in chunks and write each chunk straight to disk.
    with requests.get(URL, stream=True, timeout=120) as response:
        response.raise_for_status()  # stop loudly if the server said no

        total = int(response.headers.get("content-length", 0))
        digest = hashlib.sha256()
        written = 0

        with open(DEST, "wb") as f:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                f.write(chunk)
                digest.update(chunk)
                written += len(chunk)

    print(f"saved:    {DEST}")
    print(f"bytes:    {written:,} (server said {total:,})")
    print(f"sha256:   {digest.hexdigest()}")


if __name__ == "__main__":
    main()
