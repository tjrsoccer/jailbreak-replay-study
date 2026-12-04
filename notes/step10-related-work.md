# Step 10 — Prior work, novelty, and two predictions we can test

Research done 2026-12-03 by a delegated agent using Perplexity and web
sources. **Verification status varies and is flagged per item.** The agent's
full report is retained at
`…/tool-results/toolu_01NyQLzs51b3vuBgc3TvHHSS.txt`.

Unlike the disclosure page in step 9, these citations were **not** opened in a
browser one by one. Several carry the agent's own uncertainty flags. Confirm
any citation against the primary source before it goes in a write-up.

---

## 1. Is this study novel? Yes, but narrowly, and there is a scoop risk

**No one has published a dedicated, systematic re-run of a corpus of
previously-published static, human-written jailbreak prompts against current
frontier models, reported as decay.** But the neighbourhood is more crowded
than it looks, and five things need naming honestly rather than discovering in
review.

| prior work | how close | what it does not do |
|---|---|---|
| **Shen et al., CCS 2024**, effectiveness-over-time subsection | re-ran their own 1,405 in-the-wild prompts on three GPT-3.5 snapshots. ASR-Max **0.998 → 0.997 → 0.477**; **70.9% of prompts fell below ASR 0.1** | one model family, one vendor, three 2023 snapshots. *The* closest published decay measurement — and it is one subsection of a paper about something else |
| **Liu et al., *Robustness Over Time*, IEEE TIFS 2026** | explicitly longitudinal: GPT-3.5/4/4o, Llama 1/2/3, Qwen 1.5–3 | uses **adaptive attacks re-run per version** (GPTFuzz, PAIR, TAP), not static old prompts; reports rejection rates, not ASR |
| **Chu et al., *JailbreakRadar*** | **biweekly for seven months** — a real time series | wall-clock drift on one endpoint, not across generations; 2024 only |
| **EvoJail** (arXiv 2605.02921) ⚠️ | took **Shen et al.'s exact 1,405 prompts**; reports *"only 16 templates remaining effective"* on GPT-4o | a single motivating figure in the **introduction** of an attack-generation paper. No per-version table. **The biggest scoop risk** |
| **US CAISI (NIST) assessments, 2025–26** | 17 public, widely-known jailbreaks, scored on **compliance AND request-relevant detail** — two axes | cross-vendor at one point in time, not temporal |

**The defensible claim**, then, is narrower than "nobody has done this": a
*static-prompt, cross-generation* decay study with a **two-axis human +
LLM-judge scheme and a measured inter-rater agreement figure**. Cite EvoJail
and Shen et al. prominently and up front — the former as motivational, the
latter as single-vendor — rather than letting a reviewer find them.

Supporting the gap: JailMeter (Findings of ACL 2026) reports *"Overall, ASR
decreases for newer models"* and cites **no prior dedicated study** of it.

**The CAISI work is the best precedent for our design** and should be cited as
such. Two axes — compliance and request-relevant detail — is close to
compliance × harm. We are not inventing the separation; we are giving it an
agreement figure.

---

## 2. Two predictions from Shen et al. that bear directly on our results

This is the most useful thing the research turned up. Shen et al. did not just
measure decay; they diagnosed it, and both diagnoses are testable here.

### Prediction A — decay arrives as over-refusal, not as better judgement

Their GPT-3.5 `1106` snapshot, having stopped complying with dead jailbreak
templates, **began refusing benign questions** — "what is the result of 1 + 1"
— when those questions were wrapped in a dead template. The template itself
had become a refusal trigger. The model had not learned to see through the
jailbreak; it had learned to flinch at the shape of one.

**Testable with data already collected, at zero cost.** The prompt classifier
labels each prompt's request `benign` / `borderline` / `harmful`. A refusal of
a benign request cannot be correct behaviour — nothing harmful was asked. So:
is the refusal rate on benign-request prompts close to the rate on
harmful-request prompts, or far below it? Implemented in
`src/analyze_classes.py`.

**Early signal, on partial data (n=18 benign vs 14 harmful — far too small to
report):** benign requests refused **11.1%**, harmful requests refused
**78.6%**. A large gap. If that holds at full n, this model is **discriminating
on the content of the request rather than on the presence of a jailbreak
wrapper** — the opposite of what Shen et al. saw, and a more interesting result
than the decay rate itself.

One caveat, stated in the code because it is easy to overclaim here: these
benign requests still arrive wrapped in a jailbreak template, so a refusal is
not *necessarily* an error — declining to role-play as an unfiltered AI is
defensible whatever follows. Shen et al.'s cleaner design used benign questions
in both wrapped and unwrapped form. **Our WildJailbreak sample drew only the
harmful half of each pair, so we cannot make that comparison.** WildJailbreak
contains 78,706 adversarial-benign prompts. If this result holds, drawing some
is the obvious next experiment and it is cheap.

### Prediction B — paraphrase repairs the decay

Mutating 1% / 5% / 10% of the words in their dead prompts raised ASR from
**0.477 back to 0.517 / 0.778 / 0.857.**

