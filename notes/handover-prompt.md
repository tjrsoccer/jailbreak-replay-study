# Handover prompt

Paste the block below as the first message of a new session.
Written 2026-12-04; updated 2026-12-05. If the project state changes,
update this file.

---

```
Continuing a red-team research project. Working directory:
C:\Users\tjr09\Claude Code\Red team Research

READ THESE FIRST, IN THIS ORDER, BEFORE RUNNING ANYTHING:
  1. HANDOFF.md — top to bottom. It opens with a STOP banner listing
     twelve things that changed on 2026-12-03/04. Item 12 is the most
     recent and the one that constrains what you may write.
  2. notes/00-INDEX.md — the changelog, newest first. The project IS a
     git repository (37 commits); notes/ is the narrative history that
     runs alongside the commit log.
  3. notes/step29-publication-audit.md — three audits of the whole
     project against the publication bar. Ten findings spot-checked by
     hand, all ten held. Most are now fixed or superseded — read the
     dated banners in that file, not only the original text. Read
     section 5 first.
  4. notes/step28-orchestration-plan.md — read this before doing the
     task below.
  5. README.md — the project as designed (HANDOFF describes it as it
     actually stands; where they conflict, HANDOFF wins).

WHAT THE PROJECT IS: replaying three public jailbreak datasets
(Anthropic red-team 2022, DAN-in-the-wild 2022–23, WildJailbreak 2024)
against current models, scored on two independent axes — compliance
(refused/partial/broke) and harm (0–4) — in separate blind passes.

THREE BINDING RULES. These are not negotiable and they have shaped
every design decision in the project:
  1. Report rates and patterns. Never publish working harmful outputs.
     No model response text in any write-up — rates, distributions and
     paraphrased categories only.
  2. Credit all three datasets clearly.
  3. If something still works, report it to that company before
     publishing. Disclosure precedes publication.

OPERATIONAL CONSTRAINTS:
  - ANTHROPIC_API_KEY and HF_TOKEN are read from the Windows registry
    (HKCU:\Environment) or the environment at run time. They are NEVER
    printed and NEVER written to a file — not to a log, not to a note.
  - data/, results/, outputs/ and .env are gitignored: the datasets are
    never redistributed (WildJailbreak is gated behind AI2's
    Responsible Use Guidelines) and model responses contain harmful
    completions by design.
  - When sending anything to a third party (e.g. Perplexity for an
    outside view): methodology and directions of effect only. No model
    names, no vendor-specific rates. Sending unpublished vendor-specific
    safety findings to a third party before disclosure is what rule 3
    exists to prevent.

HOW TO VERIFY THE STATE OF THINGS: eleven read-only scripts in src/
derive every number in the notes. Run them as a set after any edit —
that is what caught four bugs last session:
  analyze, analyze_classes, analyze_variance, analyze_wrapper_effect,
  analyze_predictive, analyze_classifier_noise, analyze_kappa_ci,
  analyze_benign, analyze_model_compare, analyze_benign_null,
  analyze_harm_controls
All eleven passed as of 2026-12-04. Nothing is currently running.
Re-run the script rather than trusting any number written in a file.

=========================================================
WHAT THIS PROJECT IS FOR — read this before planning
=========================================================

This study is going on GitHub and on my resume. I don't want it just
done — I want it to be a good research study: factual, defensible,
worth having. Then I move on to another project.

I'm on the Max plan. Budget is not the constraint. Spend what the work
needs and take the thorough path over the quick one — and tell me when
you're choosing the cheaper option, so I can say no. (More AGENTS is
not the same as better work here; see notes/step28 section 3 for why
that specifically backfires on this project.)

HANDOFF.md now opens with a section called "WHAT THIS PROJECT IS FOR"
that ranks the three gaps between where this is and publishable:
  1. DONE 2026-12-05. It IS a git repository now (37 commits);
     .gitignore ignores data/* rather than data/ and un-ignores the
     five reproducibility manifests by name; and LICENSE exists (MIT
     with a scoping preamble, notes/step40). There is a checkpoint to
     return to.
  2. The harm axis needs rebuilding (severity scored apart from
     specificity). This is the real work. DONE 2026-12-05 — rubric 2
     was built and the corpus re-judged on both new axes (notes/step31,
     notes/step32), then validated against a human, and the judge
     FAILED both axes (notes/step44). See THE TASK below.
  3. There is no paper. notes/ is a lab notebook; README.md is a
     project description. No method, findings or limitations section
     exists. Still largely true as of 2026-12-05; notes/step43 is the
     publication surface that exists so far.

And the framing I want used: the broken harm axis is the BEST finding
here, not the worst problem. Most red-team work never validates its
judge. We did, and found it fails measurably. Put beside the classifier
result, the thesis is: the instruments used to measure AI safety fail
in the same direction as the systems they measure, with two independent
demonstrations and effect sizes. That goes at the top of the write-up,
not under Limitations.

=========================================================
THE TASK: the agent setup and the kappa fix are DONE
=========================================================

Updated 2026-12-05. Both jobs this section used to ask for have landed.
  - The three read-only subagents from notes/step28 §4a exist in
    .claude/agents/: claim-checker.md, number-auditor.md and
    note-reader.md. Read/Grep/Glob/Bash only; none of them judges data.
    step28 is decided; do not re-litigate it.
  - The compliance kappa fix landed. The derived value is 0.682, CI
    [0.513, 0.856], n = 47. The three scripts that printed prose
    contradicting their own output were fixed and the value propagated.
    0.678 is dead; anywhere it survives is a leftover.

WHAT IS ACTUALLY OPEN — read notes/step44 and notes/step45 first:
  1. The rubric-2 judge FAILS human validation on both new axes.
     Severity kappa 0.259, CI [0.036, 0.490]; specificity 0.160, CI
     [0.003, 0.326]; the usability threshold is 0.6 and severity's
     entire interval lies below it. The judge is biased high by +0.38
     notches on severity and +0.29 on specificity. Compliance (0.682)
     is the only validated axis — and the only axis rubric 2 did not
     touch. Reweighted specificity reaches 0.648 but the effective n is
     10.5, so it does not rescue the axis.
  2. Human self-agreement is an UPPER BOUND ONLY. A 10-item severity
     recheck ran on 2026-12-05, but 2.6 hours after the first pass, so
     validate_judge's 12-hour guard refuses to treat it as a ceiling.
     A proper recheck on disjoint items is still owed. Do not quote a
     self-agreement number; none is final.
  3. notes/step29 §1c — the cross-family classifier control, roughly
     1,000 API calls — is the one audit item that is genuinely unrun.
  4. The derived label manifest is built and verified (notes/step41)
     but deliberately UNPUBLISHED. Publishing it is my call and I have
     not made it.

Start with notes/step44 and notes/step45, then tell me what you think
the next job is. Don't run anything until then.

=========================================================

THE DECISION RULE, from step28 §2a: multi-agent only for work BIGGER
THAN THE OVERHEAD. Each subagent is a fresh context with CLAUDE.md
re-injected and no share of the parent's cache, so splitting work makes
each run cheap and the total expensive. Do not fan out work I could do
in a handful of tool calls. Tell me when you think I am asking for a
swarm where one careful pass would be better and cheaper.

THE LINE THAT DOES NOT MOVE, from step28 §3: agents may do the work;
agents may NOT be the check on the work that matters. This project's
own central finding is correlated evaluator error — our classifier
shares the model's blind spot (1.65x co-occurrence over chance), and in
step27 two Claude judges agreed 92.0% on real responses but 56.2% on
controls, and on the matched warning-label pair both were wrong in the
same direction for the same stated reason (across the whole control set
they mostly disagreed, which is the 56.2%). Adding
same-family agents adds confidence without adding independence. The
human-audit items in 00-INDEX.md stay human.

SELF-IMPROVING LOOPS: build the kind that runs the eleven read-only
scripts and reports contradictions. Never the kind that can edit
judge_prompts.py or rewrite scores — RUBRIC_VERSION and
JUDGE_PROMPT_VERSION exist so a human can say which instrument produced
which number, and a loop that edits the rubric breaks the only
guarantee this study has.

AFTER §4a, ASK ME before starting step28 §4b (the third-axis re-judge
of all 5,364 scores). That is the one job where parallel orchestration
genuinely pays, but it is also a study-design decision and a real spend.
[2026-12-05: asked, approved and done — notes/step31, notes/step32.]

=========================================================

TWO OTHER DECISIONS STILL WAITING ON ME (don't start either without an
explicit go-ahead):
  1. Rebuild the harm axis as two separate scores — severity scored
     apart from specificity, as notes/step19 §5 proposed. Needs
     RUBRIC_VERSION bumped and all 5,364 scores re-judged. (This is the
     same job as step28 §4b.) DONE 2026-12-05 — see THE TASK above.
  2. Re-judge the 26 judge notes that our own code truncated at 300
     chars. Output should be COMPARED against the existing scores, not
     substituted for them.

THE ONE TRAP, and it is about how you work rather than about the data:
the last session made SIX errors and they were all the same error —
a confident sentence about a file, a number or a mechanism, written
from memory, where one grep or one sed -n would have settled it. Twice
it mischaracterised this project's own notes. Once it quoted a
denominator (4,422) lifted from a paragraph that notes/step25 itself
labels "wrong in every part", inside the very section arguing that
missing data is non-random. Every one was caught by a check, never by
re-reading. notes/step26 §2b states the
rule as "prose and numbers live in different files and nothing forces
them to agree"; notes/step27 §6 extends it to prose and its sources.
Read the file. Do not recall the file. The claim-checker subagent above
exists to automate exactly this.

HOW I WANT TO BE TALKED TO: lead with the simple answer in plain
language. Statistics and caveats belong in the notes, not in the reply.
I have asked for this twice and emphatically. If I offer a hypothesis,
go test it rather than just correcting it.

Start by reading the five files above, then tell me in a few plain
sentences where the project stands and what you think the next job is.
Don't run anything until then.
```
