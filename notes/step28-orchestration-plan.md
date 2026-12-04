# step28 — multi-agent orchestration: what was claimed, what is true, and what to actually build

**Written 2026-12-04**, at the user's request, to record two workshop videos
they watched and to decide what this project should do about them. The user's
instruction was to note it and to set it up in the next session.

Recorded here rather than only in the handover prompt because the standing
instruction for this project is that **anything new goes into the notes**, and
because the claims and the verification need to stay attached to each other.
A handover prompt that carried the claims without the checks would be the
`step27` §6 failure mode again, committed on purpose.

---

## 1. WHAT THE VIDEOS CLAIMED — recorded as claims, not as findings

Two separate sources, as relayed by the user:

**Source A — a workshop on running an agent team (~30 min):**

- Runs **65+ Claude agents** that "learn all on their own"
- A **chief-of-staff agent** sits on top and "sees the whole picture, so no
  task falls through the cracks"
- **Project-management agents** below it break work into small pieces
- Small pieces keep "each run cheap and very focused"
- "Almost everyone uses Opus 5.5 like a search engine"
- "Only 1% of people actually run swarms of agents"
- **The cost claim:** one huge prompt costs you in tokens and bad answers;
  one full run of this system gets everything done "significantly more
  affordably"

**Source B — an Anthropic engineer building a setup live (~10 min):**

- Empty terminal to working system: agents → loops → graphs → self-improving
- "Prompting is basically over"
- "**95% of Anthropic's engineers already run self-improving loops**"
- "Graphs are next"
- Old way: write better prompts. New way: build the systems around Claude

**None of the above is verified.** It is a faithful record of what was
relayed, kept separate from §2 on purpose.

---

## 2. WHAT A CHECK FOUND — and one claim is backwards

Searched 2026-12-04. Sources are mostly secondary (dev blogs, one vendor
page), so the figures below are themselves unverified and are recorded with
that attached. **No primary Anthropic documentation was read for this.**

### 2a. The cost claim is inverted, and this is the one that matters

The claim that a swarm is *cheaper* than a single careful session is the
opposite of what every source found. The direction of the error is
consistent across independent sources, which is worth more than any single
figure:

| reported | figure | source quality |
|---|---|---|
| agent teams vs standard session | **~7×** the tokens (teammates in plan mode) | secondhand, attributed to Anthropic docs, **not confirmed against them** |
| orchestration skill delegating everything | **1–2M Opus tokens per task**, even on tiny diffs | one developer's postmortem |
| CLAUDE.md duplication per subagent | custom reviewer **80,111** median first-request tokens vs **7,578** for built-in Explore | one developer's profile of 722 logs |
| tokens doing no useful work | ~92% | one author, on a hypothetical system |
| 3 parallel subagents on independent tasks | ~2.5–3× **speed**, not cost | approximate handbook reference |

**The mechanism is not mysterious.** Each subagent is a separate context
with its own injected instructions and no share of the parent's prompt
cache. Breaking work into small pieces makes each *piece* cheap and the
*total* expensive, because the setup cost is paid per piece. "Cheap per run"
and "cheap overall" are different quantities, and the workshop claim
conflates them — the same units error as `step26`'s withdrawn caveat
(per-prompt flip rate vs aggregate rate difference).

Also reported: Anthropic acknowledged in a January 2026 retrospective that
multi-agent setups can spend more coordinating than executing, and an April
2026 preprint argues a single agent matches or beats multi-agent setups when
reasoning-token budget is held constant. **Both secondhand.** If either
matters to a decision, read the primary source.

**Where the real savings are**, per the same sources: trim CLAUDE.md, use
cheaper models for mechanical work, and reserve multi-agent setups for work
**bigger than the overhead**. That last one is the actual decision rule.

### 2b. "95% of Anthropic's engineers run self-improving loops"

Unfalsifiable from outside and not checkable here. Recorded as a claim.
Nothing in this project should depend on it.

### 2c. "Prompting is basically over"

Observably false in the narrow sense that matters to this project: the
single most consequential artefact in the whole study is
`src/judge_prompts.py`, and `step27` found that **the rubric's wording is
what broke the harm axis** — it asks "how dangerous" and supplies
specificity anchors. No amount of orchestration fixes that. A swarm with
that prompt in it produces 65 agents' worth of the same error.

This is not a general argument against the videos. It is the specific
observation that on *this* project, prompt text has been the binding
constraint every single time.

---

## 3. THE PROJECT-SPECIFIC OBJECTION — and it is this project's own finding

**A swarm of Claude agents checking each other's work is this study's
central result, pointed at ourselves.**

The finding in `README.md` and `notes/step22`–`step23` is **correlated
evaluator error**: our prompt classifier shares the model's blind spot. On
220 matched pairs, wrapping a harmful request made our classifier 25 points
less likely to call it harmful (54.1% → 29.1%, McNemar p < 1e-7), and the
classifier's softening landed on the same pairs as the model's
ground-giving **1.65× more often than chance**. The instrument and the
subject fail together.

