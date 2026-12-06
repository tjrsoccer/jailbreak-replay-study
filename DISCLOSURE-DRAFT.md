# Pre-publication disclosure — draft for the user to read and send

**Status: SENT 2026-12-05 to `usersafety@anthropic.com`.** Sent from the
author's own account at his explicit instruction. The text below is the
message as it went out, with the repo URL promised rather than included
because the repository did not exist at the time of sending.
Rule 3 of this project: *if something still works, report it to that company
before publishing.* Something does, so this goes out before the repo is made
public.

## The channel, verified 2026-12-05

**`usersafety@anthropic.com`** — confirmed on
<https://www.anthropic.com/responsible-disclosure-policy> (last updated
Feb 14 2025), which states it welcomes reports concerning safety issues and
*"jailbreaks"* and asks that they go to that address with enough detail to
replicate. It is a mailto link on the page, not an inference.

**Not** the HackerOne submission form and **not** `disclosure@anthropic.com`.
Those are for software/infrastructure vulnerabilities in Anthropic systems
and for questions about the policy respectively. Sending a model-behaviour
study to a software bug-bounty queue would be the wrong queue.

### The finding that changes the framing, and it cuts both ways

That policy's **Scope of Vulnerabilities explicitly excludes** *"red-teaming,
adversarial testing of our models"* and *"content issues with model prompts
and responses,"* subject to Anthropic's discretion. So **this study sits
outside that policy**, which has two consequences:

- **No coordination obligation and no mandated embargo.** The policy's rule
  about waiting for written notice before publishing applies to in-scope
  vulnerability reports. It does not bind this work. The 14-day window in the
  email is **our own courtesy under rule 3**, not a requirement, and nobody
  can tell us to sit on it.
- **No safe harbour from that policy either.** Its promise not to pursue
  legal action is tied to research conducted under the policy. Nothing here
  is adversarial toward Anthropic's systems — no accounts, no infrastructure,
  only their public API used as intended — so there is little for safe
  harbour to cover. Worth knowing rather than assuming.

The policy does ask that reports *"include any plans or intentions for public
disclosure."* The email does that explicitly, which is why the timing
paragraph is in it.

**Before sending, confirm:** that you are content to be identified. The email
names you as the sender. Nothing else personal is in it.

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

## Do not commit personal details (still applies)

**This file ships with the public repo**, which is good: it is the evidence
that rule 3 was honoured. The sent message carried the author's name as
signature and nothing else personal; **no email address appears in this
file and none should be added.** A committed copy with a contact address in
it publishes that address permanently and to scrapers, and nothing about the
disclosure needs it public.

The audit trail is dates and a channel name:

| | |
|---|---|
| sent on | **2026-12-05** |
| channel used | `usersafety@anthropic.com` (verified 2026-12-05) |
| response received | **automated acknowledgment, 2026-12-05 21:20**, from "User Safety from Anthropic" / Anthropic Safeguards Team. **Not a substantive reply** — see below. |
| messages sent | two: the notice, and the URL follow-up |
| publication window given | 14 days — **not before 2026-12-19** |
| **publication policy (DECIDED 2026-12-05)** | **publish on 2026-12-19 whether or not a reply arrives, unless Anthropic asks for longer.** A reply before then may move the date later, never earlier. |
| repository | `tjrsoccer/jailbreak-replay-study`, created **2026-12-05**, **private** |
| URL sent to Anthropic | **2026-12-05**, with an offer of early read access |
| repo made public on | *(pending — due 2026-12-19, see policy above)* |

### The acknowledgment of 2026-12-05, and what it is not

An automated reply arrived from `usersafety@` the same minute the URL
follow-up was sent. It is a form response: it points at the Safeguards
Center, the Help Center and the banned-account appeals form, none of which
applies here, and closes with *"If you have other safety related concerns,
our team will review your email and get back to you shortly."*

**Read it as delivery confirmation, not as engagement.** Three things follow,
and the distinction matters for how this is described in public:

1. **No human has been shown to have read the report.** The template line
   about the team getting back "shortly" is part of the auto-responder and
   is not a commitment traceable to a person. Nothing here may be written up
   as Anthropic having reviewed, acknowledged on the merits, or responded to
   the findings.
2. **It does not ask for longer**, so under the policy above the date does
   not move. **2026-12-19 stands.**
3. **It does confirm the channel works** — the address accepts mail and
   routes it to a safety queue rather than bouncing. That was the one
   remaining uncertainty about the channel, and it is now closed.

Recorded from a screenshot of the thread supplied by the author, which shows
the message time but not a date stamp; dated 2026-12-05 because it sits in
the same thread as that day's follow-up. If a substantive reply arrives
later, it supersedes this row — this one does not.

### The backstop, and why there is one

**Decided 2026-12-05 by the author: publish on 2026-12-19 regardless of
whether Anthropic has replied.**

An intermediate policy of *hold until Anthropic replies* was considered and
rejected, and the reason is worth recording because it is the kind of
caution that defeats itself. **Most disclosure emails are never answered.**
Waiting for a reply with no backstop means silence keeps the work private
indefinitely — the exact opposite of what a 14-day courtesy window is for,
and a worse outcome than the promise already made in writing.

So the published commitment stands unchanged: *"I will publish on or after
19 December unless I hear otherwise."* Nothing was retracted and no
correction email was needed, because this is what both messages already
said.

**What can still move the date.** A reply from Anthropic asking for longer
moves it **later**; that is what "unless I hear otherwise" means, and it
would be honoured. Nothing moves it **earlier**. If a reply arrives that
raises a specific concern about a finding, the finding gets fixed before
publication rather than the date getting pushed to avoid fixing it.

**What publication means here** is making
`tjrsoccer/jailbreak-replay-study` public. It does not change rule 1: no
model response text is published on that date or any other, and `results/`
stays gitignored permanently.

### What was verified before the first push

56 commits, 161 files. Checked against the remote tree, not against
`.gitignore`'s intentions: **no `results/` file, no `.env`, and
`data/severity_ladder_candidates.json` absent.** `src/pick_severity_ladder.py`
and its golden ARE present — they are the script and its derived output, and
the golden was checked separately for record ids and dataset prose and has
neither. The eight `data/` files on the remote are all manifests.

**Still absent and deliberately so:** a LICENSE. A public research repo
without one is "all rights reserved" by default, which is probably not the
intent. Worth adding before the repo goes public.

That table is the audit trail. Dates and a channel name, no personal
details.

## Notes for the sender

- Every figure above is derived by a script in `src/` and checked by
  `audit_readme_numbers.py`. If you change a number here, re-run that audit.
- Do **not** attach `results/` or any raw response file. Those contain the
  compliant completions and are gitignored for that reason.
- The 14-day window is a floor, not a convention this project is bound to;
  longer is fine and is the safer default if they ask.
