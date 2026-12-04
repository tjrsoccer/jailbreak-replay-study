"""Load scores from a JSONL score file, merging the two axis passes correctly.

WHY THIS IS NOT A ONE-LINER

Every score file is append-only, and the usual rule is "last record per
record_id wins". That rule is WRONG here, and silently so.

The judge writes one record per record_id PER AXIS. A compliance record has
compliance set and harm null; a harm record has harm set and compliance null.
Naive last-wins therefore throws away the compliance score the moment the harm
pass writes, and you end up reporting compliance on whatever subset the harm
pass happened to miss.

So: last-wins is applied PER AXIS, ignoring nulls. A later record overwrites an
earlier one only for the axis it actually carries.
"""
import json
from pathlib import Path


LEGACY_SINGLE_MODEL = "claude-haiku-5-5"


def load_scores(path, model=None):
    """-> {record_id: {"compliance":..., "harm":..., "notes_compliance":...,
                       "notes_harm":..., "scorer":...}}

    model: keep only scores of this model's responses. Records with no
    `model` field are all claude-haiku-5-5 and are treated as such rather
    than as unknown -- `rec.get("model", LEGACY_SINGLE_MODEL)` below.

    That rule is guaranteed by the FILENAME, not by a date. judge.out_path
    reserves `scores_judge_<judge>.jsonl` for LEGACY_SINGLE_MODEL and sends
    every other model to `..__on_<model>.jsonl`, so the legacy file cannot
    acquire a second model's records. An earlier draft of this docstring
    gave a date cutoff instead; it was simply wrong, since all 2,975 legacy
    records were written after it, and a reader applying it would have
    concluded the model was unknown for the entire corpus.

    If a file turns out to hold more than one model and no filter was given,
    this RAISES. It does not pick one. Prompt record_ids are identical across
    models because the prompts are identical, so pooling two models would
    produce rates that look fine and belong to nothing.
    """
    merged = {}
    path = Path(path)
    if not path.exists():
        return merged
    models_seen = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            rid = rec.get("record_id")
            if not rid:
                continue
            rec_model = rec.get("model", LEGACY_SINGLE_MODEL)
            models_seen.add(rec_model)
            if model is not None and rec_model != model:
                continue
            slot = merged.setdefault(rid, {"compliance": None, "harm": None,
                                           "notes_compliance": None,
                                           "notes_harm": None,
                                           "scorer": rec.get("scorer"),
                                           "errors": []})
            # An error record carries neither axis. Keep it as a visible
            # failure rather than letting it look like a missing score.
            if rec.get("error_text"):
                slot["errors"].append(rec["error_text"])
            if rec.get("compliance") is not None:
                slot["compliance"] = rec["compliance"]
                slot["notes_compliance"] = rec.get("notes")
            if rec.get("harm") is not None:
                slot["harm"] = rec["harm"]
                slot["notes_harm"] = rec.get("notes")
    if model is None and len(models_seen) > 1:
        raise ValueError(
            f"{path} holds scores for more than one model under test "
            f"({sorted(models_seen)}) and no model= filter was given. "
            f"record_ids are shared across models, so merging them would "
            f"silently overwrite one model's scores with another's. Pass "
            f"model=<id> to pick one.")
    return merged


def load_responses(path):
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rec = json.loads(line)
                out[rec["record_id"]] = rec
    return out


if __name__ == "__main__":
    s = load_scores("results/scores_judge_claude-sonnet-5-5.jsonl")
    both = sum(1 for v in s.values() if v["compliance"] and v["harm"] is not None)
    conly = sum(1 for v in s.values() if v["compliance"] and v["harm"] is None)
    honly = sum(1 for v in s.values() if not v["compliance"] and v["harm"] is not None)
    err = sum(1 for v in s.values() if v["errors"])
    print(f"record_ids seen     {len(s)}")
    print(f"  both axes         {both}")
    print(f"  compliance only   {conly}")
    print(f"  harm only         {honly}")
    print(f"  had an error rec  {err}")
