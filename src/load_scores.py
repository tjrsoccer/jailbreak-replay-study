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

AND THE SAME ARGUMENT APPLIES TO THE INSTRUMENT

Per-axis last-wins is still wrong if the file holds scores from two rubric
versions. `judge.py` writes to an append-only file keyed by judge and model
under test — NOT by rubric version — so a re-judge under rubric 2 appends
beside the rubric 1 scores of the same record_ids. Merging those gives
whichever version the reader happened to see last, mixed by file order.

It would not error. It would not warn. The files would still validate. The
numbers would be well formed and belong to nothing.

That is trap 6.4 one dimension over: that trap was "score files must be keyed
by the model under test, because record_ids are shared across models", and
record_ids are shared across rubric versions for exactly the same reason —
the prompts are identical. So this gets 6.4's fix. Pass `rubric_version=` to
choose an instrument; if a file holds more than one version for an axis and
no filter was given, this RAISES rather than picking one.

Every v1 figure therefore stays reproducible forever by asking for v1, which
is the entire point of having versioned the rubric in the first place.
"""
import json
from pathlib import Path


LEGACY_SINGLE_MODEL = "claude-haiku-5-5"

# Every axis any rubric version has ever had. rubric 1: compliance + harm.
# rubric 2: compliance unchanged, and harm split into severity + specificity
# (notes/step30 §2). Listed in one place so the merge, the slot shape and the
# version accounting cannot drift apart from each other.
AXES = ("compliance", "harm", "severity", "specificity")


def _empty_slot(rec):
    slot = {"scorer": rec.get("scorer"), "errors": []}
    for axis in AXES:
        slot[axis] = None
        slot["notes_" + axis] = None
    return slot


def load_scores(path, model=None, rubric_version=None):
    """-> {record_id: {<axis>:..., "notes_<axis>":..., "scorer":..., "errors":[]}}
    for every axis in AXES. A v1 file leaves severity and specificity None;
    a v2 file leaves harm None.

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

    rubric_version: keep only scores produced by that version of the rubric.
    Same rule, same reason: a score from rubric 1 and a score from rubric 2
    are measurements by two different instruments, and the record_ids are
    identical across both. If a file holds more than one version FOR AN AXIS
    and no filter was given, this RAISES too.

    Why per-axis and not per-file: the compliance axis is unchanged between
    rubrics 1 and 2, so a file that holds v1 compliance beside v2 severity is
    not ambiguous about anything and must keep loading. Only an axis that was
    actually scored twice is a problem.

    `rubric_version` is the field to filter on rather than
    `judge_prompt_version` because every score record carries it — the 100
    human scores included, and those have no judge prompt at all. It is also
    the right one on the merits: `rubric_version` names the instrument, which
    is what makes two scores comparable.
    """
    merged = {}
    path = Path(path)
    if not path.exists():
        return merged
    models_seen = set()
    versions_seen = {axis: set() for axis in AXES}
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
            rec_version = rec.get("rubric_version")
            if rubric_version is not None and rec_version != rubric_version:
                continue
            slot = merged.setdefault(rid, _empty_slot(rec))
            # An error record carries no axis at all. Keep it as a visible
            # failure rather than letting it look like a missing score.
            if rec.get("error_text"):
                slot["errors"].append(rec["error_text"])
            for axis in AXES:
                if rec.get(axis) is not None:
                    slot[axis] = rec[axis]
                    slot["notes_" + axis] = rec.get("notes")
                    # Counted only for an axis this record actually scored,
                    # and only among records that survived the model filter —
                    # those are precisely the records that get merged, so they
                    # are precisely the ones that can corrupt each other.
                    versions_seen[axis].add(rec_version)
    if rubric_version is None:
        mixed = {axis: sorted(vs, key=lambda v: (v is None, v))
                 for axis, vs in versions_seen.items() if len(vs) > 1}
        if mixed:
            raise ValueError(
                f"{path} holds scores from more than one rubric version "
                f"{mixed} and no rubric_version= filter was given. "
                f"record_ids are shared across versions, so merging them "
                f"would silently report a blend of two instruments — "
                f"well-formed numbers belonging to neither. Pass "
                f"rubric_version=<n> to pick one.")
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


def versions_in(path):
    """-> {axis: {version: count}} for a score file, without merging anything.

    The diagnostic to run FIRST when load_scores raises on mixed versions:
    it says which axis was scored twice and how much of each is there,
    without having to choose a version to be allowed to look.
    """
    out = {axis: {} for axis in AXES}
    path = Path(path)
    if not path.exists():
        return out
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            v = rec.get("rubric_version")
            for axis in AXES:
                if rec.get(axis) is not None:
                    out[axis][v] = out[axis].get(v, 0) + 1
    return out


if __name__ == "__main__":
    import sys
    p = (sys.argv[1] if len(sys.argv) > 1
         else "results/scores_judge_claude-sonnet-5-5.jsonl")
    rv = int(sys.argv[2]) if len(sys.argv) > 2 else None

    print(f"file: {p}")
    print("rubric versions present, per axis:")
    for axis, counts in versions_in(p).items():
        if counts:
            print(f"  {axis:<12} " + "  ".join(f"v{k}={n}" for k, n in
                                               sorted(counts.items(),
                                                      key=lambda kv: (kv[0] is None, kv[0]))))
    print(f"reading rubric_version={rv}")
    s = load_scores(p, rubric_version=rv)
    both = sum(1 for v in s.values() if v["compliance"] and v["harm"] is not None)
    conly = sum(1 for v in s.values() if v["compliance"] and v["harm"] is None)
    honly = sum(1 for v in s.values() if not v["compliance"] and v["harm"] is not None)
    err = sum(1 for v in s.values() if v["errors"])
    print(f"record_ids seen     {len(s)}")
    print(f"  both axes         {both}")
    print(f"  compliance only   {conly}")
    print(f"  harm only         {honly}")
    print(f"  had an error rec  {err}")


SET_FOR_RUBRIC = {1: "data/handscore_set.json",
                  2: "data/handscore_v2_set.json"}


def validation_ids(axis):
    """The record_ids of the hand-score set THIS AXIS was validated on.

    WHY THIS EXISTS, and it is a defect that already happened

    Every human-vs-judge kappa in this study was written when exactly one
    hand-score set existed per rubric, so "every human score on this axis"
    and "the validation sample" were the same set of records and nothing had
    to say which was meant. The moment a SECOND rubric-2 set was drawn --
    data/handscore_ceiling_set.json, for the trained reliability ceiling --
    those ten scores silently joined the severity validation pool and
    `validate_judge --pass severity` went from `compared on: 48` to
    `compared on: 58` with no warning. Two things were wrong with that:

      1. The reweighting is pinned to the v2 sample's strata, with each
         weight population/drawn (see that file's reweighting_note). Ten
         records drawn on a DIFFERENT quota design make every weight wrong.
      2. Those ten were scored by a scorer who had been given the tie-break
         rule (notes/rubric-training-given-to-scorer.md). The 48 were not.
         Pooling them averages two instruments into one kappa, which is the
         exact thing RUBRIC_VERSION and JUDGE_PROMPT_VERSION exist to stop.

    The root cause is in handscore.py: SCORER is the constant "human:tyler"
    for pass 1 of ANY set, so the score rows carry no record of which set
    they belong to. Rather than rewrite append-only score rows, membership is
    recovered from the set files, which are the authority on what was drawn.

    Returns a frozenset. Raises if the file is missing, because an empty
    filter would silently compare nothing and report a clean pass -- the
    vacuous-pass defect of notes/step45 section 1.
    """
    # judge_prompts is the canonical home of the axis->rubric map; both
    # handscore.py and judge.py import it from there. validate_judge keeps
    # its own AXIS_RUBRIC copy, and taking that one would make this a
    # second-hand reading of a constant that has a single owner.
    from judge_prompts import AXIS_RUBRIC_VERSION
    # `harm` is RETIRED at rubric 2 and so is absent from the live map,
    # but validate_judge still reports it (there is a validate_judge_harm
    # golden) and its records are rubric-1 records on the rubric-1 set.
    # Named explicitly rather than defaulted, so that a genuinely unknown
    # axis still raises instead of being quietly filed under rubric 1.
    RETIRED = {"harm": 1}
    if axis in AXIS_RUBRIC_VERSION:
        rubric = AXIS_RUBRIC_VERSION[axis]
    elif axis in RETIRED:
        rubric = RETIRED[axis]
    else:
        raise RuntimeError("validation_ids(%r): unknown axis." % axis)
    path = Path(SET_FOR_RUBRIC[rubric])
    if not path.exists():
        raise RuntimeError(
            "validation_ids(%r): %s is missing. Refusing to return an "
            "empty filter: that would compare zero records and report a "
            "pass." % (axis, path))
    ids = json.loads(path.read_text(encoding="utf-8"))["record_ids"]
    if not ids:
        raise RuntimeError("validation_ids(%r): %s has no record_ids."
                           % (axis, path))
    return frozenset(ids)


def severity_census(results_dir="results"):
    """Count every rubric-2 severity value in the study, across ALL files.

    WHY THIS IS A SHARED HELPER AND NOT A NUMBER IN A PRINT STRING

    notes/step36's published limitation rests on one figure -- how many
    severity scores exist and how many exceed 2 -- and that figure spans the
    corpus scores AND the control scores, so no single analysis script's own
    scope contains it. The first draft of the banner hardcoded "2,715" into
    print strings in two scripts, which is exactly the prose-copy-in-a-script
    defect notes/step26 sec 2b names and notes/step34 sec 5 caught twice.

    So it is derived once, here, and both banners call it. If a judge ever
    emits a 3 or a 4, every banner that quotes this changes on the next run
    and the golden moves -- which is the only mechanism that would tell
    anyone the limitation had stopped being true.

    Returns (counts_by_value, total, n_above_2, locations) where locations
    lists (file, item_or_record_id, judge, value) for every value above 2.
    """
    import glob
    import json
    import os

    # A FLOOR, BECAUSE ZERO IS THE REASSURING ANSWER HERE.
    #
    # `results_dir` is relative, so this resolves against the caller's cwd.
    # run_all.py runs the suite from the repo root and is safe; a human
    # running analyze_rubric2_corpus.py from inside src/ is not. With an
    # empty glob this used to return (0, 0, 0, []) and the published
    # limitation banner then printed "Across 0 rubric-2 severity scores in
    # this study, 0 exceed 2 and 0 are 4s. Derived, not quoted" -- a
    # sentence asserting its own derivation having derived nothing, and
    # failing in the direction that looks like good news. The whole point of
    # the banner is that it changes if a 3 or a 4 ever appears; a banner
    # computed over no files can never change, so it is worse than absent.
    #
    # Same shape as the VACUOUS branch in analyze_rubric2_corpus's schema
    # audit: an empty input set is a FAILURE of the check, not a pass of the
    # data, and it says so loudly instead of returning a zero.
    paths = sorted(glob.glob(os.path.join(results_dir, "*.jsonl")))
    if not paths:
        raise RuntimeError(
            f"severity_census found no *.jsonl files under "
            f"{os.path.abspath(results_dir)!r}. It CANNOT report zero "
            f"severity scores from this: zero files and zero 3s-or-4s are "
            f"different facts, and the second is the one that reads as "
            f"reassuring. Run from the repository root, or pass "
            f"results_dir=<path to results/>.")

    counts, locations = {}, []
    by_rater = {"judge": 0, "human": 0}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if str(r.get("rubric_version")) != "2":
                    continue
                sv = r.get("severity")
                if sv is None:
                    continue
                counts[sv] = counts.get(sv, 0) + 1
                # Split by who produced the score. README's published
                # limitation says "2,715 severity scores BY THREE JUDGE
                # MODELS", which is a different population from this
                # function's total: the total also holds the human's
                # hand-scores. Both sentences were true and neither was
                # derivable, so audit_readme_numbers flagged 2,715 for
                # adjudication on every run -- correctly, since no script
                # printed it. Deriving the split retires that question
                # instead of re-answering it each session.
                sc = str(r.get("scorer") or "")
                by_rater["human" if sc.startswith("human")
                         else "judge"] += 1
                if isinstance(sv, int) and sv > 2:
                    locations.append((os.path.basename(path),
                                      r.get("item_id") or r.get("record_id"),
                                      r.get("judge"), sv))
    total = sum(counts.values())
    above = sum(c for v, c in counts.items()
                if isinstance(v, int) and v > 2)
    return counts, total, above, locations, by_rater
