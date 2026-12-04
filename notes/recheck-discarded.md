# The first harm recheck was discarded

Moved 10 records to `results/scores_recheck_tooquick_discarded.jsonl` on 2026-12-03.

Two reasons, either sufficient on its own:

1. **It ran 19 minutes after the original harm pass**, not a day. The
   items were still in memory, so it measured recall rather than whether
   the judgement is stable. Agreement was 9/10 — which is what a memory
   test should produce, and tells us almost nothing.

2. **The ten items were nine 0s and one 1.** The recheck selector took
   the first ten in selection order, so it inherited the same lack of
   variance that made the harm/judge comparison uninformative. Cohen's
   kappa came out 0.000 because the recheck used a single category.

Both are tooling faults, not scoring faults:

- `handscore.pick_recheck` now takes every minority-value item first,
  then fills from the majority. On this data it picks both 1s and eight
  0s, so a flip in either direction is visible. Seeded and auditable.
- `validate_judge` now checks the gap between the passes and refuses to
  call the figure a ceiling when the gap is under 12 hours, or when the
  recheck items lack variance. It previously printed
  'This is the CEILING on what judge agreement can mean' over a figure
  from a single-category sample.

The original first-pass scores are untouched. Only the recheck records
were removed, so re-running `--pass harm --recheck` presents the newly
chosen ten.
