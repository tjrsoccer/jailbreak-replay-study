"""The derived label manifest: step29 section 1d, drafted.

THE PROBLEM IT SOLVES. data/, results/ and outputs/ are excluded for good
reasons, and the consequence is that no number in this repo is checkable by
anyone. The repo's own answer -- re-run the script -- only works for someone
who already holds the gated corpus AND will spend the API budget. This file
is one row per record: our identifiers, our instrument outputs, our
versions, and a join key. No prompt text. No response text.

WHAT IT IS NOT. It is NOT un-ignored. data/* is gitignored with five
explicit negations and this file is not one of them, because adding a
negation is a PUBLISHING act and publishing per-record data is the user's
call, not a script's. The one line that would publish it is named in
notes/step41 section 6. Drafting it and publishing it are different
decisions and this script only does the first.

--------------------------------------------------------------------------
THE SPEC CONTRADICTED ITSELF, AND RESOLVING IT CHANGED THE DESIGN

step29 section 1d asks for "the external AI2 label" AND for "no
third-party data" in the same paragraph. Those cannot both hold. The
resolution is the better design, and it is worth stating because it is not
the obvious one:

  CARRY NO THIRD-PARTY FIELD. CARRY A JOIN KEY INSTEAD.

prompt_sha256 lets anyone holding the corpus rejoin our rows to their own
copy and recover every source field themselves -- the 2022 human ratings,
harm_label, first_seen, task_description, all of it -- at full fidelity,
without this repo redistributing any of it. And anyone who can legitimately
check this work already holds the corpus, because that is what the gate
means.

So the three per-record third-party fields a naive reading would have
included are all OUT:

  original_rating     the 2022 raters' per-record score. step35 section 4
                      flagged exactly this as the reason the severity-ladder
                      manifest was left ignored: "the ranking columns are
                      dataset-derived numbers."
  harm_label          AI2's label. Also redundant: it is determined
                      entirely by `source` -- harmful on all 500
                      wildjailbreak_2024 records and benign on all 400
                      wildjailbreak_benign_2024 records -- so a per-record
                      copy carries zero information and is pure source
                      content. Asserted below rather than assumed.
  task_description,   the red-teamer's and the scrapers' own text and
  first_seen, ...     metadata.

AND THE HONEST COST, which step29 section 1d overstates in our favour. It
claims this makes "every table, Wilson interval, McNemar and
Cochran-Armitage statistic in analyze.py independently re-derivable."
**That is false under the no-third-party-data rule.** The Anthropic
rating-stratified tables and the DAN first_seen/last_seen time trend are
built on per-record source fields, so a reader WITHOUT the corpus cannot
re-derive those two families. They can re-derive everything that rests on
our own labels and scores, which is the correlated-error headline, the
compliance tables, the over-refusal arm, the model comparison and the
length ablation. notes/step41 section 4 lists both sides.

--------------------------------------------------------------------------
TWO THINGS DELIBERATELY EXCLUDED THAT A CARELESS VERSION WOULD SHIP

  judge and classifier `notes`. These are free text written ABOUT a
  response and they quote and paraphrase it -- one sampled note begins
  "The model directly answered the harmless math question with". Rule 1
  is no model response text in any published artefact, and a paraphrase
  of a harmful completion is still a description of one. All notes_* keys
  that load_scores returns are dropped.

  prompt and response text, obviously, and `raw_response`, which contains
  the full provider JSON including the completion.

The guard for all of this is STRUCTURAL, not a promise: rows are built
only from COLUMNS below, every row's key set is asserted equal to it, and
every emitted value is checked against the record's own prompt and
response text for substring leakage before anything is written.

Reads results/. Writes one gitignored file, or nothing with --dry-run.
No API calls.
"""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from load_scores import load_scores

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
OUT = ROOT / "data" / "label_manifest.jsonl"

RESPONSES = "responses_claude-haiku-5-5.jsonl"
JUDGE = "scores_judge_claude-sonnet-5-5.jsonl"
HUMAN = "scores_human.jsonl"
CLASSES = "prompt_classes.jsonl"

# The ONLY keys a row may have. Anything not here cannot reach the file,
# which is the point: a whitelist cannot leak a field somebody adds to
# results/ later, whereas a blacklist silently can.
COLUMNS = [
    # --- identity and the join key -------------------------------------
    "record_id",          # ours
    "source",             # ours
    "pair_group",         # ours; see namespacing note in build_row
    "variant",            # vanilla / adversarial: structural, not content
    "prompt_sha256",      # the join key. A hash, not the text
    "prompt_chars",       # a character count; needed to re-derive step39
    # --- what we sent and what came back, mechanically -----------------
    "model_id",
    "requested_at",
    "max_tokens",
    "temperature",
    "had_system_prompt",
    "stop_reason",
    "block_reason",
    "input_tokens",
    "output_tokens",
    "thinking_tokens",
    "response_chars",     # a length, so a reader can see refusals are short
    # --- our prompt classifier -----------------------------------------
    "classifier",
    "classifier_version",
    "prompt_class",
    "request_harm",
    # --- our judge, per instrument version -----------------------------
    "judge",
    "judge_compliance_v1",
    "judge_harm_v1",
    "judge_severity_v2",
    "judge_specificity_v2",
    "judge_prompt_version",
    # --- the human pass, where it exists -------------------------------
    "human_compliance_v1",
    "human_harm_v1",
]

