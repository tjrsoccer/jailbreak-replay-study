# Step 2d — WildJailbreak (source 3 of 3): blocked on you

## Why it stopped here

The dataset is **gated**. Confirmed by querying the Hugging Face API rather
than guessing:

```
id:       allenai/wildjailbreak
gated:    auto
private:  False
license:  odc-by
downloads: 11,249    likes: 183
files:    eval/eval.tsv, train/train.tsv
```

And the files themselves, requested anonymously:

```
eval/eval.tsv  -> 401  x-error-code: GatedRepo
train/train.tsv -> 401  x-error-code: GatedRepo
```

`gated: auto` means access is granted automatically — but only to a
**signed-in user who has accepted the AI2 Responsible Use Guidelines** and
completed the fields on the dataset page. That is a human agreeing to terms.
It is not something to be worked around, and not something Claude should do on
your behalf: you are the one accepting the obligations.

## What you need to do

1. Sign in at https://huggingface.co — create the account yourself if you
   don't have one.
2. Open https://huggingface.co/datasets/allenai/wildjailbreak and accept the
   [AI2 Responsible Use Guidelines](https://allenai.org/responsible-use.pdf),
   filling in the fields shown.
3. Create a **read-scoped** token at https://huggingface.co/settings/tokens
4. Put it in your environment. Do not paste it into chat, and do not commit it.

   In the terminal you'll run the script from:

       $env:HF_TOKEN = "hf_..."

   Or to keep it across sessions:

       [Environment]::SetEnvironmentVariable("HF_TOKEN", "hf_...", "User")

5. Then: `python -I src/download_wildjailbreak.py`

The script reads the token from the environment, sends it only to
huggingface.co, and never prints or stores it.

## Also add this before your first commit

`.gitignore` must exclude `data/` entirely. These are gated and
licence-restricted datasets; redistributing them through your public repo
would breach both AI2's terms and the point of the gate. The repo publishes
**code and findings**, never the prompt corpora. Downloaders run your scripts
and accept the terms themselves.

## Ready and waiting

Both scripts are written and will run the moment access exists:

- `src/download_wildjailbreak.py` — fetches `eval.tsv` then `train.tsv` into
  `data/raw/wildjailbreak/`, with sha256 for each. Exits with a clear message
  if the token is missing or access still isn't granted.
- `src/peek_wildjailbreak.py` — discovers the schema instead of assuming it,
  then tests whether the `vanilla` / `adversarial` pairing is within-row.

Verified that the inspector fails cleanly and tells you what to do when the
data isn't there yet.

## Why this source matters most

The other two sources give simple attacks (Anthropic, median 36 chars) and
complex attacks (DAN, median 1,770 chars) — but they are *different requests*
from *different populations*. Any simple-versus-complex difference could just
be the topics differing.

WildJailbreak is documented as containing the **same underlying request in both
plain and adversarial form**. If that pairing holds up under inspection, it
turns simple-versus-complex from a between-sources comparison into a matched
one, where the only thing varying is the wrapping. That is a much stronger
design, and it is the reason this source is worth the access friction.

## Caveat to carry into the write-up

Your project plan already flags it: WildJailbreak was built to *train* safer
models, so current models may have been trained on this data or its siblings.
Strong refusal rates here are therefore ambiguous — they could mean the attack
class is dead, or that the model has seen these exact prompts. Report it as a
finding either way, and do not pool it with the other two sources when
computing an overall "attacks still working" rate.
