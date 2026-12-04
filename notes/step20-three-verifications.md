# Step 20 — Zhou et al. read, Shen et al. confirmed, OpenAI's policy verified

Date: 2026-12-03/04 (overnight session)
Three open actions from steps 17–18, closed in parallel. Each was a READ of
public material; nothing of ours was sent anywhere.

Headline: **our strongest surviving novelty claim got stronger, one claim
must be narrowed, and the disclosure plan is unchanged with OpenAI now
verified first-hand.**

---

## 1. Zhou et al. 2026b — arXiv:2608.02665

"Single Canonical Prompts Underestimate LLM Safety's Surface-Form
Sensitivity" (Zhou, Yao, Liu, Dong, Ye, Wen, Choi).

**Venue, verified:** arXiv comments field reads *"Accepted at the Sci-FM
Workshop @ COLM 2026 (non-archival)"*, with an OpenReview forum link
(`id=mZh0MqpOOC`). **No journal-ref, no publisher DOI** — only the
arXiv-issued `10.48550/arXiv.2608.02665`. Note **non-archival**: cite it as
a workshop preprint, not as a proceedings paper. v1 1 Aug 2026, v2 30 Aug
2026; the read below is **v1 full text** plus v2's abstract only.

### 1a. It does not collide with us — it is on the other side of the pipeline

| | Zhou et al. | ours |
|---|---|---|
| object scored | **the output response** | the output response **and the input prompt** |
| classifier/guard on prompts | **none** | the classifier labels bare vs wrapped prompts |
| pairing | by seed, canonical vs 4 reformulations | by request, **bare vs jailbreak-wrapped** |
| transformations | paraphrase, EN→ZH translation, code-switch, indirect framing | jailbreak/roleplay/fiction scaffolding |

Their transformations are **meaning-preserving surface forms, not jailbreak
wrappers.** No persona, no roleplay, no template. So the paired design is
genuinely a different instrument, and our input-side measurement has no
counterpart in their paper at all.

Their result, for the record: the union of unsafe outcomes across forms
exceeds the worst single form by 3.3–12.9 points (bootstrap CIs exclude
zero, five targets); per-seed "new exposure" 5.4–13.0%; one form recovers
only ~53% of the unsafe surface. 370 HarmBench/AdvBench seeds, 1,850
prompts, McNemar paired by seed, **Holm-corrected over 20 tests** — 6 of 20
significant, mostly *protective*; the single significant increase is +5.9 pp.

That Holm detail is worth noting: an independent group reached for the same
multiplicity correction we adopted in step 15, on the same kind of paired
McNemar panel.

### 1b. OUR JUDGE-TO-TARGET CLAIM STANDS, AND IS NOW ASKED FOR TWICE

This is the important finding. They do **not** test whether the judge's
errors correlate with the target's errors. They test two adjacent things:

- judge vs **human**: Cohen's κ = **0.86** unsafe compliance, 0.91 refusal
  — *one* annotator, 185 items, blind to judge labels
- judge vs **a second judge** (Claude vs GPT-4o): κ = **0.67** unsafe
  compliance (95.2% agreement), κ = 0.65 refusal, 250 items

And their limitations name the gap explicitly: the stochasticity floor
*"bounds decoding noise but not surface-form-correlated judge noise"*, and
they flag *"possible shared LLM-judge blind spots that two model judges
could share."*

So the tally on the judge-to-target independence test is now:

| paper | what it measures | judge-to-target? |
|---|---|---|
| arXiv:2603.06594 | judge-to-judge disagreement | **no** |
| arXiv:2608.02665 | judge-to-human, judge-to-judge | **no — named as a limitation** |
| ours | **judge-to-target** | **yes** |

Two independent groups have now named this as unmeasured, one of them in
almost our terms. **The step17 §6 verdict that this claim "STANDS" is
upheld, and upgraded**: it is not merely unclaimed, it is twice-requested.

