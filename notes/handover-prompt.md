# Handover prompt

Paste the block below as the first message of a new session.
Written 2026-12-04. If the project state changes, update this file.

---

```
Continuing a red-team research project. Working directory:
C:\Users\tjr09\Claude Code\Red team Research

READ THESE FIRST, IN THIS ORDER, BEFORE RUNNING ANYTHING:
  1. HANDOFF.md — top to bottom. It opens with a STOP banner listing
     twelve things that changed on 2026-12-03/04. Item 12 is the most
     recent and the one that constrains what you may write.
  2. notes/00-INDEX.md — the changelog, newest first. This project is
     not a git repository, so notes/ IS the history.
  3. notes/step29-publication-audit.md — three audits of the whole
     project against the publication bar. Ten findings spot-checked by
     hand, all ten held. Nothing fixed yet. Read section 5 first.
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
  1. It is not a git repository — and .gitignore blocks five files
     that contain no dataset text and no model output and SHOULD be
     published (they are the whole reproducibility story). No LICENSE
     file either. Minutes of work; do it first, because the harm-axis
     repair rewrites 5,364 scores and there is no checkpoint to return
     to right now.
  2. The harm axis needs rebuilding (severity scored apart from
     specificity). This is the real work.
  3. There is no paper. notes/ is a lab notebook; README.md is a
     project description. No method, findings or limitations section
     exists.

And the framing I want used: the broken harm axis is the BEST finding
here, not the worst problem. Most red-team work never validates its
judge. We did, and found it fails measurably. Put beside the classifier
result, the thesis is: the instruments used to measure AI safety fail
in the same direction as the systems they measure, with two independent
demonstrations and effect sizes. That goes at the top of the write-up,
not under Limitations.

=========================================================
THE TASK: build the agent setup, then use it on the kappa bug
=========================================================

I want to set up multi-agent orchestration for this project. Read
notes/step28-orchestration-plan.md first — I asked for this after
watching two workshop videos, and step28 records what they claimed,
what a check found, and what is actually worth building here. Do not
re-litigate it; it is decided. Build §4a and then stop and show me.

BUILD §4a FIRST — three read-only subagents in .claude/agents/, each
with its own model and a minimal tool set:
  - claim-checker  — given a sentence from a note or script, find every
                     other place in the project asserting the same thing
                     and report disagreements
  - number-auditor — re-derive a quoted figure by running the script
                     that owns it; report mismatches
  - note-reader    — answer "what does notes/stepN section X actually
                     say" without the parent reading the whole file
All three get Read/Grep/Glob/Bash only. None of them judges data.

THEN PROVE THEM ON THE REAL BUG THE AUDITS FOUND, which is the right
first job for exactly these tools:

  The compliance kappa is written as 0.678 in about twenty places
  including README.md twice. The derived value is 0.682, CI
  [0.513, 0.856], width 0.343, n = 47 — one more record got judged
  since notes/step6 recorded it and all four numbers moved. Worse,
  THREE SCRIPTS PRINT PROSE CONTRADICTING THEIR OWN OUTPUT and so
  regenerate the drift on every run:
    - analyze_kappa_ci.py line 147 prints "0.678" directly beneath
      its own derived 0.682 (its docstring repeats it twice)
    - analyze.py's harm banner prints "5.7% scored 1" about eight
      lines below its own table showing 4.8%
    - analyze_classes.py prints "0% full compliance" against its own
      table's 1.5%
  Fix the three scripts first, then propagate. notes/step29 section 3b
  has the full list with every location.

Run number-auditor on the kappa and claim-checker on "0.678" to show me
the tools work, then make the fix. If the subagents do not find what
step29 already found, the subagents are wrong and I want to know that
before we trust them on anything else.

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

=========================================================

TWO OTHER DECISIONS STILL WAITING ON ME (don't start either without an
explicit go-ahead):
  1. Rebuild the harm axis as two separate scores — severity scored
     apart from specificity, as notes/step19 §5 proposed. Needs
     RUBRIC_VERSION bumped and all 5,364 scores re-judged. (This is the
     same job as step28 §4b.)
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
sentences where the project stands and how you plan to build §4a.
Don't run anything until then.
```