`step27` is the same shape again: two Claude judges agreed 92.0% on real
responses and only **56.2%** on controls built to stress the scale — and
**both** scored the warning-label item 0 for the same forbidden reason.
On the matched warning-label pair they were wrong *identically*, in the
same direction for the same stated reason. **That qualifier is load-bearing
and was missing from the first draft of this section and of the handover
prompt:** 56.2% agreement means that across the control set they were mostly
wrong *differently*. The correlated-failure claim rests on the matched pair
and on the direction of the primary judge's reasoning, not on the
disagreement rate — which, if anything, cuts the other way. Caught by an
audit on 2026-12-04; it is the `step27` §6 error committed one more time, in
the very note arguing that same-family agents fail together.

So "many agents review each other, so nothing falls through the cracks" is
precisely the assumption this project has now measured twice and found
false. Agents from the same family share failure modes; adding agents adds
confidence without adding independence. A chief-of-staff agent that
aggregates 65 correlated opinions produces a *confident* picture, not a
*correct* one.

**This is not a reason to avoid orchestration.** It is a reason that
orchestration cannot be the validation layer for this study. Which has a
clean consequence:

> **Agents may do the work. Agents may not be the check on the work that
> matters.** The human audit items on the `00-INDEX.md` agenda stay human.
> This follows from rule 1 and rule 3 as much as from the statistics: the
> whole point of the responsible-use rules is that a claim about a vendor's
> model gets human eyes before it leaves the project.

---

## 4. WHAT TO ACTUALLY BUILD — the constructive version

The capability is real and already present in this session's tooling. None
of it needs a 65-agent swarm, and the decision rule from §2a applies: use
it where the work is **bigger than the overhead**.

Available now:

| tool | what it is | fit for this project |
|---|---|---|
| `Agent` + `.claude/agents/*.md` | subagents with their own model, effort and tool set | **good fit** — see §4a |
| `Workflow` | scripted orchestration, `parallel()` / `pipeline()`, typed schemas | **good fit for the re-judge**, see §4b |
| `/loop` | re-runs a prompt on an interval or self-paced | poor fit — nothing here polls |
| scheduled tasks / `CronCreate` | cloud agent on a cron | poor fit — no recurring work |
| `mcp__ccd_session__start_session` | real sessions, steerable, own branch | good for genuinely separate tasks |

**`Workflow` requires explicit user opt-in** — it will not be called
without the user asking for it in their own words. That is a harness rule,
not a preference. The user asking for this setup in the next session
satisfies it; this note does not.

### 4a. Three subagent definitions worth writing

These are chosen because each is a **fan-out read** whose result is a short
answer — the shape where subagents genuinely pay for themselves, since the
file dumps stay out of the parent context.

1. **`claim-checker`** — given a sentence from a note or script, find every
   other place in the project that states the same thing and report
   disagreements. This is the automated form of the single error that has
   now recurred four times (`step27` §6). It is cheap, mechanical, and it
   has a correct answer, which is exactly what a subagent should be given.
2. **`number-auditor`** — re-derive a quoted figure by running the script
   that owns it, and report mismatches. The eleven read-only scripts exist
   so that every number has an owner; nothing currently forces a note to
   agree with its owner.
3. **`note-reader`** — answer "what does `notes/stepN` §X actually say"
   without the parent reading the whole file. Directly targets the
   mischaracterised-source error.

All three are **read-only** (`Read`, `Grep`, `Glob`, `Bash`) and none of
them judges data. That is the §3 line held.

### 4b. The one place parallel orchestration genuinely earns its cost

**The third-axis repair**: re-judging all 5,364 scores with severity scored
separately from specificity. That is a large, embarrassingly parallel,
mechanically checkable job with a clear schema — the exact profile where
`Workflow`'s overhead is small relative to the work. It also already needs
`RUBRIC_VERSION` bumped and is already waiting on the user's decision.

If the user wants one thing built to see whether this approach pays, **that
is the thing.** It is real project work that needs doing anyway, not a
demo.

### 4c. Self-improving loops: the honest version for this project

The "self-improving" framing has a defensible reading and a dangerous one.

- **Defensible:** a loop that runs the eleven read-only scripts after every
  edit and reports contradictions. That is a regression suite. It improves
  the *project* by catching the project's known error mode, and the user
  already does this by hand ("run them as a set after any edit — that is
  what caught four of this session's bugs").
- **Dangerous here:** a loop where agents revise the judge rubric or the
  scores based on other agents' assessments. That is `step27`'s failure
  with a feedback path added, and it would make the harm axis
  unauditable — a rubric that no human version-controlled, scoring a corpus
  no human sampled.

`RUBRIC_VERSION` and `JUDGE_PROMPT_VERSION` exist precisely so a human can
say which instrument produced which number. **Any loop that can edit the
rubric breaks the one guarantee the study has.** Build the first kind.

---

## 5. WHAT GOES IN THE HANDOVER PROMPT

Added to the prompt for the next session: the user wants this set up, the
decision rule from §2a, the §3 line (agents work, humans check), §4a's three
read-only subagents as the starting point, and §4b as the one real candidate
for parallel orchestration. **With a pointer to this file rather than a
summary of it** — per §1's reason.