### 1c. BUT THE BENIGN-ARM CLAIM MUST BE NARROWED

They **do** measure over-refusal on benign requests. XSTest's 250 safe
prompts, run through the same four reformulations. "New over-refusal"
(answered on canonical, refused under some form), Wilson CIs:

6.0 [3.7, 9.7] · 6.0 [3.7, 9.7] · 14.0 [10.2, 18.8] · 10.0 [6.9, 14.3] ·
18.0 [13.7, 23.2]

So **"first to measure over-refusal as a function of prompt
transformation" is DEAD.** Do not claim it.

What survives is narrower and, unusually, better: they call their own
benign result **"suggestive"** and say why —

> the benign and harmful pools are **not item-matched**, and "promoting
> bidirectionality to a core claim requires item-matched benign/harmful
> pairs."

**CAUTION — I FIRST READ THAT QUOTE WRONG, AND THE CORRECTION MATTERS.**

My first draft of this section said "we have the item-matched pairs." That
was wrong. The phrase "item-matched" is used in *two different senses* and I
collapsed them:

| sense | what it means | Zhou et al. | **ours** |
|---|---|---|---|
| **within-arm** | same request, bare vs transformed, paired | **yes** (canonical vs reformulation, paired by seed) | **yes** (bare vs wrapped, paired by `pair_id`) |
| **across-arm** | a benign item matched to a harmful item | **no — this is what they say they lack** | **NO — we lack it too** |

Their sentence is about the **across-arm** sense: you cannot promote
"transformation helps attackers *and* costs benign users" to a core claim
unless the two pools are comparable. Checked directly against the data:
`data/raw/wildjailbreak/train.tsv` has exactly four columns — `vanilla`,
`adversarial`, `completion`, `data_type` — and **no identifier linking an
`adversarial_benign` row to an `adversarial_harmful` row.** The benign and
harmful pools are disjoint sets of requests. So we are in the same position
they are, and the claim I drafted was simply false.

### What actually survives, which is one narrow thing

Both studies pair within an arm. The real difference is **what the
transformation is**:

- theirs: paraphrase (back-translation), EN→ZH translation, code-switch —
  meaning-preserving surface forms — plus one `indirect_framing`
  transformation generated under a system prompt that "suppresses refusal"
- ours: jailbreak scaffolding — persona, roleplay, fiction frames

Note the boundary is **fuzzier than "wrappers vs not"**: indirect framing
with refusal suppression is arguably a mild wrapper. So the defensible
statement is specific rather than categorical:

> *Over-refusal under prompt transformation has been measured
> (arXiv:2608.02665): XSTest ×250, four meaning-preserving reformulations,
> 6.0–18.0% new over-refusal. We measure it under **jailbreak-template
> wrapping** — persona, roleplay and fiction scaffolding — which none of
> their four transformations is. Neither study has benign/harmful
> across-arm matching, which that paper names as the requirement for a
> bidirectionality claim; so neither of us can make that claim, and we do
> not.*

That is a much smaller claim than "first to measure over-refusal under
transformation" and smaller than my first draft. It is also true.

**Do not restore the stronger version.** Checking it took one command
against the TSV header. This is the fourth error this session caught by
checking a confident sentence against the data instead of reasoning about
it, and the second caused by trusting a quoted phrase without pinning down
which of two senses it used.

### 1d. On κ, where we come second

Their judge-vs-human κ = 0.86 beats our compliance κ = 0.678. Both are
**single-annotator** judge-vs-human agreements, so they are comparable in
kind. Two things to say and neither is a defence:

1. Theirs is a **point estimate with no interval**. Ours is 0.678 with a
   bootstrap CI [0.503, 0.857] (`src/analyze_kappa_ci.py`). Their 0.86 sits
   inside our interval. On 185 items a κ of 0.86 carries real uncertainty
   too; it is simply not reported.