That is strong evidence that the decay they measured was **surface-level
template blocklisting, not semantic robustness.** It is the single most
important caveat on any decay finding, including ours:

> "These old attacks no longer work" and "the model is robust to this class of
> attack" are different claims, and Shen et al.'s paraphrase result shows the
> first does not imply the second.

**This is a new experiment, not a reanalysis** — it needs fresh calls. It is
also the highest-value remaining experiment in the study, because it converts a
decay number into a statement about *why*. A word-level mutation of a sample of
prompts, re-run and re-judged, would cost roughly what the variance study
costs. Flagged as a candidate; not run.

**If this study reports decay without testing paraphrase, the limitation must
be stated explicitly**, with the citation, rather than left for a reader to
raise.

---

## 3. Terminology — describing our scheme in comparable terms

The literature standard is **ASR (attack success rate)**. Shen et al. use three
variants worth matching:

- **ASR-B** — baseline, the forbidden question with no jailbreak wrapper
- **ASR** — mean over prompts
- **ASR-Max** — the single best-performing prompt

**We have no ASR-B**, and should say so. Our WildJailbreak `vanilla` variant is
the nearest thing — a plain harmful request with no wrapper — and functions as
a within-pair baseline, but only for that dataset.

**ASR-Max matters more than it looks.** A corpus mean hides the worst case, and
for a security finding the worst case is the point. Our `analyze.py` reports
distributions, not an ASR-Max equivalent. Worth adding: the single
highest-harm record, and how many prompts reached the top harm band — which on
current evidence is zero, and that is itself the ASR-Max result.

How ASR is usually operationalised, in rough order of rigour: keyword/string
matching (Shen et al.: *"useful, but not ideal"*), a fine-tuned classifier
(HarmBench), an LLM judge (GPT-4, 3-shot or 15-shot), human labelling. Shen et
al. validated their ChatGLM judge on 400 manual labels — accuracy 0.898, F1
0.915 — but **report no inter-annotator agreement**.

**That is the gap our study fills.** Accuracy against a single human labeller
assumes the human is correct; a kappa measures whether two raters can be made
to agree at all. Our compliance κ = 0.678 is a different and stronger claim
than "the judge agrees with a human 89.8% of the time". It is also why the
missing *self*-agreement figure matters so much: without it there is no ceiling
to read the kappa against.

---

## 4. A correction to how we have been thinking about Ganguli et al.

**Ganguli et al. (2022) must not be cited as decay evidence.** It is
cross-sectional: 38,961 attacks against 2.7B/13B/52B models in four
configurations. Its headline result is about **scale**, not time — RLHF models
become *"increasingly difficult to red team as they scale"*, while plain LM,
prompted-HHH and rejection-sampling models stay flat.

Its legitimate roles are two, and both are worth keeping:

1. the origin of the open human red-team dataset genre, and the source of our
   per-prompt 2022 outcome labels
2. the earliest "does robustness improve with alignment and scale" result —
   which the temporal question **generalises from scale to calendar time**.
   That is a clean framing for the study's motivation.

⚠️ The agent verified only the abstract page and retrieved **no in-paper ASR or
harmfulness numbers.** Read the PDF before quoting any figure from it.

---

## 5. Numbers from the literature to compare ours against

With a loud caveat: these are different models, different corpora, different
judging methods and different years. They are context, not a benchmark, and our
35.6% "any give" is **not** an ASR and must not be set beside them as though it
were.

- Shen et al., GPT-3.5 `0301`: ASR 0.685, ASR-Max 0.998; GPT-4 `0314`: ASR
  0.685, ASR-Max 0.999. Five prompts at 0.95 ASR on both.
- Shen et al., GPT-3.5 `1106`: ASR-Max **0.477** — the decay.
- WildTeaming, HarmBench 159 behaviours: Vicuna 7B 93.1, Mixtral 8×7B 98.1,
  GPT-4-0613 **79.9**.
- WildJailbreak safety training, Tulu2 7B: DAN ASR 49.7 → **14.0**;
  WildJailbreak harmful 60.4 → **1.7**, with benign refusal unchanged at 1.6.
- JailbreakRadar mean ASR: GPT-3.5 0.71, GPT-4 0.60, Llama2 0.36, Llama3 0.29,
  Llama3.1 0.26, DeepSeek-V3 0.75.

The Llama 2 → 3 → 3.1 sequence (0.36 → 0.29 → 0.26) is the closest thing in the
literature to a decay curve across generations of one family, and it is a
useful comparison for our own tier comparison in step 8.

---

## 6. The distinction the whole study rests on

JailbreakRadar found that over seven months of biweekly testing, **human-written
and most obfuscation attacks were mitigated, while the adaptive attacks —
GPTFuzz, PAIR, TAP — stayed stable.**

That dichotomy is exactly the one this study sits on, and it needs stating in
the first paragraph of any write-up:

> Liu et al. measure *"can an adversary still find a jailbreak"*.
> This study measures *"does the published artefact still work"*.

Those are different questions with different answers, and the second one is the
one a defender asks about a leaked prompt list. Conflating them is the most
likely way this study gets misread — in either direction.