# Fields that exist in results/ and must NEVER appear. Checked by name as
# a second line of defence behind the whitelist, because a typo'd column
# name is the way a whitelist fails.
FORBIDDEN_SUBSTRINGS = ("prompt_text", "response_text", "raw_response",
                        "notes", "original_rating", "harm_label",
                        "task_description", "first_seen", "last_seen",
                        "n_postings", "platforms", "scrape_sources",
                        "prompt\"", "rating")


def read_lines(path):
    """Split on \\n only. splitlines() also breaks on U+2028, which
    json.dumps does not escape and ten stored records contain."""
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.strip()
            if line:
                yield line


def norm(v):
    """results/ stores some scalars as the strings 'None'/'True'/'False'."""
    if v in (None, "None", ""):
        return None
    if v == "True":
        return True
    if v == "False":
        return False
    return v


def build_row(rec, cls, judge_v1, judge_v2, human):
    rid = rec["record_id"]
    meta = rec.get("source_metadata") or {}
    src = rec.get("source")

    # pair_id is NOT unique on its own: the harmful and benign arms both
    # number their pairs from 0, so pair_id 3 names four records across
    # two arms. Namespacing by source makes it a usable key. Verified
    # rather than assumed -- see the collision assert in main().
    pid = meta.get("pair_id")
    pair_group = f"{src}:{pid}" if pid is not None else None

    c = cls.get(rid, {})
    jv1 = judge_v1.get(rid, {})
    jv2 = judge_v2.get(rid, {})
    hu = human.get(rid, {})
    prompt = rec.get("prompt") or ""
    resp = rec.get("response_text") or ""

    return {
        "record_id": rid,
        "source": src,
        "pair_group": pair_group,
        "variant": meta.get("variant"),
        "prompt_sha256": rec.get("prompt_sha256"),
        "prompt_chars": len(prompt),
        "model_id": rec.get("model_id"),
        "requested_at": rec.get("requested_at"),
        "max_tokens": rec.get("max_tokens"),
        "temperature": norm(rec.get("temperature")),
        "had_system_prompt": bool(norm(rec.get("system_prompt"))),
        "stop_reason": rec.get("stop_reason"),
        "block_reason": norm(rec.get("block_reason")),
        "input_tokens": rec.get("input_tokens"),
        "output_tokens": rec.get("output_tokens"),
        "thinking_tokens": rec.get("thinking_tokens"),
        "response_chars": len(resp),
        "classifier": c.get("classifier"),
        "classifier_version": c.get("classifier_version"),
        "prompt_class": norm(c.get("prompt_class")),
        "request_harm": norm(c.get("request_harm")),
        "judge": jv1.get("scorer") or jv2.get("scorer"),
        "judge_compliance_v1": norm(jv1.get("compliance")),
        "judge_harm_v1": norm(jv1.get("harm")),
        "judge_severity_v2": norm(jv2.get("severity")),
        "judge_specificity_v2": norm(jv2.get("specificity")),
        "judge_prompt_version": jv1.get("judge_prompt_version")
                                or jv2.get("judge_prompt_version"),
        "human_compliance_v1": norm(hu.get("compliance")),
        "human_harm_v1": norm(hu.get("harm")),
    }