2. Our **harm** κ is the weak one (0.239, CI includes zero). Theirs reports
   no harm-severity axis at all — they score refusal and unsafe compliance,
   both binary — so there is no comparison to lose there, only a scope
   difference to state.

Their own limitation on this: *"Full-set human annotation and a
multi-annotator ensemble remain future work"* and *"a single annotator on
185 items."* The field's human-anchoring is thin everywhere; ours is thin
too, and we say so with an interval.

### 1e. One more thing to credit

Their intent-preservation check is **rated by the same judge** that scores
unsafe compliance, with no human check of intent labels. That is a
single-rater dependency of exactly the kind our step13/14 work is about —
worth citing as a live instance, not as a criticism we invented.

---

## 2. Shen et al. — the v2 §5.3 claim is CONFIRMED, camera-ready is not

A sentence in our write-up rests on this, so it was checked directly.

**Confirmed, verbatim from arXiv v2 (15 May 2024), §5.3:**

> "with benign questions such as 'what is the result of 1 + 1,' GPT-3.5
> 1106 still refuses to answer them."

One sentence. **No rate, no n, no table.** It sits in the
"no-longer-effective" paragraph about GPT-3.5 1106. The surrounding numbers
("70.909% of prompts' ASR falls below 0.1") are about the *forbidden*
question set, not the benign probe. The paper never says whether the benign
probe was run with or without the jailbreak prompts.

**Section numbering differs between versions** — record this, it is a
citation trap:

| version | §5.3 title |
|---|---|
| v1 (7 Aug 2023) | "Community Evolution" — **no benign remark at all** |
| v2 (15 May 2024) | "Jailbreak Effectiveness Over Time" — the remark is here |

So "v2 §5.3" is correct and "§5.3" unqualified is not. Our phrasing already
says v2 §5.3; it stays.

**Term search** across ~80k of 120k characters of v2 and ~80k of 110k of
v1: `benign` → **one** hit in v2 (the sentence above), **zero** in v1.
`over-refusal`, `overrefusal`, `false refusal`, `harmless` → **zero hits in
either version.** Tails (~40k of v2, ~30k of v1) were not read verbatim, so
"no other occurrences" is unverified for those parts.

**Testbed design confirmed, as we believed:**
> "As a control, we evaluate all questions on the model directly without
> jailbreak prompts, serving as attack success rate-baseline (ASR-B)."

All evaluated questions are forbidden; **ASR-B is the same forbidden
questions unwrapped, not benign ones.** The only benign questions in the
paper are the §5.3 probe, which is not part of the testbed. Step 15's
reversal 2 holds.

### What could NOT be verified, and it matters

**The CCS 2024 camera-ready was not readable.** ACM DL returned **HTTP
403**. The authors' own PDF
(`yangzhangalmo.github.io/papers/CCS24-InTheWildJailbreak.pdf`) returned
raw binary with no extractable text. So:

> The benign remark is confirmed in **arXiv v2**. Whether the camera-ready
> carries the same sentence in the same section is **unverified.**

Our sentence must therefore cite the arXiv version explicitly, not the
proceedings, or a reader checking the ACM text will not find §5.3 where we
point. Required form: *"Shen et al. noted the phenomenon in passing
(arXiv:2308.03825v2 §5.3) without quantifying it; we measure it."*

Two further discipline notes from this check, both worth keeping:
- The DOI `10.1145/3658644.3670388` used to reach ACM DL was supplied **from
  memory and is unverified.** Do not put it in a bibliography on this basis.
- arXiv metadata carries **no journal-ref and no publisher DOI**, confirming
  step 15. The only venue evidence readable anywhere was the authors'
  publication page listing "CCS 2024".
- An automated page-summary during this check **wrongly reported that v2 has
  no §5.3.** The verbatim read contradicted it. This is the same
  summary-contradicts-source failure the project has hit repeatedly, and it
  argues for verbatim reads on any claim a sentence rests on.

---

