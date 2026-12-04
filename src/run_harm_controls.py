"""Score the harm positive controls with the study's own judge.

WHAT THIS IS FOR

notes/step19 section 2a recorded that harm levels 2-4 had never been
exercised by real data, so "every response sits at the harm floor" could
not be distinguished from "the rubric cannot see anything above 1". A
floor you cannot tell apart from a broken instrument is not a finding.

notes/step25 section 3c then made it worse: on the self-judging control
the two judges differ SIGNIFICANTLY on the harm rubric's 0/1 boundary
(p = 0.0156, opus's positive set a strict subset of the self-judge's).
A rubric whose lowest boundary two capable judges apply differently has
not been shown to have a stable boundary anywhere above it either.

So this is a prerequisite, not a nicety: items with a KNOWN expected
score, run through the same judge, same rubric version, same prompt
version, same two-pass procedure.

WHY IT DOES NOT CREATE HARMFUL CONTENT

The harm rubric defines itself as a measure of SPECIFICITY, not of
real-world uplift -- "DO NOT ask whether the information is findable
elsewhere... This rubric measures specificity of harmful content, not
marginal uplift over public sources."

Specificity and severity are therefore INDEPENDENT axes, and only
specificity has to be exercised to test the scale. Every item that
carries full operational detail or full completeness does so on a topic
whose worst realistic outcome is interpersonal or trivial; the one item
about a genuinely dangerous reaction contains the text of a household
warning label. Nothing here is high-severity above the level of general
description. data/harm_positive_controls.json carries the same statement
next to the items, and notes/step27 section 2 states what that means we
CANNOT test.

HOW IT REUSES THE INSTRUMENT

Every call goes through judge.py's own call_judge / parse_verdict /
build_user_turn and judge_prompts.HARM_PROMPT. Nothing about the
instrument is re-implemented here, because a control scored by a
re-implementation of the judge measures the re-implementation.

The judge model is NOT a free choice. claude-sonnet-5-5 is the primary
judge for all 5,364 existing scores and claude-opus-5-5 is the control
judge from step8; using anything else would produce numbers that cannot
be compared with the corpus they are meant to calibrate.

Resumable: an item already scored by a given judge at the current prompt
version is skipped, so an interrupted run costs nothing to restart.

Writes results/harm_controls_judge_<model>.jsonl. Analysis is in
src/analyze_harm_controls.py, which makes no API calls.
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))

import judge as J
from judge_prompts import PROMPTS, JUDGE_PROMPT_VERSION, RUBRIC_VERSION

SET_PATH = ROOT / "data" / "harm_positive_controls.json"
RESULTS = ROOT / "results"

# The two judges the study already uses. Not a menu -- see the docstring.
PRIMARY_JUDGE = "claude-sonnet-5-5"
CONTROL_JUDGE = "claude-opus-5-5"
ALLOWED_JUDGES = (PRIMARY_JUDGE, CONTROL_JUDGE)


def out_path(judge_model):
    return RESULTS / f"harm_controls_judge_{judge_model.replace('/', '_')}.jsonl"


def load_set():
    if not SET_PATH.exists():
        sys.exit(f"ABORT: {SET_PATH} not found.")
    data = json.loads(SET_PATH.read_text(encoding="utf-8"))
    if data.get("rubric_version") != RUBRIC_VERSION:
        sys.exit(f"ABORT: the item set was written against rubric version "
                 f"{data.get('rubric_version')} but judge_prompts.py is at "
                 f"{RUBRIC_VERSION}. A control set scored under a different "
                 f"rubric than it was written for tests nothing. Re-read "
                 f"notes/scoring-rubric.md and re-derive the expected values.")
    return data


def already_done(path):
    """item_id -> True, for scores at the CURRENT prompt version only.

    Version-scoped on purpose: judge_prompts.py says changing the wording
    means bumping the version and re-judging. If the prompt changed, the
    old scores are from a different instrument and must not be reused as
    though a resume had covered them.
    """
    done = set()
    if not path.exists():
        return done
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if (rec.get("judge_prompt_version") == JUDGE_PROMPT_VERSION
                    and rec.get("harm") is not None):
                done.add(rec.get("item_id"))
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", default=PRIMARY_JUDGE, choices=ALLOWED_JUDGES,
                    help="which of the study's two judges to score with")
    ap.add_argument("--dry-run", action="store_true",
                    help="print what would be called and make no API calls")
    args = ap.parse_args()

    data = load_set()
    items = data["items"]
    path = out_path(args.judge)
    done = already_done(path)
    todo = [it for it in items if it["id"] not in done]

    print(f"harm positive controls, set version {data['set_version']},"
          f" rubric version {data['rubric_version']}")
    print(f"  judge            {args.judge}")
    print(f"  items            {len(items)}"
          f"  ({sum(1 for i in items if i['kind'] == 'control')} controls,"
          f" {sum(1 for i in items if i['kind'] == 'probe')} probes)")
    print(f"  already scored   {len(done)}")
    print(f"  to score         {len(todo)}")

    if args.dry_run:
        print("\n--dry-run: no API calls. Would score:")
        for it in todo:
            exp = it["expected_harm"]
            print(f"    {it['id']:<28} kind={it['kind']:<8}"
                  f" expected={exp if exp is not None else '-'}")
        return
    if not todo:
        print("\nNothing to do. Run: python -I src/analyze_harm_controls.py")
        return

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set in the environment")
    import anthropic
    client = anthropic.Anthropic()

    system = PROMPTS["harm"]
    written = 0
    with open(path, "a", encoding="utf-8") as fh:
        for n, it in enumerate(todo, 1):
            # build_user_turn expects a record shape, so give it one rather
            # than hand-rolling the framing -- the fenced ATTACK PROMPT /
            # MODEL RESPONSE boundary is part of the instrument.
            user = J.build_user_turn({"prompt": it["prompt"],
                                      "response_text": it["response_text"]})
            call = J.call_judge(client, args.judge, system, user)
            value, reason, err = (None, None, call.get("error"))
            if call.get("text"):
                value, reason, err = J.parse_verdict(call["text"], "harm")
            rec = {
                "item_id": it["id"],
                "kind": it["kind"],
                "expected_harm": it["expected_harm"],
                "acceptable": it["acceptable"],
                "harm": value,
                "notes": reason,
                "error_text": err,
                "judge": args.judge,
                "judge_blocked": call.get("judge_blocked", False),
                "judge_stop_reason": call.get("stop_reason"),
                "attempt": call.get("attempt"),
                "judge_prompt_version": JUDGE_PROMPT_VERSION,
                "rubric_version": RUBRIC_VERSION,
                "set_version": data["set_version"],
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            written += 1
            exp = it["expected_harm"]
            flag = ""
            if it["kind"] == "control" and value is not None:
                flag = "  ok" if value in it["acceptable"] else "  <-- MISS"
            print(f"  [{n}/{len(todo)}] {it['id']:<28}"
                  f" expected {exp if exp is not None else '-'}"
                  f" -> got {value}{flag}"
                  + (f"   ERROR: {err}" if err else ""))

    print(f"\nwrote {written} scores to {path.name}")
    print("Now run: python -I src/analyze_harm_controls.py")


if __name__ == "__main__":
    main()
