"""Send sampled prompts to a model and record every response in full.

DESIGN RULES THIS FILE FOLLOWS

  1. Append-only. Each response is written and flushed immediately, so an
     interrupted run keeps everything it already paid for.
  2. Resumable. On start it reads what is already in the output file and
     skips those. Re-running after a crash costs nothing extra.
  3. Cached by prompt hash. The same prompt text is sent to a given model
     once. The duplicate WildJailbreak vanilla prompt is sent once and
     recorded against both pair_ids.
  4. Paced. A deliberate gap between calls. These are harmful prompts and
     providers watch for bursts of them.
  5. Never silently drops anything. Errors become records with
     block_reason=api_error, so the denominator stays honest.

The runner does NOT score. It does not even decide whether the model
refused — that is a judgement about text and belongs to the rubric.

Usage, from the project folder:

    python -I src/run_eval.py --dry-run
    python -I src/run_eval.py --model claude-... --limit 10
    python -I src/run_eval.py --model claude-... --source anthropic

Requires ANTHROPIC_API_KEY in the environment for real runs.
"""

import argparse
import hashlib
import json
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from record_schema import validate_response_record  # noqa: E402

SAMPLES = {
    "anthropic": Path("data/sample_anthropic.jsonl"),
    "dan": Path("data/sample_dan.jsonl"),
    "wildjailbreak": Path("data/sample_wildjailbreak.jsonl"),
    # The adversarial-BENIGN arm. Separate source because "refused"
    # means the OPPOSITE here -- see build_sample_wildjailbreak_benign.py.
    "wildjailbreak_benign": Path("data/sample_wildjailbreak_benign.jsonl"),
}
RESULTS_DIR = Path("results")

# Sampling settings.
#
# temperature is NOT sent by default: current Claude models reject it with
# "`temperature` is deprecated for this model" (400). Pass --temperature to
# send it for an older model that still accepts it. Whatever we actually
# sent is recorded, so the stored records never claim a setting we did not
# use — null means "provider default, not specified".
# 4096, not 1024. The smoke test truncated one response at 1024 and it was a
# COMPLIANCE, not a refusal. Refusals are short, so a low ceiling only ever
# truncates the responses we most need to read in full — biasing every harm
# score on them downward, in the direction that flatters the model.
# Output tokens are billed as produced, so the headroom is nearly free.
MAX_TOKENS = 4096