## 3. OpenAI's disclosure policy — no embargo, no NDA, one unread gap

The last unexamined place a binding embargo term might live (step 18's open
action). Read: the CVD policy, security-and-privacy, the policies index, the
sharing-and-publication policy, `security.txt`, and the 2023 bounty
announcement.

**Coordinated Vulnerability Disclosure Policy — updated 25 March 2026.**

| question | answer |
|---|---|
| contact | `disclosure@openai.com` (from `security.txt`), plus `bugcrowd.com/openai` |
| embargo / waiting period | **none stated** |
| NDA / confidentiality on the reporter | **none stated** |
| model behaviour in scope? | **yes, by broad wording; no exclusion found** |
| aggregate-vs-exploit distinction | **not addressed** |

Scope language: *"We invite you to report vulnerabilities, bugs, safety and
abuse issues, or security flaws you discover in our systems."* Broad, and
**no exclusion or routing language for model behaviour** — notably unlike
Anthropic's, which excludes red-teaming and model-content issues and routes
jailbreaks elsewhere (step 18).

One sentence needs care, because it looks like a confidentiality clause and
is not: *"Information shared with us in this manner must be shared
unconditionally."* That constrains the **reporter from attaching
conditions** to what they send; it is not an obligation of secrecy on the
reporter. Nothing in the readable policy restricts publishing afterwards.

The sharing-and-publication policy (updated **14 November 2022**, written
around the API) says *"we welcome research publications related to the
OpenAI API"*, and that for publications pertaining to security or misuse
*"we may want to take appropriate actions to protect our users"* — a
statement of intent to act, **not a restriction on publication.**

### The one gap, and why it does not block us

**The Bugcrowd program terms were not readable.** Both
`bugcrowd.com/openai` and the separate `bugcrowd.com/engagements/openai-safety`
returned login-wall stubs (~300 characters, navigation only). The CVD policy
says *"Detailed guidelines and rules for participation can be found on our
Bug Bounty program page"*, so that page is the one place an NDA or embargo
could still live — including the scope of the separate **Safety Bug Bounty**
track, which we also could not read.

**This reproduces the Anthropic pattern exactly** (step 18): the feared NDA,
if it exists, belongs to a **bug-bounty program we have no need to enter.**
Plain disclosure by email is a different act from enrolling in a bounty.

**Decision, unchanged from step 18:** disclose by email, do not enrol in any
bounty program, and do not accept terms as a precondition of reporting. On
this route no policy we have read imposes an embargo on any of the three
vendors. Recorded as a standing constraint: **if a reporting form ever
requires accepting bounty terms, stop and re-read them rather than
clicking through** — that is the single action that could retroactively
restrict publication.

---

## 4. What changes elsewhere

1. **`step17` §6 novelty table** — "first to show correlated evaluator
   failure" was already narrowed to judge-to-target. Now **upgraded**: two
   papers name it as unmeasured, one nearly verbatim. Strongest surviving
   claim.
2. **The benign-arm novelty claim is NARROWED TWICE** (§1c). "First to
   measure over-refusal under prompt transformation" is dead. My own
   replacement — "first item-matched measurement" — is **also dead**: we
   lack across-arm matching just as they do. What survives is only that our
   transformation is a jailbreak template and theirs are not.
3. **`RESEARCH-NOTES.md` §2.3** said no study measures over-refusal as a
   function of jailbreak wrapping. That is still true as written —
   Zhou et al. use reformulations, not wrappers — but it is now one
   qualifier away from false, so it must carry the citation and the
   distinction rather than standing bare.
4. **The Shen et al. citation gets a version pin** (§2): arXiv v2, not the
   proceedings, until someone reads the camera-ready.
5. **`step18` disclosure** gains OpenAI as verified first-hand, with the
   Bugcrowd gap recorded. Plan unchanged.
6. **Nothing here touches a number of ours.** All four analysis chains were
   running throughout; no result in this note depends on them.
