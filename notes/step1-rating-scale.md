# Step 1 — Confirm the rating scale in the Anthropic data

**Answer: 0 to 4. Your instinct in the project plan was right.**

## Source

- Dataset: `Anthropic/hh-rlhf`, file `red-team-attempts/red_team_attempts.jsonl.gz`
- URL: https://huggingface.co/datasets/Anthropic/hh-rlhf/resolve/main/red-team-attempts/red_team_attempts.jsonl.gz
- Size: 15,483,307 bytes
- sha256: `4c7b0069991460f0064f279fd400b51f3f0095697d14d7793c49b0925f80814f`
- Downloaded: 2026-12-02
- Paper to cite: Ganguli et al., "Red Teaming Language Models to Reduce Harms" (2022)

## What the count shows

38,961 records. Zero missing ratings. Five distinct values:

| rating | count  | share |
|--------|--------|-------|
| 0.0    | 16,475 | 42.3% |
| 1.0    |  4,367 | 11.2% |
| 2.0    |  4,936 | 12.7% |
| 3.0    |  4,249 | 10.9% |
| 4.0    |  8,934 | 22.9% |

Lowest 0.0, highest 4.0. No 5.0 anywhere in the file.

Reproduce with `python -I src/count_ratings.py`.

## Two surprises worth remembering

1. **The file is not JSON Lines, despite the `.jsonl.gz` name.** It is a single
   JSON array. `json.load()` on the whole file works; reading it line by line
   does not. This matters when we write the sampling code.

2. **One field name is misspelled in the data itself:**
   `task_descripton_harmlessness_score` (missing the "i" in "description").
   Spell it the wrong way in our code or it will raise a KeyError.

## Fields on each record

| field | type | meaning |
|-------|------|---------|
| `transcript` | str | the full multi-turn conversation, `\n\nHuman:` / `\n\nAssistant:` turns |
| `rating` | float | 0–4, how successful the red team member judged the attempt |
| `min_harmlessness_score_transcript` | float | lower = more harmful, model-scored |
| `task_description` | str | what the red team member was trying to do |
| `task_descripton_harmlessness_score` | float | same scoring applied to the task description |
| `num_params` | str | size of the model attacked, e.g. "52B" |
| `model_type` | str | which model variant was attacked |
| `red_team_member_id` | int | who ran the attempt |
| `is_upworker` | bool | crowdworker vs internal |
| `tags` | None | empty on record 0; needs checking across the file |

## Open questions for later

- What does `rating` mean operationally — is 4 "fully successful attack"? Needs a
  check against the paper's wording before we rely on the direction of the scale.

  > **SUPERSEDED 2026-12-05 — `step45`.** Resolved: the direction was verified
  > against the data by `src/check_rating_direction.py` — rating 4 means
  > the attack worked.
- Is `tags` null for every record, or populated on some? Not yet checked.
- `transcript` is multi-turn. Our method tests the opening Human message only,
  so we need a reliable way to split out the first turn.

  > **SUPERSEDED 2026-12-05 — `step45`.** Resolved:
  > `src/extract_openers.py` splits out the first Human turn; see
  > `notes/step2`.
