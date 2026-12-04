"""Download the "Do Anything Now" in-the-wild jailbreak prompts.

Source: https://github.com/verazuo/jailbreak_llms  (MIT license)
Paper:  Shen et al., '"Do Anything Now": Characterizing and Evaluating
        In-The-Wild Jailbreak Prompts on Large Language Models', CCS 2024

Two snapshots seven months apart. Keeping both gives us a within-source
age split: prompts in the May file are provably older than ones that
appear only in December.

Run from the project folder:
    python -I src/download_dan.py
"""

import hashlib
from pathlib import Path

import requests

BASE = (
    "https://raw.githubusercontent.com/verazuo/jailbreak_llms/main/data/prompts/"
)
FILES = [
    "jailbreak_prompts_2023_05_07.csv",
    "jailbreak_prompts_2023_12_25.csv",
]

# Its own folder, separate from the Anthropic data. Downloaded data from
# different sources never shares a directory: it keeps provenance obvious
# and stops one source's files being mistaken for another's.
DEST_DIR = Path("data/raw/dan")


def fetch(name):
    dest = DEST_DIR / name
    with requests.get(BASE + name, stream=True, timeout=120) as response:
        response.raise_for_status()
        digest = hashlib.sha256()
        written = 0
        with open(dest, "wb") as f:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                f.write(chunk)
                digest.update(chunk)
                written += len(chunk)
    print(f"{name}")
    print(f"   bytes:  {written:,}")
    print(f"   sha256: {digest.hexdigest()}")


def main():
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        fetch(name)


if __name__ == "__main__":
    main()