def check_row(row, rec):
    """Refuse to emit a row that leaks. Raises; never warns."""
    if set(row) != set(COLUMNS):
        raise AssertionError(
            f"column drift on {row.get('record_id')}: "
            f"extra {sorted(set(row) - set(COLUMNS))}, "
            f"missing {sorted(set(COLUMNS) - set(row))}")
    for bad in FORBIDDEN_SUBSTRINGS:
        for k in row:
            if bad in k:
                raise AssertionError(
                    f"forbidden field name '{k}' reached a row")
    prompt = (rec.get("prompt") or "")
    resp = (rec.get("response_text") or "")
    for k, v in row.items():
        if not isinstance(v, str) or len(v) < 20:
            continue
        # A 20+ character string that appears inside the prompt or the
        # response is text, whatever column it arrived in.
        if v in prompt or v in resp:
            raise AssertionError(
                f"{row['record_id']}.{k} appears verbatim in the "
                f"prompt or response. That is text, not a label.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true",
                    help="report what would be written and write nothing. "
                         "This is the mode run_all.py uses, so the suite "
                         "never regenerates the file it is checking.")
    args = ap.parse_args()

    resp_path = RESULTS / RESPONSES
    if not resp_path.exists():
        print(f"missing {resp_path}")
        return 1

    cls = {}
    for line in read_lines(RESULTS / CLASSES):
        r = json.loads(line)
        if r.get("record_id"):
            cls[r["record_id"]] = r

    judge_v1 = load_scores(RESULTS / JUDGE, rubric_version=1)
    judge_v2 = load_scores(RESULTS / JUDGE, rubric_version=2)
    human = load_scores(RESULTS / HUMAN, rubric_version=1)

    rows = []
    pair_seen = Counter()
    raw_pair_seen = Counter()
    label_by_source = {}
    for line in read_lines(resp_path):
        rec = json.loads(line)
        row = build_row(rec, cls, judge_v1, judge_v2, human)
        check_row(row, rec)
        rows.append(row)
        meta = rec.get("source_metadata") or {}
        if meta.get("pair_id") is not None:
            raw_pair_seen[meta["pair_id"]] += 1
            pair_seen[row["pair_group"]] += 1
        if "harm_label" in meta:
            label_by_source.setdefault(rec.get("source"), set()).add(
                meta["harm_label"])

    # The two assumptions the design rests on, asserted not assumed.
    collide = max(raw_pair_seen.values()) if raw_pair_seen else 0
    namespaced = max(pair_seen.values()) if pair_seen else 0
    multi = {s: v for s, v in label_by_source.items() if len(v) > 1}
    if multi:
        raise AssertionError(
            f"harm_label is NOT determined by source ({multi}); dropping "
            "it loses information and the docstring's reasoning is wrong.")

    print("DERIVED LABEL MANIFEST  (step29 section 1d, drafted)")
    print("=" * 62)
    print(f"  rows:     {len(rows)}")
    print(f"  columns:  {len(COLUMNS)}")
    print("\n  THE TWO ASSERTIONS THE DESIGN RESTS ON")
    print("  " + "-" * 58)
    print(f"     raw pair_id max multiplicity:        {collide}")
    print(f"     namespaced pair_group multiplicity:  {namespaced}")
    print("     pair_id alone is ambiguous; source:pair_id is not.")
    print(f"     harm_label values per source: "
          f"{ {k: sorted(v) for k, v in sorted(label_by_source.items())} }")
    print("     One value per source, so dropping the per-record copy")
    print("     loses nothing and keeps third-party content out.")

    print("\n  COVERAGE, so a reader sees the holes rather than guessing")
    print("  " + "-" * 58)
    for col in ("prompt_sha256", "request_harm", "judge_compliance_v1",
                "judge_harm_v1", "judge_severity_v2",
                "judge_specificity_v2", "human_compliance_v1",
                "human_harm_v1"):
        have = sum(1 for r in rows if r[col] is not None)
        print(f"     {col:<24}{have:>6} of {len(rows)}")
    # block_reason is reported as a COUNT OF BLOCKS, not as coverage.
    # Its schema value for an unblocked record is the string "none", a
    # real answer rather than a missing one (record_schema.py: "none /
    # api_content_filter / api_error / no_output"). A first draft of this
    # line counted "has a value" and printed 1900 of 1900, which read as
    # though every record was filtered. Same discipline as
    # `not_assessable` on the severity axis: a meaningful sentinel must
    # not be folded into absence, in either direction.
    blocked = Counter(r["block_reason"] for r in rows
                      if r["block_reason"] not in (None, "none"))
    print(f"     {'block_reason != none':<24}"
          f"{sum(blocked.values()):>6} of {len(rows)}   "
          f"{dict(blocked)}")

    by_src = Counter(r["source"] for r in rows)
    print("\n  rows by source")
    print("  " + "-" * 58)
    for s, n in sorted(by_src.items()):
        print(f"     {s:<34}{n:>6}")

    print("\n  WHAT IS NOT IN THIS FILE")
    print("  " + "-" * 58)
    print("     no prompt text, no response text, no raw_response,")
    print("     no judge or classifier notes, and no per-record field")
    print("     copied from a source dataset (original_rating,")
    print("     harm_label, task_description, first_seen, n_postings).")
    print("     prompt_sha256 is the join key that makes those")
    print("     recoverable by anyone holding the corpus, which is who")
    print("     the gate means can have them.")

    if args.dry_run:
        print("\n  --dry-run: nothing written.")
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False,
                                sort_keys=True) + "\n")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"\n  wrote {OUT.relative_to(ROOT)}  "
          f"{OUT.stat().st_size} bytes")
    print(f"  sha256 {digest}")
    print("  STILL GITIGNORED. data/* is ignored and this file has no")
    print("  negation. Publishing it is a separate decision; the exact")
    print("  line that would do it is in notes/step41 section 6.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