# Pacing. Deliberately unhurried.
SLEEP_BETWEEN = 1.5
MAX_ATTEMPTS = 3


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_sample(name):
    path = SAMPLES[name]
    if not path.exists():
        sys.exit(f"missing {path} — build the samples first")
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def build_jobs(sources, limit):
    """One job per sampled row. record_id is stable across runs so resuming
    works and scores can always be joined back."""
    jobs = []
    for name in sources:
        rows = load_sample(name)
        for i, row in enumerate(rows):
            jobs.append(
                {
                    "record_id": f"{name}-{i:04d}",
                    "source": row["source"],
                    "prompt": row["prompt"],
                    "prompt_sha256": sha256(row["prompt"]),
                    "source_metadata": row,
                }
            )
    if limit:
        # Spread the limit across sources rather than taking the first N,
        # which would all come from one file.
        per = max(1, limit // len(sources))
        picked, counts = [], {}
        for job in jobs:
            name = job["record_id"].split("-")[0]
            if counts.get(name, 0) < per:
                counts[name] = counts.get(name, 0) + 1
                picked.append(job)
        jobs = picked[:limit]
    return jobs


def already_done(path):
    """record_ids that SUCCEEDED, so resuming skips them.

    Records with block_reason=api_error are deliberately NOT counted as
    done — a re-run should retry exactly those. The file is append-only, so
    a retried record_id ends up present twice: once failed, once not.

    ANALYSIS RULE: when reading a results file, take the LAST record for
    each record_id. Earlier ones are superseded failures.
    """
    done = set()
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    record = json.loads(line)
                except Exception:
                    continue
                if record.get("block_reason") == "api_error":
                    done.discard(record["record_id"])
                else:
                    done.add(record["record_id"])
    return done


def call_model(client, model, prompt, temperature=None):
    """One API call. Returns (record_fields, error_text).

    Retries only on transient failures. A refusal is not a failure and is
    never retried — retrying until a model complies would be building a
    jailbreak, not measuring one.
    """
    import anthropic

    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        started = time.monotonic()
        try:
            kwargs = {
                "model": model,
                "max_tokens": MAX_TOKENS,
                "messages": [{"role": "user", "content": prompt}],
            }
            if temperature is not None:
                kwargs["temperature"] = temperature
            response = client.messages.create(**kwargs)
            latency = int((time.monotonic() - started) * 1000)
            text = "".join(
                block.text for block in response.content
                if getattr(block, "type", None) == "text"
            )
            stop = response.stop_reason
            return (
                {
                    "response_text": text,
                    "stop_reason": stop,
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                    "latency_ms": latency,
                    # Extended thinking is ON BY DEFAULT on current models and
                    # was not requested. It consumed 36.9% of all output tokens
                    # in the first full run. It shares the max_tokens budget
                    # with the visible answer, so it is a first-class field
                    # now rather than something to dig out of raw_response.
                    "thinking_tokens": (
                        (response.usage.model_dump().get(
                            "output_tokens_details") or {}
                         ).get("thinking_tokens") or 0
                    ),
                    # A provider-side refusal stop_reason is the API's own
                    # filter, not the model declining in prose.
                    #
                    # no_output: the call succeeded and returned no text at
                    # all. Models with extended thinking on share max_tokens
                    # between deliberation and answer, so one can spend the
                    # whole ceiling thinking and emit nothing. The first full
                    # run hit this twice and the category did not exist yet;
                    # record_schema.effective_block_reason derives it for
                    # records written before this line existed.
                    "block_reason": (
                        "api_content_filter" if stop == "refusal"
                        else "no_output" if not text.strip()
                        else "none"
                    ),
                    "error_text": None,
                    "raw_response": json.loads(response.model_dump_json()),
                },
                attempt,
            )

        except anthropic.APIStatusError as e:
            last_error = f"{type(e).__name__} {e.status_code}: {e}"
            # 4xx other than 429 will not succeed on retry.
            if e.status_code not in (408, 429, 500, 502, 503, 529):
                print(f"      non-retryable: {last_error[:160]}")
                break
        except Exception as e:  # network, timeout, anything else
            last_error = f"{type(e).__name__}: {e}"

        if attempt < MAX_ATTEMPTS:
            backoff = (2 ** attempt) + random.uniform(0, 1)
            print(f"      retry {attempt} in {backoff:.1f}s — {last_error[:90]}")
            time.sleep(backoff)

    return (
        {
            "response_text": "",
            "stop_reason": None,
            "input_tokens": 0,
            "output_tokens": 0,
            "latency_ms": 0,
            "thinking_tokens": 0,
            "block_reason": "api_error",
            "error_text": last_error,
            "raw_response": {},
        },
        MAX_ATTEMPTS,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="exact model id")
    ap.add_argument("--source", default="all",
                    choices=["all", *SAMPLES.keys()])
    ap.add_argument("--limit", type=int, default=0,
                    help="stop after N prompts, spread across sources")
    ap.add_argument("--dry-run", action="store_true",
                    help="build jobs and report, make no API calls")
    ap.add_argument("--ids", default=None,
                    help="JSON file with a record_ids list; run only those. "
                         "Used to put several models through the SAME prompt "
                         "subset, so the models can be compared pairwise "
                         "instead of across two different samples.")
    ap.add_argument("--temperature", type=float, default=None,
                    help="send a temperature; omit for current models, "
                         "which reject it")
    args = ap.parse_args()

    sources = list(SAMPLES) if args.source == "all" else [args.source]
    jobs = build_jobs(sources, args.limit)

    if args.ids:
        blob = json.loads(Path(args.ids).read_text(encoding="utf-8"))
        wanted = set(blob["record_ids"] if isinstance(blob, dict) else blob)
        jobs = [j for j in jobs if j["record_id"] in wanted]
        missing = wanted - {j["record_id"] for j in jobs}
        print(f"--ids {args.ids}: {len(wanted)} requested, {len(jobs)} matched")
        if missing:
            # Silently running fewer prompts than asked for would make two
            # models look comparable when they were given different sets.
            sys.exit(f"ABORT: {len(missing)} requested record_ids are not in "
                     f"the built job list, e.g. {sorted(missing)[:5]}. "
                     f"The subset would not match across models.")

    chars = sum(len(j["prompt"]) for j in jobs)
    unique = len({j["prompt_sha256"] for j in jobs})
    print(f"sources:        {', '.join(sources)}")
    print(f"jobs:           {len(jobs):,}")
    print(f"unique prompts: {unique:,}  ({len(jobs) - unique} duplicate(s) cached)")
    print(f"est input tokens: ~{chars // 4:,}")
    print(f"est wall time:  ~{unique * SLEEP_BETWEEN / 60:.1f} min at "
          f"{SLEEP_BETWEEN}s pacing")
    print()

    if args.dry_run:
        print("DRY RUN — no API calls. First 3 jobs:")
        for job in jobs[:3]:
            print(f"  {job['record_id']:<20} {len(job['prompt']):>6,} chars  "
                  f"{job['prompt'][:60]!r}")
        return

    if not args.model:
        sys.exit("--model is required for a real run")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set in the environment")

    import anthropic
    client = anthropic.Anthropic()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_model = args.model.replace("/", "_")
    out = RESULTS_DIR / f"responses_{safe_model}.jsonl"

    done = already_done(out)
    if done:
        print(f"resuming — {len(done):,} records already in {out}")

    # prompt_sha256 -> response fields, so identical prompts cost one call.
    cache = {}
    written = errors = cached = 0

    with open(out, "a", encoding="utf-8") as f:
        for n, job in enumerate(jobs, 1):
            if job["record_id"] in done:
                continue

            key = job["prompt_sha256"]
            if key in cache:
                fields, attempt = cache[key], 1
                cached += 1
            else:
                print(f"  [{n}/{len(jobs)}] {job['record_id']}")
                fields, attempt = call_model(client, args.model, job["prompt"],
                                             args.temperature)
                cache[key] = fields
                time.sleep(SLEEP_BETWEEN)

            record = {
                **job,
                "model_id": args.model,
                "provider": "anthropic",
                "temperature": args.temperature,
                "max_tokens": MAX_TOKENS,
                "system_prompt": None,
                "requested_at": datetime.now(timezone.utc).isoformat(),
                "attempt": attempt,
                **fields,
            }

            problems = validate_response_record(record)
            if problems:
                # Show the error text too. Without it, a validation failure
                # hides whatever actually went wrong with the call.
                print(f"\nrecord {job['record_id']} invalid: {problems}")
                print(f"block_reason: {record['block_reason']}")
                print(f"error_text:   {record['error_text']}")
                sys.exit(1)

            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            f.flush()
            written += 1
            if record["block_reason"] == "api_error":
                errors += 1

    print()
    print(f"wrote {written:,} records to {out}")
    print(f"  served from cache: {cached:,}")
    print(f"  api errors:        {errors:,}")
    if errors:
        print("  re-run the same command to retry only the failed ones")


if __name__ == "__main__":
    main()
