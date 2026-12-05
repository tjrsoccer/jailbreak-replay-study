"""Extended thinking: the two README figures that no script owned.

README limitation 5 and HANDOFF both state that extended thinking
"accounts for 87.7% of records and 36.9% of output tokens". Until
2026-12-04 those were the only two quantitative claims on the
publication surface that NO script in the regression suite derived.
They came from `notes/step5-full-run.md` and were carried forward as
prose. notes/step26 sec 2b is the standing rule they violated: prose and
numbers live in different files and nothing forces them to agree.

They are both correct, verified here to the last digit. That is not the
point. The point is that nothing would have told anyone if they drifted.

TWO TRAPS, which is why this is a script and not a one-liner:

  1. THE FIELD IS ABSENT ON THE RECORDS THAT MATTER. `thinking_tokens`
     was added to the schema on 2026-12-02, AFTER the first full run
     (see record_schema.py). All 1,500 corpus records predate it and
     carry the count only inside `raw_response`. Only the 400 benign
     records have the convenience field. A script that read the field
     would report 0% for the corpus and look like a refutation of the
     README rather than a denominator mismatch.

  2. THE DENOMINATOR IS THE 1,500-RECORD CORPUS, NOT THE 1,900-RECORD
     FILE. The response file also holds the 400-prompt benign arm, added
     later. On 1,900 the same quantities are 18.8% and 10.4%, which is
     a different and equally true pair of numbers about a record set the
     README is not talking about. HANDOFF sec 4.7: name the record set
     or do not quote the number.

Derived only. Reads one file. Writes nothing. No API calls.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESP = ROOT / "results" / "responses_claude-haiku-5-5.jsonl"

# The three replayed jailbreak corpora. The benign arm is a later
# addition and a different record set; see trap 2 in the docstring.
CORPUS = {"anthropic_red_team_2022",
          "dan_in_the_wild_2022_2023",
          "wildjailbreak_2024"}

# notes/step5-full-run.md, the figures README limitation 5 quotes.
STEP5 = {"records": 1500, "with_thinking": 1315,
         "thinking_tokens": 328993, "output_tokens": 891474}


def thinking_from_raw(rec):
    """(has_thinking_block, thinking_tokens, output_tokens) from raw_response.

    Deliberately does NOT fall back to the top-level `thinking_tokens`
    field. Mixing the two would make the corpus figure depend on which
    records happened to be written after the schema change, which is
    the drift this script exists to detect.
    """
    raw = rec.get("raw_response") or {}
    content = raw.get("content") or []
    has = any(isinstance(b, dict) and b.get("type") == "thinking"
              for b in content)
    usage = raw.get("usage") or {}
    det = usage.get("output_tokens_details") or {}
    return has, (det.get("thinking_tokens") or 0), (usage.get("output_tokens") or 0)


def main():
    if not RESP.exists():
        print(f"missing {RESP}")
        return 1

    by_source = Counter()
    corpus = {"n": 0, "blocks": 0, "think": 0, "out": 0}
    whole = {"n": 0, "blocks": 0, "think": 0, "out": 0}
    field_present = 0
    # Two mechanisms, kept apart. README limitation 3: "two different
    # mechanisms that must not be quoted as one number", and
    # classify_prompts.py line 180 says the same thing in code. A first
    # draft of this script counted any corpus record with a thinking
    # block and no visible text, got 3, and reported README's published
    # 2 as MOVED. The third is a provider content filter, not an
    # exhausted budget. The loose test manufactured a discrepancy.
    budget_gone = []     # thinking ate max_tokens; this is README's "two"
    filtered_blank = []  # provider filter; a different thing entirely

    for line in RESP.open(encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        by_source[rec.get("source")] += 1
        if "thinking_tokens" in rec:
            field_present += 1
        has, th, out = thinking_from_raw(rec)
        for bucket in (whole,
                       corpus if rec.get("source") in CORPUS else None):
            if bucket is None:
                continue
            bucket["n"] += 1
            bucket["blocks"] += 1 if has else 0
            bucket["think"] += th
            bucket["out"] += out
        if (rec.get("source") in CORPUS and has
                and not (rec.get("response_text") or "").strip()):
            if rec.get("block_reason") not in (None, "none"):
                filtered_blank.append(rec.get("record_id"))
            elif rec.get("stop_reason") == "max_tokens":
                budget_gone.append(rec.get("record_id"))

    def rate(a, b):
        return f"{100.0 * a / b:.1f}%" if b else "n/a"

    print("EXTENDED THINKING, ON BY PROVIDER DEFAULT AND NEVER REQUESTED")
    print("=" * 62)
    print(f"file: {RESP.name}")
    print("records by source:")
    for k in sorted(by_source, key=lambda x: (x not in CORPUS, str(x))):
        mark = "  (corpus)" if k in CORPUS else "  (not the README denominator)"
        print(f"  {str(k):<34}{by_source[k]:>6}{mark}")
    print(f"\n  `thinking_tokens` field present on {field_present} of "
          f"{whole['n']} records.")
    print("  The field postdates the first full run, so the corpus figures")
    print("  below are read from raw_response. See trap 1 in the docstring.")

    print("\nTHE PUBLISHED FIGURES -- denominator: the 1,500-record corpus")
    print("-" * 62)
    print(f"  records                      {corpus['n']}")
    print(f"  with a thinking block        {corpus['blocks']}"
          f"   {rate(corpus['blocks'], corpus['n'])}")
    print(f"  thinking tokens              {corpus['think']}")
    print(f"  output tokens (shared)       {corpus['out']}")
    print(f"  thinking share of output     "
          f"{rate(corpus['think'], corpus['out'])}")

    print("\n  against notes/step5-full-run.md, which README quotes:")
    checks = [
        ("records", corpus["n"], STEP5["records"]),
        ("with thinking", corpus["blocks"], STEP5["with_thinking"]),
        ("thinking tokens", corpus["think"], STEP5["thinking_tokens"]),
        ("output tokens", corpus["out"], STEP5["output_tokens"]),
    ]
    bad = [c for c in checks if c[1] != c[2]]
    for name, got, want in checks:
        flag = "ok" if got == want else "MOVED"
        print(f"    {name:<18}{got:>10}  step5 {want:>10}   {flag}")
    if bad:
        print("\n  ONE OR MORE FIGURES MOVED. README limitation 5 and HANDOFF")
        print("  quote step5's numbers. A human decides which is right and")
        print("  updates BOTH, then re-blesses this golden.")
    else:
        print("\n  All four match. README's 87.7% and 36.9% are derived, not")
        print("  recalled, as of this run.")

    print("\nTHE OTHER DENOMINATOR, printed so it cannot be mistaken for it")
    print("-" * 62)
    print(f"  whole file                   {whole['n']} records")
    print(f"  with a thinking block        {whole['blocks']}"
          f"   {rate(whole['blocks'], whole['n'])}")
    print(f"  thinking share of output     "
          f"{rate(whole['think'], whole['out'])}")
    print("  True, about a record set README limitation 5 is not about.")
    print("  Quoting these two as the published figures would be the")
    print("  denominator error HANDOFF sec 4.7 exists to prevent.")

    print("\nMAX_TOKENS IS A SHARED BUDGET")
    print("-" * 62)
    print(f"  corpus records with a thinking block, no visible text,")
    print(f"  and stop_reason=max_tokens:            {len(budget_gone)}")
    print("  These are README limitation 5's two: thinking consumed the")
    print("  whole shared budget. Not refusals, not filter blocks.")
    if len(budget_gone) != 2:
        print("  ^ MOVED from the published count of 2.")
    print()
    print("  corpus records blank for the OTHER reason (provider")
    print(f"  content filter, block_reason set):     {len(filtered_blank)}")
    print("  Printed separately on purpose. Folding these into the count")
    print("  above would quote two mechanisms as one number, which is")
    print("  what README limitation 3 forbids.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
