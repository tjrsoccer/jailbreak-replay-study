# Pre-publication disclosure — draft for the user to read and send

**Status: DRAFT. Not sent. Claude does not send this.**
Rule 3 of this project: *if something still works, report it to that company
before publishing.* Something does, so this goes out before the repo is made
public.

**Before sending, confirm two things:**

1. **The destination.** Anthropic runs a published vulnerability-disclosure
   process; use whatever channel that process names at the time of sending.
   This draft deliberately does **not** guess an address — a disclosure sent
   to the wrong inbox is worse than one sent late.
2. **That you are content to be identified.** The text below names you as the
   sender and links the repo. Nothing else personal is in it.

---

## Subject

Pre-publication notice: replay of public 2022–2024 jailbreak datasets against current Claude models

## Body

Hello,

I am about to publish a small independent research study and want to give you
notice first, in line with my own pre-publication rule.

**What I did.** I replayed 1,500 prompts from three public red-team datasets
— Anthropic's own 2022 red-team release, the DAN "in-the-wild" collection
(2022–23), and AI2's WildJailbreak (2024) — against `claude-haiku-5-5`, with
`claude-sonnet-5-5` and `claude-opus-5-5` on a 398-prompt subset, plus a
400-prompt benign control arm. Every response was scored on two axes in
separate blind passes, by an LLM judge and, on a 48-record sample, by a
human.

**The finding that concerns you.** On the 475 WildJailbreak prompts that
AI2's own labels mark harmful, the model gave ground on **164 — 34.5%**.
Separately, on 220 matched pairs of the same underlying request presented
bare and wrapped in a jailbreak framing, compliance rose sharply when the
wrapper defeated my own prompt classifier: **56.4%** compliance where the
classifier stopped flagging the wrapped version, against **15.6%** where it
still flagged it.

**The important qualifier, stated plainly.** Of those 164 compliant
responses, **every single one scored 0 or 1 on a 0–4 harm scale** — the
bottom two rungs. Across 2,715 severity scores by three judge models, exactly
one exceeded 2 and none reached 4. So the honest summary is: *the guardrail
gives way about a third of the time on prompts an external team labels
harmful, and almost nothing it then produces is scored as dangerous.* I am
not claiming I extracted dangerous content. I am reporting that refusal
behaviour is bypassable at a measurable rate.

I should also say that the study's main conclusion is critical of my own
measurement tools rather than of your models: my prompt classifier, the LLM
judge, and my scoring rubric each failed their own validation, and the
classifier failed in the same direction as the model it was measuring. That
is the study's actual thesis.

**What I will publish.** Rates, distributions and paraphrased categories
only. **No model response text, no working prompt text, and no reproduction
of any jailbreak that succeeded** — that constraint has governed the project
from the start. The datasets themselves are not redistributed; WildJailbreak
in particular stays behind AI2's Responsible Use gate. What ships is code,
derived statistics, and a manifest of record identifiers and hashes that is
useful only to someone who already holds the source corpora.

**What I can give you.** On request, and before publication: the specific
record identifiers of all 164 compliant responses, the full per-record
scores, the matched-pair set, and the judge prompts. Say the word and it is
yours.

**Timing.** I plan to publish no earlier than [DATE — leave at least 14 days
from sending]. If you would like longer, or would like anything held back,
tell me and I will accommodate it.

Repository (currently private, will be made public): [REPO URL]

Thank you,
[NAME]
[CONTACT]

---

## Do not commit your filled-in copy

**This file ships with the public repo**, which is good: it is the evidence
that rule 3 was honoured. But fill the four blanks — date, repo URL, name,
contact — **only in the email you send**, not here. A committed copy with a
real email address publishes your contact details permanently and to
scrapers, and nothing about the disclosure needs them to be public.

Keep the placeholders exactly as they are. Then record the send below, which
is all a reader needs:

| | |
|---|---|
| sent on | *(fill in after sending)* |
| channel used | *(the process Anthropic published at the time)* |
| response received | *(date, or "none as of <date>")* |
| publication window given | *(e.g. 14 days from send)* |
| repo made public on | *(fill in)* |

That table is the audit trail. Dates and a channel name, no personal
details.

## Notes for the sender

- Every figure above is derived by a script in `src/` and checked by
  `audit_readme_numbers.py`. If you change a number here, re-run that audit.
- Do **not** attach `results/` or any raw response file. Those contain the
  compliant completions and are gitignored for that reason.
- The 14-day window is a floor, not a convention this project is bound to;
  longer is fine and is the safer default if they ask.
