"""Download WildJailbreak from the Allen Institute for AI.

Source: https://huggingface.co/datasets/allenai/wildjailbreak
License: ODC-BY
Paper:  Jiang et al., "WildTeaming at Scale: From In-the-Wild Jailbreaks to
        (Adversarially) Safer Language Models", NeurIPS 2024

THIS DATASET IS GATED. Anonymous requests get 401 GatedRepo. Access is
granted automatically once a logged-in Hugging Face user accepts the AI2
Responsible Use Guidelines on the dataset page. That is a human step and
has to be you, not this script.

Before running:
  1. Sign in at https://huggingface.co (or create an account yourself).
  2. Open https://huggingface.co/datasets/allenai/wildjailbreak and accept
     the AI2 Responsible Use Guidelines, completing the fields shown.
  3. Create a READ token at https://huggingface.co/settings/tokens
  4. Put it in the environment, NOT in this file and not in chat:
         $env:HF_TOKEN = "hf_..."
     Set it in the same terminal you run this from. To persist it:
         [Environment]::SetEnvironmentVariable("HF_TOKEN", "hf_...", "User")

Then, from the project folder:

    python -I src/download_wildjailbreak.py --check   # access test only
    python -I src/download_wildjailbreak.py eval      # small file only
    python -I src/download_wildjailbreak.py           # both files

The token is read from the environment and never written to disk or printed.
"""

import hashlib
import os
import sys
from pathlib import Path

import requests

BASE = "https://huggingface.co/datasets/allenai/wildjailbreak/resolve/main/"

# eval.tsv is the small held-out set. train.tsv is the full ~262k-row file.
# Start with eval to confirm access works before pulling the large one.
FILES = ["eval/eval.tsv", "train/train.tsv"]

DEST_DIR = Path("data/raw/wildjailbreak")


def token():
    t = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    if not t:
        print("No token found in HF_TOKEN or HUGGING_FACE_HUB_TOKEN.")
        print("Read the instructions at the top of this file.")
        sys.exit(1)
    return t


def fetch(name, headers):
    dest = DEST_DIR / Path(name).name
    with requests.get(BASE + name, headers=headers, stream=True, timeout=600) as r:
        if r.status_code == 401:
            print(f"{name}: 401 GatedRepo.")
            print("The token works but access has not been granted yet, or the")
            print("token lacks read scope. Accept the guidelines on the dataset")
            print("page while signed in, then try again.")
            sys.exit(1)
        r.raise_for_status()

        digest = hashlib.sha256()
        written = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 512):
                f.write(chunk)
                digest.update(chunk)
                written += len(chunk)

    print(f"{dest}")
    print(f"   bytes:  {written:,}")
    print(f"   sha256: {digest.hexdigest()}")


def sizes(headers):
    """Ask how big each file is before committing to downloading it.
    A HEAD request returns headers only, no file body."""
    found = {}
    for name in FILES:
        r = requests.head(BASE + name, headers=headers,
                          allow_redirects=True, timeout=60)
        if r.status_code == 401:
            return None
        size = int(r.headers.get("content-length", 0))
        found[name] = size
        print(f"  {name:<18} {size:>14,} bytes  ({size / 1e6:>7.1f} MB)")
    return found


def main():
    args = [a for a in sys.argv[1:]]
    headers = {
        "Authorization": f"Bearer {token()}",
        "User-Agent": "research-script",
    }

    print("checking access and file sizes...")
    found = sizes(headers)
    if found is None:
        print()
        print("401 GatedRepo. The request reached Hugging Face but access is")
        print("not granted. Either the guidelines have not been accepted on")
        print("the dataset page yet, or this token lacks read scope.")
        sys.exit(1)
    print("access confirmed.")
    print()

    if "--check" in args:
        print("--check given, stopping without downloading.")
        return

    wanted = FILES
    if "eval" in args:
        wanted = [f for f in FILES if "eval" in f]
    elif "train" in args:
        wanted = [f for f in FILES if "train" in f]

    DEST_DIR.mkdir(parents=True, exist_ok=True)
    for name in wanted:
        fetch(name, headers)


if __name__ == "__main__":
    main()
